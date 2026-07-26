"""NotificationService tests."""

from datetime import timedelta

import pytest
from django.utils import timezone

from apps.appointments.models import AppointmentStatus
from apps.appointments.services import AppointmentService
from apps.common.factories import AppointmentFactory, CustomerFactory
from apps.notifications.models import Notification, NotificationStatus
from apps.notifications.services import NotificationService

pytestmark = pytest.mark.django_db


def test_reminder_scheduled_at_business_offset(business):
    """Appointment at T with 60-min default -> reminder at T-60min."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    notification = NotificationService.schedule_reminder(appointment)
    assert notification is not None
    assert notification.scheduled_for == appointment.start_datetime - timedelta(minutes=60)
    assert notification.status == NotificationStatus.PENDING


def test_reminder_in_past_is_skipped(business):
    """No reminder is created when the send time already passed."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(minutes=30)
    )
    assert NotificationService.schedule_reminder(appointment) is None


def test_send_marks_sent(business):
    """Sending via the console provider marks the notification Sent."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    notification = NotificationService.schedule_reminder(appointment)
    assert NotificationService.send(str(notification.pk)) is True
    notification.refresh_from_db()
    assert notification.status == NotificationStatus.SENT
    assert notification.sent_at is not None


def test_send_is_idempotent(business):
    """A second send of the same notification is a no-op."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    notification = NotificationService.schedule_reminder(appointment)
    assert NotificationService.send(str(notification.pk)) is True
    assert NotificationService.send(str(notification.pk)) is False


def test_due_ids_only_returns_due_pending(business):
    """Only pending notifications whose time arrived are due."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    future = NotificationService.schedule_reminder(appointment)
    due = Notification.objects.create(
        appointment=appointment,
        type="sms",
        scheduled_for=timezone.now() - timedelta(minutes=1),
    )
    ids = NotificationService.due_notification_ids()
    assert due.pk in ids
    assert future.pk not in ids


def test_cancelling_appointment_removes_pending_reminder(business):
    """Cancelling an appointment deletes its pending reminders."""
    customer = CustomerFactory(business=business)
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    NotificationService.schedule_reminder(appointment)
    AppointmentService.change_status(
        appointment=appointment, new_status=AppointmentStatus.CANCELLED
    )
    assert appointment.notifications.filter(status=NotificationStatus.PENDING).count() == 0


def test_reminder_message_uses_business_timezone(business):
    """Message renders the start time in the business's local timezone."""
    customer = CustomerFactory(business=business, first_name="Ana")
    appointment = AppointmentFactory(
        customer=customer, start_datetime=timezone.now() + timedelta(hours=5)
    )
    notification = NotificationService.schedule_reminder(appointment)
    message = NotificationService.build_reminder_message(notification)
    local = appointment.start_datetime.astimezone(business.tzinfo)
    assert "Ana" in message
    assert f"{local:%H:%M}" in message
