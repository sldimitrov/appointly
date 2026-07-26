"""API exception handling.

Services raise plain Django ``ValidationError`` so the service layer stays
framework-agnostic; this handler converts them to DRF 400 responses.
"""

import logging
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import exceptions as drf_exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


def api_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """Convert Django validation errors to DRF validation errors, then delegate."""
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        exc = drf_exceptions.ValidationError(detail=detail)
    return drf_exception_handler(exc, context)
