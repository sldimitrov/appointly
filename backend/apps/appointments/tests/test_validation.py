"""Appointment validation tests (ordering, overlap, ownership)."""

from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.appointments.models import AppointmentStatus
from apps.appointments.services import AppointmentService
from apps.common.factories import (
    AppointmentFactory,
    CustomerFactory,
    EmployeeFactory,
    ServiceFactory,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def setup(business):
    """Customer, employee, and service all in one business."""
    return {
        "customer": CustomerFactory(business=business),
        "employee": EmployeeFactory(business=business),
        "service": ServiceFactory(business=business, duration_minutes=45),
    }


def _in(hours: int):
    return timezone.now() + timedelta(hours=hours)


def test_end_must_be_after_start(business, setup):
    """end <= start is rejected."""
    with pytest.raises(ValidationError):
        AppointmentService.create(
            business=business,
            data={**setup, "start_datetime": _in(5), "end_datetime": _in(4)},
        )


def test_end_datetime_derived_from_service_duration(business, setup):
    """Omitted end_datetime = start + service duration."""
    start = _in(5)
    appointment = AppointmentService.create(
        business=business, data={**setup, "start_datetime": start}
    )
    assert appointment.end_datetime == start + timedelta(minutes=45)


def test_overlap_same_employee_rejected(business, setup):
    """Two active appointments for one employee cannot overlap."""
    start = _in(5)
    AppointmentService.create(business=business, data={**setup, "start_datetime": start})
    with pytest.raises(ValidationError) as exc:
        AppointmentService.create(
            business=business,
            data={**setup, "start_datetime": start + timedelta(minutes=20)},
        )
    assert "start_datetime" in exc.value.message_dict


def test_adjacent_appointments_allowed(business, setup):
    """Back-to-back appointments (end == next start) are fine."""
    start = _in(5)
    first = AppointmentService.create(business=business, data={**setup, "start_datetime": start})
    second = AppointmentService.create(
        business=business, data={**setup, "start_datetime": first.end_datetime}
    )
    assert second.pk is not None


def test_overlap_with_cancelled_appointment_allowed(business, setup):
    """Cancelled appointments do not block the slot."""
    start = _in(5)
    first = AppointmentService.create(business=business, data={**setup, "start_datetime": start})
    AppointmentService.change_status(
        appointment=first, new_status=AppointmentStatus.CANCELLED
    )
    second = AppointmentService.create(business=business, data={**setup, "start_datetime": start})
    assert second.pk is not None


def test_overlap_different_employee_allowed(business, setup):
    """Another employee can take the same slot."""
    start = _in(5)
    AppointmentService.create(business=business, data={**setup, "start_datetime": start})
    other_employee = EmployeeFactory(business=business)
    appointment = AppointmentService.create(
        business=business,
        data={**setup, "employee": other_employee, "start_datetime": start},
    )
    assert appointment.pk is not None


def test_cross_business_relations_rejected(business, other_business, setup):
    """Booking another business's employee is rejected."""
    foreign_employee = EmployeeFactory(business=other_business)
    with pytest.raises(ValidationError) as exc:
        AppointmentService.create(
            business=business,
            data={**setup, "employee": foreign_employee, "start_datetime": _in(5)},
        )
    assert "employee" in exc.value.message_dict


def test_inactive_employee_rejected(business, setup):
    """Inactive employees cannot be booked."""
    inactive = EmployeeFactory(business=business, active=False)
    with pytest.raises(ValidationError):
        AppointmentService.create(
            business=business,
            data={**setup, "employee": inactive, "start_datetime": _in(5)},
        )


def test_status_transition_rules(business, setup):
    """Completed is terminal; scheduled -> confirmed is allowed."""
    appointment = AppointmentFactory(customer=setup["customer"])
    AppointmentService.change_status(
        appointment=appointment, new_status=AppointmentStatus.CONFIRMED
    )
    AppointmentService.change_status(
        appointment=appointment, new_status=AppointmentStatus.COMPLETED
    )
    with pytest.raises(ValidationError):
        AppointmentService.change_status(
            appointment=appointment, new_status=AppointmentStatus.SCHEDULED
        )
