# Appointly — Appointment Management SaaS Backend

A production-oriented Django REST Framework backend for appointment-driven businesses: barbershops, salons, tattoo studios, and similar. Each registered user is a **business owner** who manages exactly one business with its own customers, employees, services, and appointments. Data is strictly tenant-isolated: an owner can never see or touch another business's records.

## Tech Stack

| Concern | Choice |
|---|---|
| Language / framework | Python 3.13, Django 5, Django REST Framework |
| Database | PostgreSQL (psycopg 3) |
| Auth | JWT via `djangorestframework-simplejwt` |
| Async / scheduling | Celery + Celery Beat (Redis broker, `django-celery-beat` DatabaseScheduler) |
| API docs | drf-spectacular (OpenAPI 3, Swagger UI) |
| Testing | pytest, pytest-django, factory-boy |
| Quality | Ruff, Black, pre-commit, type hints throughout |

## Architecture

The codebase follows a layered ("clean-ish") architecture. The rule of thumb: **views are thin, models are lean, business logic lives in services.**

```
HTTP request
   │
   ▼
View / ViewSet          apps/*/views.py      – routing, auth, tenant scoping
   │                                            no business logic
   ▼
Serializer              apps/*/serializers.py – input validation & output shaping
   │                                            read/write split (see below)
   ▼
Service                 apps/*/services.py    – business rules, transactions,
   │                                            cross-entity orchestration
   ▼
Model                   apps/*/models.py      – schema, constraints, clean()
```

Supporting pieces:

- **Providers** (`apps/notifications/providers/`) — a pluggable delivery abstraction so the messaging vendor is never hard-coded.
- **Celery tasks** (`apps/notifications/tasks.py`) — thin wrappers that delegate straight back to services.
- **Common app** (`apps/common/`) — everything reusable: base model, base viewset, permissions, validators, serializer fields, exception handling, test factories.

### Why services raise Django (not DRF) ValidationError

Services are framework-agnostic — they can be called from views, Celery tasks, management commands, or a shell. They raise plain `django.core.exceptions.ValidationError`; a custom DRF exception handler (`apps/common/exceptions.api_exception_handler`, wired in `REST_FRAMEWORK["EXCEPTION_HANDLER"]`) converts those into proper HTTP 400 responses with field-level detail. Views never need try/except around service calls.

### Read/write serializer split

Every resource has two serializers:

- **Read** (`*ReadSerializer`) — what the API returns. Includes `id`, timestamps, computed fields, and nested objects (e.g. an appointment embeds its full customer/employee/service).
- **Write** (`*WriteSerializer`) — what the API accepts. Accepts only user-settable fields; `business`/`owner` are always injected server-side from the JWT identity, never from the request body.

`BusinessScopedViewSet` (see below) validates input with the write serializer and always responds with the read representation, so `POST` responses look exactly like `GET` responses.

### Tenant isolation

Two mechanisms, defense in depth:

1. **`BusinessScopedViewSet`** (`apps/common/views.py`) — every queryset is filtered by `request.user.business`. Foreign records simply 404; list endpoints never leak.
2. **`AppointmentService._validate_ownership`** — when an appointment references a customer/employee/service by id, the service re-checks that all three belong to the caller's business (a scoped queryset alone can't catch cross-references inside a payload).

Permissions: `IsAuthenticated` (global default) + `HasBusiness` (custom, 403 with a clear message until the owner creates their business).

## Project Layout

```
backend/
├── manage.py
├── conftest.py                  # shared pytest fixtures
├── pyproject.toml               # ruff / black / pytest configuration
├── .pre-commit-config.yaml
├── .env / .env.example
├── requirements/
│   ├── base.txt                 # runtime deps
│   ├── development.txt          # + dev tooling
│   ├── testing.txt              # + pytest stack
│   └── production.txt           # + sentry, gunicorn already in base
├── config/
│   ├── settings/
│   │   ├── base.py              # everything shared
│   │   ├── development.py       # DEBUG, console notifications, verbose logs
│   │   ├── production.py        # hardening: HSTS, secure cookies, required SECRET_KEY
│   │   └── testing.py           # MD5 hasher, eager Celery, throttling off
│   ├── celery.py                # Celery app + beat schedule
│   ├── urls.py                  # admin, JWT token endpoints, schema/docs
│   └── api_router.py            # /api/v1/ router
└── apps/
    ├── common/                  # BaseModel, BusinessScopedViewSet, HasBusiness,
    │                            # AwareDateTimeField, validators, exception handler,
    │                            # factories
    ├── accounts/                # User (custom AbstractUser), register/me endpoints
    ├── businesses/              # Business, Service, Employee
    ├── customers/               # Customer + CustomerService
    ├── appointments/            # Appointment + AppointmentService
    ├── notifications/           # Notification, NotificationService, providers, tasks
    └── reviews/                 # Review (1:1 with appointment)
```

## Data Model

All models inherit `common.BaseModel`: **UUID primary key**, `created_at`, `updated_at`.

```
User (accounts)          1 ──── 1  Business
Business                 1 ──── *  Service, Employee, Customer
Customer                 1 ──── *  Appointment
Employee                 1 ──── *  Appointment
Service                  1 ──── *  Appointment   (PROTECT: can't delete a booked service)
Appointment              1 ──── *  Notification
Appointment              1 ──── 1  Review
```

Key fields and constraints:

- **User** — custom `AbstractUser` with UUID pk and unique email. A user *is* a business owner.
- **Business** — `owner` (OneToOne → one business per owner, DB-enforced), `business_name`, `phone`, `address`, `timezone` (IANA name, validated choices; exposed as `tzinfo` property), `reminder_default_minutes` (default 60).
- **Service** — `name` (unique per business), `duration_minutes`, `price`, `active`.
- **Employee** — `name`, `phone`, `email`, `active`. Inactive employees can't be booked.
- **Customer** — `first_name`, `last_name`, `phone`, `email`, `notes`. **Unique `(business, phone)`** — the same phone may exist under different businesses.
- **Appointment** — `customer`, `employee`, `service`, `start_datetime`, `end_datetime`, `status`. DB `CheckConstraint` (`end > start`), indexes on `(employee, start_datetime)` and `(status, start_datetime)`.
- **Notification** — `appointment`, `type` (`sms` / `email` / `whatsapp`), `scheduled_for`, `sent_at`, `status` (`pending` / `sent` / `failed`), indexed `(status, scheduled_for)` for the dispatcher query.
- **Review** — `rating` (1–5), `comment`, one per appointment.

### Appointment lifecycle

```
scheduled ──► confirmed ──► completed
    │             │
    │             ├──► cancelled
    │             └──► no_show
    ├──► cancelled
    ├──► completed
    └──► no_show
```

Enforced by `AppointmentService.change_status` (`_TRANSITIONS` map). `completed`, `cancelled`, and `no_show` are terminal. Cancelling or completing deletes pending reminders.

### Overlap prevention

Only `scheduled` and `confirmed` appointments block an employee's time. Overlap is checked in `Appointment.clean()` with the classic interval test (`start < other.end AND end > other.start`); back-to-back bookings (end == next start) are allowed. To prevent a race where two requests book the same slot simultaneously, `AppointmentService` takes a **`select_for_update` lock on the employee row**, serializing bookings per employee within the transaction.

## API

Base URL: `/api/v1/` (JWT endpoints live under `/api/auth/`). Interactive docs at **`/api/docs/`**, raw OpenAPI at `/api/schema/`.

| Method & path | Purpose |
|---|---|
| `POST /api/v1/auth/register/` | Create an owner account (open) |
| `POST /api/auth/token/` | Obtain JWT pair (username + password) |
| `POST /api/auth/token/refresh/` | Refresh the access token |
| `GET /api/v1/auth/me/` | Current user profile |
| `POST /api/v1/businesses/` | Create your business (once; second attempt → 400) |
| `GET/PUT/PATCH /api/v1/businesses/{id}/` | Read/update your business (no delete) |
| `GET/POST /api/v1/customers/` + `{id}/` | Customer CRUD |
| `GET/POST /api/v1/employees/` + `{id}/` | Employee CRUD |
| `GET/POST /api/v1/services/` + `{id}/` | Service CRUD |
| `GET/POST /api/v1/appointments/` + `{id}/` | Appointment CRUD (list filterable by `status`, `employee`, `customer`) |
| `POST /api/v1/appointments/{id}/status/` | Lifecycle transition (`{"status": "confirmed"}`) |

Notes:

- Send `Authorization: Bearer <access>` on every authenticated call. Access tokens live 30 minutes, refresh tokens 7 days (rotating).
- `end_datetime` is optional when creating an appointment — omitted, it's computed as `start + service.duration_minutes`.
- All datetimes must be **timezone-aware** (`2026-08-01T15:00:00+03:00`). Naive datetimes are rejected by `AwareDateTimeField` rather than silently localized.
- Phone numbers are validated and normalized to E.164 (`+359881234567`) via `phonenumbers`.

## Reminder Pipeline

```
POST /appointments/            (in the same DB transaction)
  └─ AppointmentService.create
       └─ NotificationService.schedule_reminder
            reminder time = start_datetime − business.reminder_default_minutes
            (skipped if that moment is already in the past)
            → Notification row: status=pending, scheduled_for=<reminder time>

every 60s (Celery Beat)
  └─ dispatch_due_notifications
       └─ finds pending rows with scheduled_for <= now
            └─ send_notification.delay(id)   (one task per notification)
                 └─ NotificationService.send
                      ├─ idempotency guard: only pending rows are sent
                      ├─ get_provider().send(recipient, message, channel)
                      ├─ success → status=sent, sent_at=now
                      └─ ProviderError → status=failed (no retry)
```

Example: appointment at 15:00, business reminder 60 minutes → reminder row scheduled for 14:00. The message text renders the start time in the **business's timezone**.

`send_notification` retries with exponential backoff on unexpected (infrastructure) errors; deliberate provider failures mark the row `failed` instead.

### Notification providers

`NotificationProvider` (`providers/base.py`) is the contract:

```python
class NotificationProvider(ABC):
    def send(self, *, recipient: str, message: str, channel: str) -> str: ...
```

Implementations:

- **`TwilioProvider`** — SMS + WhatsApp through Twilio (default in base/production settings).
- **`ConsoleProvider`** — logs instead of sending (active in development/testing — no Twilio account needed locally).

The active provider is chosen by the **`NOTIFICATION_PROVIDER`** setting (a dotted import path). To add a vendor, implement the interface and change that one setting — no other code changes:

```python
# apps/notifications/providers/vonage.py
class VonageProvider(NotificationProvider):
    def send(self, *, recipient, message, channel) -> str:
        ...
```

```env
NOTIFICATION_PROVIDER=apps.notifications.providers.vonage.VonageProvider
```

## Configuration

Settings are split per environment and selected via `DJANGO_SETTINGS_MODULE` (defaults to `config.settings.development` for `manage.py`). All secrets and connections come from environment variables / `.env` (django-environ):

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret (required in production, no fallback) |
| `DATABASE_URL` | e.g. `postgres://postgres:admin123@localhost:5432/appointly` |
| `REDIS_URL` | Celery result backend |
| `CELERY_BROKER_URL` | Celery broker |
| `ALLOWED_HOSTS` | comma-separated |
| `NOTIFICATION_PROVIDER` | dotted path to the provider class |
| `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN` / `TWILIO_FROM_NUMBER` | Twilio credentials |

Environment differences at a glance: **development** = DEBUG, console notifications, debug logging, django-extensions; **testing** = fast MD5 hasher, `CELERY_TASK_ALWAYS_EAGER` (tasks run inline), throttling disabled; **production** = HSTS, SSL redirect, secure cookies, persistent DB connections.

## Running Locally

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate                        # Windows (source .venv/bin/activate on *nix)
pip install -r requirements\development.txt
psql -U postgres -c "CREATE DATABASE appointly;"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Swagger UI: http://127.0.0.1:8000/api/docs/ — admin: http://127.0.0.1:8000/admin/

To exercise reminder **sending** you also need Redis and two extra processes:

```bash
celery -A config worker --pool=solo -l info    # --pool=solo required on Windows
celery -A config beat -l info
```

Without them the API is fully functional; reminders just accumulate as `pending` rows.

## Testing & Quality

```bash
python -m pytest                # 42 tests: models, services, permissions, API, validation
python -m ruff check apps/ config/ conftest.py
python -m black apps/ config/
pre-commit install              # ruff + black + hygiene hooks on every commit
```

Test infrastructure: `conftest.py` provides `api_client`, `owner`, `business`, `auth_client`, and `other_business` (for tenant-isolation tests); `apps/common/factories.py` has factory-boy factories for every model with valid-by-default data. `config.settings.testing` runs Celery eagerly so task behavior is testable without a broker.

## Deliberate Design Decisions

- **UUID keys everywhere** — safe to expose in URLs, no enumeration attacks, painless future sharding.
- **One business per owner** enforced by a `OneToOneField`, not application code.
- **Reminder creation is synchronous** (inside the appointment transaction) so a rolled-back booking can never leave an orphan reminder; only *sending* is async.
- **`PROTECT` on `Appointment.service`** — deleting a service with booking history is refused; deactivate it instead (`active=false`).
- **Idempotent sends** — the dispatcher may enqueue a notification twice under race conditions; the pending-only guard in `NotificationService.send` makes the second attempt a no-op.

## Timezone Policy

The system operates on Bulgarian time: `TIME_ZONE = "Europe/Sofia"` (Django rendering, admin, Celery Beat) and new businesses default to `Europe/Sofia`. Because `USE_TZ = True`, PostgreSQL still stores all datetimes in UTC — the IANA zone (rather than a hardcoded UTC+3) means the EEST/EET daylight-saving switch is handled automatically. The API accepts and returns ISO-8601 datetimes with explicit offsets; naive datetimes are rejected.

## Docker

`backend/Dockerfile` builds a python:3.13-slim image (non-root user, gunicorn). The root-level `docker-compose.yml` runs the full stack — Postgres 17, Redis 7, API, Celery worker, Celery Beat:

```bash
docker compose up --build        # from the repo root
```

The API container runs migrations + collectstatic on start (`RUN_MIGRATIONS=1`); worker and beat wait for the API healthcheck. Static files are served by WhiteNoise. All settings are overridable via environment variables (or a root `.env`) — set `SECRET_KEY`, `ALLOWED_HOSTS`, `SECURE_SSL_REDIRECT=True`, and the Twilio vars + `NOTIFICATION_PROVIDER=apps.notifications.providers.twilio.TwilioProvider` for production.

## Not Yet Implemented

- Review API endpoints (the `Review` model and admin exist; no public CRUD yet).
- Email provider (the `email` channel exists on the model; `TwilioProvider` handles SMS/WhatsApp, `ConsoleProvider` accepts everything).
