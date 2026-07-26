# Appointly

Appointment management SaaS for barbers, salons, and studios — monorepo.

```
appointly/
├── backend/    # Django REST Framework API (see backend/README.md for full docs)
└── frontend/   # Vite + React demo client (appointments dashboard)
```

## Run the backend

```bash
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements\development.txt
python manage.py migrate
python manage.py runserver
```

API docs: http://127.0.0.1:8000/api/docs/ — full technical documentation in `backend/README.md`.

## Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Opens http://localhost:5173 — the Vite dev server proxies `/api` to Django, so run both together. Log in with an owner account (create one via `/api/v1/auth/register/` in Swagger or `python manage.py createsuperuser` + a business in the admin).

## Reminders (optional for API testing)

Celery needs Redis running on `localhost:6379` (e.g. `docker run -d -p 6379:6379 redis:7`):

```bash
cd backend
celery -A config worker --pool=solo -l info
celery -A config beat -l info
```
