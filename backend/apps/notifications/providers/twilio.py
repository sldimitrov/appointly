"""Twilio-backed notification provider (SMS and WhatsApp)."""

import logging

from django.conf import settings

from apps.notifications.models import NotificationType
from apps.notifications.providers.base import (
    NotificationProvider,
    ProviderError,
    UnsupportedChannelError,
)

logger = logging.getLogger(__name__)


class TwilioProvider(NotificationProvider):
    """Send SMS / WhatsApp messages through the Twilio REST API."""

    def __init__(self) -> None:
        # Imported lazily so the SDK is only required when this provider is active.
        from twilio.rest import Client

        self._client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        self._from_number: str = settings.TWILIO_FROM_NUMBER

    def send(self, *, recipient: str, message: str, channel: str) -> str:
        """Send a message via Twilio. See ``NotificationProvider.send``."""
        from twilio.base.exceptions import TwilioException

        if channel == NotificationType.SMS:
            to, from_ = recipient, self._from_number
        elif channel == NotificationType.WHATSAPP:
            to, from_ = f"whatsapp:{recipient}", f"whatsapp:{self._from_number}"
        else:
            raise UnsupportedChannelError(f"TwilioProvider does not support {channel!r}.")

        try:
            result = self._client.messages.create(to=to, from_=from_, body=message)
        except TwilioException as exc:
            logger.exception("Twilio delivery failed for %s", recipient)
            raise ProviderError(str(exc)) from exc

        logger.info("Twilio message %s sent to %s", result.sid, recipient)
        return result.sid or ""
