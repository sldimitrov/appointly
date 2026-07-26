"""Customer serializers (read/write split)."""

from rest_framework import serializers

from apps.customers.models import Customer


class CustomerReadSerializer(serializers.ModelSerializer):
    """Serializer for returning customers."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "email",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class CustomerWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating customers.

    ``business`` is injected from the authenticated owner in the service layer,
    never accepted from the client.
    """

    class Meta:
        model = Customer
        fields = ["first_name", "last_name", "phone", "email", "notes"]
