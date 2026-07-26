"""Customer models."""

from django.db import models

from apps.businesses.models import Business
from apps.common.models import BaseModel
from apps.common.validators import validate_phone_number


class Customer(BaseModel):
    """A client of a business, identified per-business by phone number."""

    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="customers")
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=32, validators=[validate_phone_number])
    email = models.EmailField(blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "phone"], name="unique_customer_phone_per_business"
            ),
        ]

    def __str__(self) -> str:
        return self.full_name

    @property
    def full_name(self) -> str:
        """Customer's full display name."""
        return f"{self.first_name} {self.last_name}".strip()
