"""Appointment API tests."""

from datetime import timedelta

import pytest
from django.utils import timezone

from apps.common.factories import CustomerFactory, EmployeeFactory, ServiceFactory
from apps.notifications.models import Notification

pytestmark = pytest.mark.django_db

URL = "/api/v1/appointments/"


@pytest.fixture
def payload(business):
    """A valid appointment payload for the owner's business."""
    return {
        "customer": str(CustomerFactory(business=business).pk),
        "employee": str(EmployeeFactory(business=business).pk),
        "service": str(ServiceFactory(business=business, duration_minutes=30).pk),
        "start_datetime": (timezone.now() + timedelta(hours=5)).isoformat(),
    }


def test_create_appointment_and_reminder(auth_client, business, payload):
    """POST creates the appointment and its reminder notification."""
    response = auth_client.post(URL, payload)
    assert response.status_code == 201, response.json()
    body = response.json()
    # Read serializer nests related objects.
    assert body["customer"]["id"] == payload["customer"]
    assert body["status"] == "scheduled"
    assert Notification.objects.filter(appointment_id=body["id"]).count() == 1


def test_naive_datetime_rejected(auth_client, business, payload):
    """Naive datetimes are rejected by the write serializer."""
    payload["start_datetime"] = "2030-01-01T10:00:00"
    response = auth_client.post(URL, payload)
    assert response.status_code == 400


def test_overlap_returns_400(auth_client, business, payload):
    """Overlapping bookings for the same employee return 400."""
    assert auth_client.post(URL, payload).status_code == 201
    response = auth_client.post(URL, payload)
    assert response.status_code == 400
    assert "start_datetime" in response.json()


def test_foreign_customer_rejected(auth_client, business, other_business, payload):
    """Using another business's customer returns 400 (ownership check)."""
    payload["customer"] = str(CustomerFactory(business=other_business).pk)
    response = auth_client.post(URL, payload)
    assert response.status_code == 400


def test_status_transition_endpoint(auth_client, business, payload):
    """POST /appointments/{id}/status/ transitions the lifecycle."""
    appointment_id = auth_client.post(URL, payload).json()["id"]
    response = auth_client.post(f"{URL}{appointment_id}/status/", {"status": "confirmed"})
    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"
    # Completed is terminal: going back to scheduled fails.
    auth_client.post(f"{URL}{appointment_id}/status/", {"status": "completed"})
    response = auth_client.post(f"{URL}{appointment_id}/status/", {"status": "scheduled"})
    assert response.status_code == 400
