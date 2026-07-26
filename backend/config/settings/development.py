"""Development settings."""

from .base import *  # noqa: F403
from .base import env

DEBUG = True
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

INSTALLED_APPS += ["django_extensions"]  # noqa: F405

# Eager-free local Celery; tasks still go through the broker.
CELERY_TASK_EAGER_PROPAGATES = True

# Log messages instead of hitting Twilio in development.
NOTIFICATION_PROVIDER = "apps.notifications.providers.console.ConsoleProvider"

LOGGING["root"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["apps"]["level"] = "DEBUG"  # noqa: F405
