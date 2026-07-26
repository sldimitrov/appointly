"""Shared view base classes."""

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer

from apps.businesses.models import Business
from apps.common.permissions import HasBusiness


class BusinessScopedViewSet(viewsets.ModelViewSet):
    """ModelViewSet whose queryset is always scoped to the owner's business.

    Subclasses set ``read_serializer_class`` / ``write_serializer_class``
    and implement ``get_queryset`` filtered by ``self.business``.
    """

    permission_classes = [IsAuthenticated, HasBusiness]
    read_serializer_class: type[BaseSerializer] | None = None
    write_serializer_class: type[BaseSerializer] | None = None

    @property
    def business(self) -> Business:
        """The authenticated owner's business."""
        return self.request.user.business

    def get_serializer_class(self) -> type[BaseSerializer]:
        """Use the write serializer for mutations, read serializer otherwise."""
        if self.action in ("create", "update", "partial_update"):
            assert self.write_serializer_class is not None
            return self.write_serializer_class
        assert self.read_serializer_class is not None
        return self.read_serializer_class

    def _read_data(self, instance) -> dict:
        """Serialize an instance with the read serializer."""
        assert self.read_serializer_class is not None
        return self.read_serializer_class(instance, context=self.get_serializer_context()).data

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Validate with the write serializer, respond with the read one."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(self._read_data(serializer.instance), status=status.HTTP_201_CREATED)

    def update(self, request: Request, *args, **kwargs) -> Response:
        """Validate with the write serializer, respond with the read one."""
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(self._read_data(serializer.instance))
