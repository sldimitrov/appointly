"""Permission tests."""

import pytest

pytestmark = pytest.mark.django_db

CUSTOMERS_URL = "/api/v1/customers/"


def test_unauthenticated_is_rejected(api_client):
    """Anonymous requests get 401."""
    assert api_client.get(CUSTOMERS_URL).status_code == 401


def test_owner_without_business_is_rejected(auth_client):
    """Authenticated owners without a business get 403."""
    response = auth_client.get(CUSTOMERS_URL)
    assert response.status_code == 403
    assert "business" in response.json()["detail"].lower()


def test_owner_with_business_is_allowed(auth_client, business):
    """Owners with a business can list."""
    assert auth_client.get(CUSTOMERS_URL).status_code == 200
