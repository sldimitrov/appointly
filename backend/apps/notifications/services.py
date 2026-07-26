"""Notification business logic."""

import logging
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.utils.module_loading import import_string

from apps.appointments.models import Appointment
from apps.notifications.models import Notification, NotificationStatus, NotificationType
from apps.notifications.providers.base import NotificationProvider, ProviderError

logger = logging.getLogger(__name__)


def get_provider() -> NotificationProvider:
    """Instantiate the provider configured in ``settings.NOTIFICATION_PROVIDER``."""
    provider_cls: type[NotificationProvider] = import_string(settings.NOTIFICATION_PROVIDER)
    return provider_cls()


class NotificationService:
    """Creates reminders and sends notifications through the active provider."""

    @staticmethod
    def schedule_reminder(
        appointment: Appointment,
        channel: str = NotificationType.SMS,
    ) -> Notification | None:
        """Create a pending reminder based on the business's reminder offset.

        Example: appointment at 15:00 with a 60-minute business default
        creates a reminder scheduled for 14:00. Reminders that would land
        in the past are skipped.
        """
        business = appointment.customer.business
        scheduled_for = appointment.start_datetime - timedelta(
            minutes=business.reminder_default_minutes
        )
        if scheduled_for <= timezone.now():
            logger.info(
                "Skipping reminder for appointment %s: %s is in the past.",
                appointment.pk,
                scheduled_for,
            )
            return None
        return Notification.objects.create(
            appointment=appointment,
            type=channel,
            scheduled_for=scheduled_for,
            status=NotificationStatus.PENDING,
        )

    @staticmethod
    def cancel_pending_for_appointment(appointment: Appointment) -> int:
        """Delete pending notifications for an appointment (e.g. on cancel)."""
        deleted, _ = appointment.notifications.filter(
            status=NotificationStatus.PENDING
        ).delete()
        return deleted

    @staticmethod
    def due_notification_ids() -> list[str]:
        """Return ids of pending notifications whose send time has arrived."""
        return list(
            Notification.objects.filter(
                status=NotificationStatus.PENDING,
                scheduled_for__lte=timezone.now(),
            ).values_list("id", flat=True)
        )

    @staticmethod
    def build_reminder_message(notification: Notification) -> str:
        """Compose the reminder text in the business's local timezone."""
        appointment = notification.appointment
        business = appointment.customer.business
        local_start = appointment.start_datetime.astimezone(business.tzinfo)
        return (
            f"Hi {appointment.customer.first_name}, this is a reminder of your "
            f"{appointment.service.name} appointment at {business.business_name} "
            f"on {local_start:%b %d at %H:%M}."
        )

    @classmethod
    def send(cls, notification_id: str) -> bool:
        """Send a single notification and record the outcome.

        Returns True when delivered. Non-pending notifications are ignored
        (idempotency guard against double dispatch).
        """
        notification = (
            Notification.objects.select_related(
                "appointment__customer__business", "appointment__service"
            )
            .filter(pk=notification_id)
            .first()
        )
        if notification is None or notification.status != NotificationStatus.PENDING:
            logger.info("Notification %s skipped (missing or not pending).", notification_id)
            return False

        recipient = (
            notification.appointment.customer.email
            if notification.type == NotificationType.EMAIL
            else notification.appointment.customer.phone
        )
        message = cls.build_reminder_message(notification)

        try:
            get_provider().send(recipient=recipient, message=message, channel=notification.type)
        except ProviderError:
            logger.exception("Failed to send notification %s", notification.pk)
            notification.status = NotificationStatus.FAILED
            notification.save(update_fields=["status", "updated_at"])
            return False

        notification.status = NotificationStatus.SENT
        notification.sent_at = timezone.now()
        notification.save(update_fields=["status", "sent_at", "updated_at"])
        return True
