"""Celery tasks for notifications."""

import logging

from celery import shared_task

from apps.notifications.services import NotificationService

logger = logging.getLogger(__name__)


@shared_task(name="apps.notifications.tasks.dispatch_due_notifications")
def dispatch_due_notifications() -> int:
    """Beat task: fan out one send task per due pending notification.

    Returns the number of notifications enqueued.
    """
    ids = NotificationService.due_notification_ids()
    for notification_id in ids:
        send_notification.delay(str(notification_id))
    if ids:
        logger.info("Enqueued %d due notifications.", len(ids))
    return len(ids)


@shared_task(
    name="apps.notifications.tasks.send_notification",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    autoretry_for=(Exception,),
    retry_backoff=True,
)
def send_notification(self, notification_id: str) -> bool:
    """Send a single notification via the service layer (with retries)."""
    return NotificationService.send(notification_id)
