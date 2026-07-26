"""Customer API views."""

from django.db.models import QuerySet
from rest_framework.serializers import BaseSerializer

from apps.common.views import BusinessScopedViewSet
from apps.customers.models import Customer
from apps.customers.serializers import CustomerReadSerializer, CustomerWriteSerializer
from apps.customers.services import CustomerService


class CustomerViewSet(BusinessScopedViewSet):
    """CRUD for the owner's customers."""

    read_serializer_class = CustomerReadSerializer
    write_serializer_class = CustomerWriteSerializer
    search_fields = ["first_name", "last_name", "phone"]

    def get_queryset(self) -> QuerySet[Customer]:
        """Only customers of the owner's business."""
        return Customer.objects.filter(business=self.business)

    def perform_create(self, serializer: BaseSerializer) -> None:
        """Delegate creation to the service layer."""
        serializer.instance = CustomerService.create(
            business=self.business, data=serializer.validated_data
        )

    def perform_update(self, serializer: BaseSerializer) -> None:
        """Delegate update to the service layer."""
        serializer.instance = CustomerService.update(
            customer=serializer.instance, data=serializer.validated_data
        )
