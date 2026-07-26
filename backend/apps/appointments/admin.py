"""Admin registrations for appointments."""

from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("customer", "employee", "service", "start_datetime", "status")
    list_filter = ("status",)
    date_hierarchy = "start_datetime"
