"""Appointment business logic."""

import logging
from datetime import datetime, timedelta
from typing import Any

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.appointments.models import ACTIVE_STATUSES, Appointment, AppointmentStatus
from apps.businesses.models import Business, Employee, Service
from apps.customers.models import Customer
from apps.notifications.services import NotificationService

logger = logging.getLogger(__name__)

# Allowed status transitions.
_TRANSITIONS: dict[str, set[str]] = {
    AppointmentStatus.SCHEDULED: {
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.CANCELLED,
        AppointmentStatus.COMPLETED,
        AppointmentStatus.NO_SHOW,
    },
    AppointmentStatus.CONFIRMED: {
        AppointmentStatus.COMPLETED,
        AppointmentStatus.CANCELLED,
        AppointmentStatus.NO_SHOW,
    },
    AppointmentStatus.COMPLETED: set(),
    AppointmentStatus.CANCELLED: set(),
    AppointmentStatus.NO_SHOW: set(),
}


class AppointmentService:
    """Creates and mutates appointments, enforcing business rules."""

    @staticmethod
    def _validate_ownership(
        business: Business,
        customer: Customer,
        employee: Employee,
        service: Service,
    ) -> None:
        """Ensure all related objects belong to the owner's business."""
        errors: dict[str, str] = {}
        if customer.business_id != business.pk:
            errors["customer"] = "Customer does not belong to your business."
        if employee.business_id != business.pk:
            errors["employee"] = "Employee does not belong to your business."
        if service.business_id != business.pk:
            errors["service"] = "Service does not belong to your business."
        if errors:
            raise ValidationError(errors)

    @classmethod
    @transaction.atomic
    def create(cls, *, business: Business, data: dict[str, Any]) -> Appointment:
        """Create an appointment and schedule its reminder.

        ``end_datetime`` defaults to ``start + service.duration_minutes``.
        The employee row is locked to prevent concurrent double-booking.
        """
        customer: Customer = data["customer"]
        service: Service = data["service"]
        # Lock the employee to serialize overlapping booking attempts.
        employee = Employee.objects.select_for_update().get(pk=data["employee"].pk)

        cls._validate_ownership(business, customer, employee, service)
        if not employee.active:
            raise ValidationError({"employee": "Employee is not active."})
        if not service.active:
            raise ValidationError({"service": "Service is not active."})

        start: datetime = data["start_datetime"]
        end: datetime = data.get("end_datetime") or start + timedelta(
            minutes=service.duration_minutes
        )

        appointment = Appointment(
            customer=customer,
            employee=employee,
            service=service,
            start_datetime=start,
            end_datetime=end,
            status=data.get("status", AppointmentStatus.SCHEDULED),
        )
        appointment.full_clean()
        appointment.save()  # triggers the reminder-scheduling signal (see signals.py)

        logger.info("Appointment %s created for business %s", appointment.pk, business.pk)
        return appointment

    @classmethod
    @transaction.atomic
    def update(
        cls, *, business: Business, appointment: Appointment, data: dict[str, Any]
    ) -> Appointment:
        """Update an appointment; reschedules the reminder if the start moved."""
        customer = data.get("customer", appointment.customer)
        service = data.get("service", appointment.service)
        employee_obj = data.get("employee", appointment.employee)
        employee = Employee.objects.select_for_update().get(pk=employee_obj.pk)
        cls._validate_ownership(business, customer, employee, service)

        old_start = appointment.start_datetime
        appointment.customer = customer
        appointment.employee = employee
        appointment.service = service
        appointment.start_datetime = data.get("start_datetime", appointment.start_datetime)
        if "end_datetime" in data:
            appointment.end_datetime = data["end_datetime"]
        elif "start_datetime" in data or "service" in data:
            appointment.end_datetime = appointment.start_datetime + timedelta(
                minutes=service.duration_minutes
            )
        appointment.status = data.get("status", appointment.status)
        appointment.full_clean()
        appointment.save()

        if appointment.start_datetime != old_start:
            NotificationService.cancel_pending_for_appointment(appointment)
            if appointment.status in ACTIVE_STATUSES:
                NotificationService.schedule_reminder(appointment)
        return appointment

    @staticmethod
    @transaction.atomic
    def change_status(*, appointment: Appointment, new_status: str) -> Appointment:
        """Apply a status transition, enforcing the lifecycle state machine."""
        allowed = _TRANSITIONS.get(appointment.status, set())
        if new_status not in allowed:
            raise ValidationError(
                {"status": f"Cannot transition from {appointment.status} to {new_status}."}
            )
        appointment.status = new_status
        appointment.save(update_fields=["status", "updated_at"])
        if new_status in (AppointmentStatus.CANCELLED, AppointmentStatus.COMPLETED):
            NotificationService.cancel_pending_for_appointment(appointment)
        logger.info("Appointment %s -> %s", appointment.pk, new_status)
        return appointment
