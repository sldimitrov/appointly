"""Notification provider interface."""

from abc import ABC, abstractmethod


class ProviderError(Exception):
    """Raised when a provider fails to deliver a message."""


class UnsupportedChannelError(ProviderError):
    """Raised when a provider does not support the requested channel."""


class NotificationProvider(ABC):
    """Interface every delivery provider must implement.

    Implementations are pluggable via the ``NOTIFICATION_PROVIDER`` setting
    (a dotted path resolved with ``django.utils.module_loading.import_string``).
    """

    @abstractmethod
    def send(self, *, recipient: str, message: str, channel: str) -> str:
        """Deliver ``message`` to ``recipient`` over ``channel``.

        Args:
            recipient: Destination address (E.164 phone number or email).
            message: Message body.
            channel: One of ``NotificationType`` values ("sms", "email", "whatsapp").

        Returns:
            A provider-side message identifier.

        Raises:
            ProviderError: on delivery failure.
            UnsupportedChannelError: if the channel is not supported.
        """
