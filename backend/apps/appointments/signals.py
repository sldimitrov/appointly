"""Signal handlers for Appointment lifecycle events.

Reminder scheduling lives here (rather than only inside
``AppointmentService.create``) so it fires uniformly no matter how an
appointment is created: through the API, the Django admin, the shell, or
test factories/fixtures.
"""

import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.appointments.models import ACTIVE_STATUSES, Appointment

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Appointment, dispatch_uid="appointments.schedule_reminder_on_create")
def schedule_reminder_on_create(sender, instance: Appointment, created: bool, **kwargs) -> None:
    """Schedule a reminder the first time an active appointment is saved."""
    if not created or instance.status not in ACTIVE_STATUSES:
        return

    # Imported here to avoid a settings-time circular import between the
    # appointments and notifications apps.
    from apps.notifications.services import NotificationService

    NotificationService.schedule_reminder(instance)
