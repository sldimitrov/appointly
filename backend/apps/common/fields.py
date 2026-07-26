"""Shared serializer fields."""

from datetime import datetime

from django.utils import timezone
from rest_framework import serializers


class AwareDateTimeField(serializers.DateTimeField):
    """DateTimeField that rejects naive input instead of silently localizing."""

    def enforce_timezone(self, value: datetime) -> datetime:
        if timezone.is_naive(value):
            raise serializers.ValidationError(
                "Datetime must be timezone-aware (include a UTC offset)."
            )
        return super().enforce_timezone(value)
