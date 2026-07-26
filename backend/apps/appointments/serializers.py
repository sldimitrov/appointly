"""Appointment serializers (read/write split)."""

from rest_framework import serializers

from apps.appointments.models import Appointment, AppointmentStatus
from apps.businesses.serializers import EmployeeReadSerializer, ServiceReadSerializer
from apps.common.fields import AwareDateTimeField
from apps.customers.serializers import CustomerReadSerializer


class AppointmentReadSerializer(serializers.ModelSerializer):
    """Serializer for returning appointments with nested related objects."""

    customer = CustomerReadSerializer(read_only=True)
    employee = EmployeeReadSerializer(read_only=True)
    service = ServiceReadSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "customer",
            "employee",
            "service",
            "start_datetime",
            "end_datetime",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class AppointmentWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating appointments.

    ``end_datetime`` is optional: when omitted it is derived from the
    service duration in the service layer. Cross-business ownership of
    customer/employee/service is validated in ``AppointmentService``.
    """

    start_datetime = AwareDateTimeField()
    end_datetime = AwareDateTimeField(required=False)

    class Meta:
        model = Appointment
        fields = ["customer", "employee", "service", "start_datetime", "end_datetime", "status"]

    def validate(self, attrs: dict) -> dict:
        """Validate time ordering when both datetimes are provided."""
        start = attrs.get("start_datetime")
        end = attrs.get("end_datetime")
        if start and end and end <= start:
            raise serializers.ValidationError({"end_datetime": "End must be after start."})
        return attrs


class AppointmentStatusSerializer(serializers.Serializer):
    """Payload for status transitions (e.g. confirm, cancel, complete)."""

    status = serializers.ChoiceField(choices=AppointmentStatus.choices)
