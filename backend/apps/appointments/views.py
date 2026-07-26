"""Appointment API views."""

from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer

from apps.appointments.models import Appointment
from apps.appointments.serializers import (
    AppointmentReadSerializer,
    AppointmentStatusSerializer,
    AppointmentWriteSerializer,
)
from apps.appointments.services import AppointmentService
from apps.common.views import BusinessScopedViewSet


class AppointmentViewSet(BusinessScopedViewSet):
    """CRUD + status transitions for the owner's appointments."""

    read_serializer_class = AppointmentReadSerializer
    write_serializer_class = AppointmentWriteSerializer
    filterset_fields = ["status", "employee", "customer"]

    def get_queryset(self) -> QuerySet[Appointment]:
        """Only appointments belonging to the owner's business."""
        return Appointment.objects.filter(customer__business=self.business).select_related(
            "customer", "employee", "service"
        )

    def get_serializer_class(self) -> type[BaseSerializer]:
        if self.action == "set_status":
            return AppointmentStatusSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer: BaseSerializer) -> None:
        """Delegate creation (incl. overlap checks, reminder) to the service."""
        serializer.instance = AppointmentService.create(
            business=self.business, data=serializer.validated_data
        )

    def perform_update(self, serializer: BaseSerializer) -> None:
        """Delegate update to the service layer."""
        serializer.instance = AppointmentService.update(
            business=self.business,
            appointment=serializer.instance,
            data=serializer.validated_data,
        )

    @extend_schema(responses=AppointmentReadSerializer)
    @action(detail=True, methods=["post"], url_path="status")
    def set_status(self, request: Request, pk: str | None = None) -> Response:
        """Transition an appointment's status (confirm/cancel/complete/no-show)."""
        appointment = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appointment = AppointmentService.change_status(
            appointment=appointment, new_status=serializer.validated_data["status"]
        )
        return Response(AppointmentReadSerializer(appointment).data)
