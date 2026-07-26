"""Customer business logic."""

import logging
from typing import Any

import phonenumbers
from django.core.exceptions import ValidationError

from apps.businesses.models import Business
from apps.customers.models import Customer

logger = logging.getLogger(__name__)


class CustomerService:
    """Creates and updates customers with duplicate/phone validation."""

    @staticmethod
    def normalize_phone(phone: str) -> str:
        """Normalize a phone number to E.164 (e.g. ``+15551234567``)."""
        try:
            parsed = phonenumbers.parse(phone, None)
        except phonenumbers.NumberParseException as exc:
            raise ValidationError({"phone": "Enter a valid international phone number."}) from exc
        if not phonenumbers.is_valid_number(parsed):
            raise ValidationError({"phone": "Enter a valid phone number."})
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)

    @classmethod
    def create(cls, *, business: Business, data: dict[str, Any]) -> Customer:
        """Create a customer, rejecting duplicates on (business, phone)."""
        phone = cls.normalize_phone(data["phone"])
        if business.customers.filter(phone=phone).exists():
            raise ValidationError({"phone": "A customer with this phone number already exists."})
        customer = Customer(business=business, **{**data, "phone": phone})
        customer.full_clean()
        customer.save()
        logger.info("Customer %s created for business %s", customer.pk, business.pk)
        return customer

    @classmethod
    def update(cls, *, customer: Customer, data: dict[str, Any]) -> Customer:
        """Update a customer, keeping (business, phone) unique."""
        if "phone" in data:
            phone = cls.normalize_phone(data["phone"])
            duplicate = (
                customer.business.customers.filter(phone=phone).exclude(pk=customer.pk).exists()
            )
            if duplicate:
                raise ValidationError(
                    {"phone": "A customer with this phone number already exists."}
                )
            data = {**data, "phone": phone}
        for field, value in data.items():
            setattr(customer, field, value)
        customer.full_clean()
        customer.save()
        return customer
