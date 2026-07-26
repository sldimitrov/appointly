"""Model tests for businesses."""

from zoneinfo import ZoneInfo

import pytest
from django.db import IntegrityError

from apps.common.factories import BusinessFactory, ServiceFactory

pytestmark = pytest.mark.django_db


def test_base_model_uuid_and_timestamps(business):
    """BaseModel provides UUID pk and timestamps."""
    assert business.pk is not None
    assert len(str(business.pk)) == 36  # UUID
    assert business.created_at is not None
    assert business.updated_at is not None


def test_one_business_per_owner(business):
    """A second business for the same owner is rejected at the DB level."""
    with pytest.raises(IntegrityError):
        BusinessFactory(owner=business.owner)


def test_tzinfo_property(business):
    """tzinfo resolves the stored timezone name."""
    assert business.tzinfo == ZoneInfo("Europe/Sofia")


def test_unique_service_name_per_business(business):
    """Duplicate service names within one business are rejected."""
    ServiceFactory(business=business, name="Fade")
    with pytest.raises(IntegrityError):
        ServiceFactory(business=business, name="Fade")


def test_str_representations(business):
    """__str__ methods are human-readable."""
    assert str(business) == business.business_name
