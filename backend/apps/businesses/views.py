"""Business, Service, and Employee API views."""

from django.db.models import QuerySet
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer

from apps.businesses.models import Business, Employee, Service
from apps.businesses.serializers import (
    BusinessReadSerializer,
    BusinessWriteSerializer,
    EmployeeReadSerializer,
    EmployeeWriteSerializer,
    ServiceReadSerializer,
    ServiceWriteSerializer,
)
from apps.common.views import BusinessScopedViewSet


class BusinessViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Manage the owner's single business (create once, then read/update)."""

    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet[Business]:
        """Only the owner's own business."""
        return Business.objects.filter(owner=self.request.user)

    def get_serializer_class(self) -> type[BaseSerializer]:
        if self.action in ("create", "update", "partial_update"):
            return BusinessWriteSerializer
        return BusinessReadSerializer

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Create the owner's business; reject a second one."""
        if hasattr(request.user, "business"):
            return Response(
                {"detail": "You already have a business."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        read = BusinessReadSerializer(serializer.instance)
        return Response(read.data, status=status.HTTP_201_CREATED)


class ServiceViewSet(BusinessScopedViewSet):
    """CRUD for the owner's services."""

    read_serializer_class = ServiceReadSerializer
    write_serializer_class = ServiceWriteSerializer

    def get_queryset(self) -> QuerySet[Service]:
        """Only services of the owner's business."""
        return Service.objects.filter(business=self.business)

    def perform_create(self, serializer: BaseSerializer) -> None:
        serializer.save(business=self.business)


class EmployeeViewSet(BusinessScopedViewSet):
    """CRUD for the owner's employees."""

    read_serializer_class = EmployeeReadSerializer
    write_serializer_class = EmployeeWriteSerializer

    def get_queryset(self) -> QuerySet[Employee]:
        """Only employees of the owner's business."""
        return Employee.objects.filter(business=self.business)

    def perform_create(self, serializer: BaseSerializer) -> None:
        serializer.save(business=self.business)
