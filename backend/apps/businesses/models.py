"""Business domain models: Business, Service, Employee."""

from zoneinfo import ZoneInfo, available_timezones

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.common.models import BaseModel
from apps.common.validators import validate_phone_number

TIMEZONE_CHOICES = sorted((tz, tz) for tz in available_timezones())


class Business(BaseModel):
    """A business (barbershop, salon, studio) owned by exactly one user."""

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="business",
    )
    business_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=32, validators=[validate_phone_number])
    address = models.TextField(blank=True)
    timezone = models.CharField(max_length=64, choices=TIMEZONE_CHOICES, default="Europe/Sofia")
    reminder_default_minutes = models.PositiveIntegerField(
        default=60,
        help_text="How many minutes before an appointment the reminder is sent.",
    )

    class Meta:
        verbose_name_plural = "businesses"

    def __str__(self) -> str:
        return self.business_name

    @property
    def tzinfo(self) -> ZoneInfo:
        """The business's timezone as a ``ZoneInfo`` instance."""
        return ZoneInfo(self.timezone)


class Service(BaseModel):
    """A bookable service offered by a business."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="services")
    name = models.CharField(max_length=255)
    duration_minutes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "name"], name="unique_service_per_business"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.duration_minutes} min)"


class Employee(BaseModel):
    """A staff member who performs appointments."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="employees")
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=32, blank=True, validators=[validate_phone_number])
    email = models.EmailField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name
