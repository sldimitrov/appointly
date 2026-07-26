"""Customer API tests."""

import pytest

from apps.common.factories import CustomerFactory

pytestmark = pytest.mark.django_db

URL = "/api/v1/customers/"


def test_create_customer(auth_client, business):
    """POST creates a customer scoped to the owner's business."""
    response = auth_client.post(
        URL,
        {"first_name": "Ana", "last_name": "Iv", "phone": "+14155552671"},
    )
    assert response.status_code == 201
    assert business.customers.filter(phone="+14155552671").exists()


def test_duplicate_phone_returns_400(auth_client, business):
    """Duplicate (business, phone) surfaces as a 400 with field error."""
    CustomerFactory(business=business, phone="+14155552671")
    response = auth_client.post(URL, {"first_name": "Dup", "phone": "+14155552671"})
    assert response.status_code == 400
    assert "phone" in response.json()


def test_invalid_phone_returns_400(auth_client, business):
    """Model-level phone validation surfaces as 400."""
    response = auth_client.post(URL, {"first_name": "X", "phone": "not-a-phone"})
    assert response.status_code == 400


def test_list_is_tenant_scoped(auth_client, business, other_business):
    """Owners only see their own customers."""
    mine = CustomerFactory(business=business)
    CustomerFactory(business=other_business)
    data = auth_client.get(URL).json()
    ids = [row["id"] for row in data["results"]]
    assert ids == [str(mine.pk)]


def test_cannot_retrieve_foreign_customer(auth_client, business, other_business):
    """Another tenant's customer 404s (no existence leak)."""
    foreign = CustomerFactory(business=other_business)
    assert auth_client.get(f"{URL}{foreign.pk}/").status_code == 404


def test_update_and_delete(auth_client, business):
    """PATCH and DELETE work on own customers."""
    customer = CustomerFactory(business=business)
    response = auth_client.patch(f"{URL}{customer.pk}/", {"first_name": "Renamed"})
    assert response.status_code == 200
    assert auth_client.delete(f"{URL}{customer.pk}/").status_code == 204
