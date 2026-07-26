"""Celery application configuration."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("appointly")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# Static beat schedule; django-celery-beat's DatabaseScheduler picks this up
# on first run and it can then be managed from the admin.
app.conf.beat_schedule = {
    "dispatch-due-notifications": {
        "task": "apps.notifications.tasks.dispatch_due_notifications",
        "schedule": 60.0,  # every minute
    },
}
