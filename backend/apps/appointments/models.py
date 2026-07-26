"""Appointment models."""

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.businesses.models import Employee, Service
from apps.common.models import BaseModel
from apps.customers.models import Customer


class AppointmentStatus(models.TextChoices):
    """Lifecycle states of an appointment."""

    SCHEDULED = "scheduled", "Scheduled"
    CONFIRMED = "confirmed", "Confirmed"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    NO_SHOW = "no_show", "No Show"


# Statuses that block an employee's time slot.
ACTIVE_STATUSES = (AppointmentStatus.SCHEDULED, AppointmentStatus.CONFIRMED)


class Appointment(BaseModel):
    """A booked time slot for a customer with an employee and service."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="appointments")
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="appointments")
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.SCHEDULED,
    )

    class Meta:
        ordering = ["start_datetime"]
        indexes = [
            models.Index(fields=["employee", "start_datetime"]),
            models.Index(fields=["status", "start_datetime"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_datetime__gt=models.F("start_datetime")),
                name="appointment_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.customer} @ {self.start_datetime:%Y-%m-%d %H:%M} ({self.status})"

    def clean(self) -> None:
        """Validate time ordering and employee overlap."""
        super().clean()
        if self.start_datetime and self.end_datetime and self.end_datetime <= self.start_datetime:
            raise ValidationError({"end_datetime": "End must be after start."})
        if self.employee_id and self.start_datetime and self.end_datetime:
            overlapping = (
                Appointment.objects.filter(
                    employee_id=self.employee_id,
                    status__in=ACTIVE_STATUSES,
                    start_datetime__lt=self.end_datetime,
                    end_datetime__gt=self.start_datetime,
                )
                .exclude(pk=self.pk)
                .exists()
            )
            if overlapping:
                message = "This employee already has an appointment in this time range."
                raise ValidationError({"start_datetime": message})
