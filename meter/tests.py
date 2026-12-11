import uuid
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase

from .models import Subscriber, MeterReading


class SubscriberModelTest(TestCase):
    """Тесты для модели Subscriber."""

    def setUp(self):
        self.subscriber = Subscriber.objects.create(
            name="Иванов Иван Иванович",
            address="ул. Ленина, д. 1, кв. 10",
            meter_number="MTR-001",
        )

    def test_create_subscriber(self):
        """Создание абонента с валидными данными."""
        self.assertEqual(self.subscriber.name, "Иванов Иван Иванович")
        self.assertEqual(self.subscriber.address, "ул. Ленина, д. 1, кв. 10")
        self.assertEqual(self.subscriber.meter_number, "MTR-001")
        self.assertIsNotNone(self.subscriber.id)
        self.assertIsInstance(self.subscriber.id, uuid.UUID)
        self.assertIsNotNone(self.subscriber.created_at)
        self.assertIsNotNone(self.subscriber.updated_at)

    def test_subscriber_string_representation(self):
        """Проверка __str__."""
        self.assertEqual(str(self.subscriber), "Иванов Иван Иванович (MTR-001)")

    def test_unique_meter_number(self):
        """Уникальность meter_number — ошибка при дубликате."""
        with self.assertRaises(IntegrityError):
            Subscriber.objects.create(
                name="Петров Пётр Петрович",
                address="ул. Мира, д. 5, кв. 20",
                meter_number="MTR-001",  # дубликат
            )

    def test_subscriber_created_updated_timestamps(self):
        """Проверка auto_now_add/auto_now."""
        initial_created_at = self.subscriber.created_at
        initial_updated_at = self.subscriber.updated_at

        # Обновляем абонента
        self.subscriber.name = "Иванов Иван Петрович"
        self.subscriber.save()

        self.subscriber.refresh_from_db()

        # created_at не изменился
        self.assertEqual(self.subscriber.created_at, initial_created_at)
        # updated_at изменился
        self.assertGreater(self.subscriber.updated_at, initial_updated_at)


class MeterReadingModelTest(TestCase):
    """Тесты для модели MeterReading."""

    def setUp(self):
        self.subscriber = Subscriber.objects.create(
            name="Иванов Иван Иванович",
            address="ул. Ленина, д. 1, кв. 10",
            meter_number="MTR-001",
        )
        self.reading = MeterReading.objects.create(
            subscriber=self.subscriber,
            reading_date="2026-01-01",
            value=Decimal("100.500"),
        )

    def test_create_meter_reading(self):
        """Создание показания с валидными данными."""
        self.assertEqual(self.reading.subscriber, self.subscriber)
        self.assertEqual(self.reading.reading_date, "2026-01-01")
        self.assertEqual(self.reading.value, Decimal("100.500"))
        self.assertIsNotNone(self.reading.id)
        self.assertIsInstance(self.reading.id, uuid.UUID)
        self.assertIsNotNone(self.reading.created_at)

    def test_reading_string_representation(self):
        """Проверка __str__."""
        self.assertEqual(
            str(self.reading),
            "Иванов Иван Иванович - 2026-01-01 (100.500)",
        )

    def test_unique_constraint_subscriber_date(self):
        """UniqueConstraint на (subscriber, reading_date)."""
        with self.assertRaises(IntegrityError):
            MeterReading.objects.create(
                subscriber=self.subscriber,
                reading_date="2026-01-01",  # дубликат даты для того же абонента
                value=Decimal("200.000"),
            )

    def test_reading_cascade_delete(self):
        """При удалении абонента удаляются все показания."""
        # Создаём ещё одно показание
        MeterReading.objects.create(
            subscriber=self.subscriber,
            reading_date="2026-02-01",
            value=Decimal("115.750"),
        )

        self.assertEqual(MeterReading.objects.count(), 2)

        # Удаляем абонента
        self.subscriber.delete()

        # Все показания удалены
        self.assertEqual(MeterReading.objects.count(), 0)
