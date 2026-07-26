"""Admin registrations for notifications."""

from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("appointment", "type", "scheduled_for", "status", "sent_at")
    list_filter = ("type", "status")
