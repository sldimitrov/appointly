"""App configuration for the appointments app."""

from django.apps import AppConfig


class AppointmentsConfig(AppConfig):
    """Configuration for the appointments app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.appointments"

    def ready(self) -> None:
        """Connect signal handlers once the app registry is ready."""
        from apps.appointments import signals  # noqa: F401
