"""API v1 router."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.accounts.views import MeView, RegisterView
from apps.appointments.views import AppointmentViewSet
from apps.businesses.views import BusinessViewSet, EmployeeViewSet, ServiceViewSet
from apps.customers.views import CustomerViewSet

router = DefaultRouter()
router.register("businesses", BusinessViewSet, basename="business")
router.register("customers", CustomerViewSet, basename="customer")
router.register("employees", EmployeeViewSet, basename="employee")
router.register("services", ServiceViewSet, basename="service")
router.register("appointments", AppointmentViewSet, basename="appointment")

app_name = "api"
urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/me/", MeView.as_view(), name="me"),
    *router.urls,
]
