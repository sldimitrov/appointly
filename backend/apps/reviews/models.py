"""Review models."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.appointments.models import Appointment
from apps.common.models import BaseModel


class Review(BaseModel):
    """A customer's rating of a completed appointment."""

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name="review")
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.rating}/5 for {self.appointment_id}"
