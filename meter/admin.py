from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Subscriber, MeterReading


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["name", "meter_number", "address", "created_at", "updated_at"]
    search_fields = ["name", "address", "meter_number"]
    list_filter = ["created_at", "updated_at"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    fieldsets = (
        (None, {"fields": ("name", "meter_number", 'address')}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(MeterReading)
class MeterReadingAdmin(admin.ModelAdmin):
    list_display = ["subscriber", "reading_date", "value", 'consumption', "created_at"]
    list_filter = ["reading_date", "subscriber"]
    search_fields = ["subscriber__name", "subscriber__meter_number"]
    raw_id_fields = ["subscriber"]
    readonly_fields = ["created_at", 'consumption']
    ordering = ["-reading_date"]

    fieldsets = (
        (None, {"fields": ("subscriber", "reading_date", "value", 'consumption')}),
        (_("Timestamps"), {"fields": ("created_at",), "classes": ("collapse",)}),
    )
