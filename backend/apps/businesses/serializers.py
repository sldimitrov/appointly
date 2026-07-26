"""Business, Service, and Employee serializers (read/write split)."""

from rest_framework import serializers

from apps.businesses.models import Business, Employee, Service


class BusinessReadSerializer(serializers.ModelSerializer):
    """Serializer for returning the owner's business."""

    class Meta:
        model = Business
        fields = [
            "id",
            "business_name",
            "phone",
            "address",
            "timezone",
            "reminder_default_minutes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class BusinessWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating the owner's business."""

    class Meta:
        model = Business
        fields = ["business_name", "phone", "address", "timezone", "reminder_default_minutes"]


class ServiceReadSerializer(serializers.ModelSerializer):
    """Serializer for returning services."""

    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "duration_minutes",
            "price",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ServiceWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating services."""

    class Meta:
        model = Service
        fields = ["name", "duration_minutes", "price", "active"]


class EmployeeReadSerializer(serializers.ModelSerializer):
    """Serializer for returning employees."""

    class Meta:
        model = Employee
        fields = ["id", "name", "phone", "email", "active", "created_at", "updated_at"]
        read_only_fields = fields


class EmployeeWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating employees."""

    class Meta:
        model = Employee
        fields = ["name", "phone", "email", "active"]
