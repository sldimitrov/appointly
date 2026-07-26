"""Admin registrations for customers."""

from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "business", "phone", "email")
    search_fields = ("first_name", "last_name", "phone")
