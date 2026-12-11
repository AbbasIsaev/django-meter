import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class Subscriber(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(_("name"), max_length=200)
    address = models.CharField(_("address"), max_length=500)
    meter_number = models.CharField(_("meter number"), max_length=100, unique=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Subscriber")
        verbose_name_plural = _("Subscribers (Subscriber)")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.meter_number})"


class MeterReading(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subscriber = models.ForeignKey(Subscriber, on_delete=models.CASCADE,
                                   related_name="readings", verbose_name=_("subscriber"))
    reading_date = models.DateField(_("reading date"))
    value = models.DecimalField(_("value"), max_digits=12, decimal_places=3)
    consumption = models.DecimalField(
        _("consumption"),
        max_digits=12, decimal_places=3,
        null=True, blank=True,
        help_text=_("Consumption calculated based on the previous reading."),
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("Meter reading")
        verbose_name_plural = _("Meter readings (MeterReading)")
        ordering = ["reading_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["subscriber", "reading_date"],
                name="unique_subscriber_reading_date",
            )
        ]

    def __str__(self):
        return f"{self.subscriber.name} - {self.reading_date} ({self.value})"
