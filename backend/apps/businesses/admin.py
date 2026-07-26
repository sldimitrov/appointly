"""Admin registrations for businesses."""

from django.contrib import admin

from .models import Business, Employee, Service


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("business_name", "owner", "timezone", "reminder_default_minutes")
    search_fields = ("business_name", "owner__username")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "business", "duration_minutes", "price", "active")
    list_filter = ("active",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("name", "business", "phone", "active")
    list_filter = ("active",)
