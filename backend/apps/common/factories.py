"""Model factories shared across test suites."""

from datetime import timedelta

import factory
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.businesses.models import Business, Employee, Service
from apps.customers.models import Customer


class UserFactory(factory.django.DjangoModelFactory):
    """Business owner accounts."""

    class Meta:
        model = get_user_model()

    username = factory.Sequence(lambda n: f"owner{n}")
    email = factory.Sequence(lambda n: f"owner{n}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "pass12345")


class BusinessFactory(factory.django.DjangoModelFactory):
    """Businesses with sane defaults."""

    class Meta:
        model = Business

    owner = factory.SubFactory(UserFactory)
    business_name = factory.Sequence(lambda n: f"Sharp Cuts {n}")
    phone = "+14155552671"
    address = "1 Main St"
    timezone = "Europe/Sofia"
    reminder_default_minutes = 60


class CustomerFactory(factory.django.DjangoModelFactory):
    """Customers with unique, valid E.164 phones."""

    class Meta:
        model = Customer

    business = factory.SubFactory(BusinessFactory)
    first_name = factory.Sequence(lambda n: f"Client{n}")
    last_name = "Smith"
    phone = factory.Sequence(lambda n: f"+1415555{n:04d}")
    email = factory.Sequence(lambda n: f"client{n}@example.com")


class ServiceFactory(factory.django.DjangoModelFactory):
    """Services with 30-minute default duration."""

    class Meta:
        model = Service

    business = factory.SubFactory(BusinessFactory)
    name = factory.Sequence(lambda n: f"Haircut {n}")
    duration_minutes = 30
    price = "25.00"
    active = True


class EmployeeFactory(factory.django.DjangoModelFactory):
    """Active employees."""

    class Meta:
        model = Employee

    business = factory.SubFactory(BusinessFactory)
    name = factory.Sequence(lambda n: f"Barber {n}")
    phone = "+14155552671"
    email = factory.Sequence(lambda n: f"barber{n}@example.com")
    active = True


class AppointmentFactory(factory.django.DjangoModelFactory):
    """Appointments whose relations all share one business."""

    class Meta:
        model = Appointment

    customer = factory.SubFactory(CustomerFactory)
    employee = factory.SubFactory(
        EmployeeFactory, business=factory.SelfAttribute("..customer.business")
    )
    service = factory.SubFactory(
        ServiceFactory, business=factory.SelfAttribute("..customer.business")
    )
    start_datetime = factory.LazyFunction(lambda: timezone.now() + timedelta(days=1))
    end_datetime = factory.LazyAttribute(lambda o: o.start_datetime + timedelta(minutes=30))
