"""Console provider for development and testing: logs instead of sending."""

import logging
import uuid

from apps.notifications.providers.base import NotificationProvider

logger = logging.getLogger(__name__)


class ConsoleProvider(NotificationProvider):
    """Log messages instead of delivering them. Supports every channel."""

    def send(self, *, recipient: str, message: str, channel: str) -> str:
        """Log the message and return a fake message id."""
        fake_id = f"console-{uuid.uuid4()}"
        logger.info("[%s] to=%s id=%s body=%r", channel, recipient, fake_id, message)
        return fake_id
