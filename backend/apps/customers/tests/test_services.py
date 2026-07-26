"""CustomerService tests."""

import pytest
from django.core.exceptions import ValidationError

from apps.common.factories import CustomerFactory
from apps.customers.services import CustomerService

pytestmark = pytest.mark.django_db


def test_create_normalizes_phone(business):
    """Phone numbers are stored in E.164."""
    customer = CustomerService.create(
        business=business,
        data={"first_name": "Ana", "phone": "+1 (415) 555-2671"},
    )
    assert customer.phone == "+14155552671"


def test_create_rejects_duplicate_phone(business):
    """Duplicate (business, phone) is rejected with a clear error."""
    CustomerFactory(business=business, phone="+14155552671")
    with pytest.raises(ValidationError) as exc:
        CustomerService.create(
            business=business,
            data={"first_name": "Dup", "phone": "+14155552671"},
        )
    assert "phone" in exc.value.message_dict


def test_same_phone_allowed_across_businesses(business, other_business):
    """The uniqueness constraint is per business, not global."""
    CustomerFactory(business=business, phone="+14155552671")
    customer = CustomerService.create(
        business=other_business,
        data={"first_name": "Ok", "phone": "+14155552671"},
    )
    assert customer.pk is not None


def test_create_rejects_invalid_phone(business):
    """Garbage phone numbers are rejected."""
    with pytest.raises(ValidationError):
        CustomerService.create(business=business, data={"first_name": "X", "phone": "12345"})


def test_update_rechecks_duplicates(business):
    """Updating to another customer's phone is rejected."""
    CustomerFactory(business=business, phone="+14155552671")
    victim = CustomerFactory(business=business, phone="+14155552672")
    with pytest.raises(ValidationError):
        CustomerService.update(customer=victim, data={"phone": "+14155552671"})
