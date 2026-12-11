from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import Subscriber, MeterReading


class MeterReadingSerializer(serializers.ModelSerializer):
    """Сериализатор для одного показания счетчика с вычисленным потреблением."""

    class Meta:
        model = MeterReading
        fields = [
            "id",
            "subscriber",
            "reading_date",
            "value",
            "consumption",
            "created_at",
        ]
        read_only_fields = ["id", "consumption", "created_at"]

    def validate(self, data):
        """Проверить, что дата считывания уникальна для каждого абонента."""
        subscriber = data.get("subscriber") or (
            self.instance.subscriber if self.instance else None
        )
        reading_date = data.get("reading_date") or (
            self.instance.reading_date if self.instance else None
        )
        if subscriber and reading_date:
            exists = (
                MeterReading.objects.filter(
                    subscriber=subscriber,
                    reading_date=reading_date,
                )
                .exclude(pk=self.instance.pk if self.instance else None)
                .exists()
            )
            if exists:
                raise serializers.ValidationError(
                    {"reading_date": _("A reading for this subscriber on this date already exists.")}
                )
        return data


class SubscriberDetailSerializer(serializers.ModelSerializer):
    """Сериализатор абонента со вложенным списком показаний."""

    readings = MeterReadingSerializer(many=True, read_only=True)

    class Meta:
        model = Subscriber
        fields = [
            "id",
            "name",
            "address",
            "meter_number",
            "readings",
            "created_at",
            "updated_at",
        ]


class SubscriberListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscriber
        fields = [
            "id",
            "name",
            "address",
            "meter_number",
            "created_at",
            "updated_at",
        ]
