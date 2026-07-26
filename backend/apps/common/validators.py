"""Shared validators."""

import phonenumbers
from django.core.exceptions import ValidationError


def validate_phone_number(value: str) -> None:
    """Validate that ``value`` is a possible E.164 phone number.

    Raises:
        ValidationError: if the number cannot be parsed or is invalid.
    """
    try:
        parsed = phonenumbers.parse(value, None)
    except phonenumbers.NumberParseException as exc:
        raise ValidationError(
            "Enter a valid phone number in international format, e.g. +15551234567."
        ) from exc
    if not phonenumbers.is_valid_number(parsed):
        raise ValidationError("Enter a valid phone number.")
