from datetime import timedelta
from decimal import Decimal

from celery import shared_task
from django.db import transaction, connections

from .models import MeterReading
from .serializers import MeterReadingSerializer
from .sse import publish_reading


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def send_sse_notification(self, reading_id):
    """
    Отправить SSE-уведомление о новом показании.
    Retry при ошибке (3 попытки, задержка 5 сек).
    """
    try:
        reading = MeterReading.objects.select_related("subscriber").get(id=reading_id)
    except MeterReading.DoesNotExist:
        return None

    reading_data = MeterReadingSerializer(reading).data
    publish_reading(reading.subscriber_id, reading_data)

    return {
        "reading_id": str(reading_id),
        "subscriber_id": str(reading.subscriber_id),
    }


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def recalculate_consumption(self, reading_id):
    """
    Рассчитать потребление для показания счётчика,
    сравнив его с предыдущим показанием того же абонента.
    Возвращает reading_id для отправки SSE-уведомления.
    """
    try:
        with transaction.atomic():
            reading = MeterReading.objects.select_for_update().get(id=reading_id)

            # Первое число месяца показания, например для reading.reading_date = '12.01.2027' будет 01.01.2027
            first_month_date = reading.reading_date.replace(day=1)
            # Первое число предыдущего месяца, например будет 01.12.2026
            first_prev_month_date = (
                    first_month_date - timedelta(days=1)
            ).replace(day=1)

            # Ищем показание строго в пределах предыдущего календарного месяца
            previous = (
                MeterReading.objects.filter(
                    subscriber=reading.subscriber,
                    reading_date__gte=first_prev_month_date,
                    reading_date__lt=first_month_date,
                )
                .order_by("-reading_date")
                .first()
            )

            # Смотрим последний выполненный запросы
            print(connections['default'].queries[-1]['sql'])

            if previous is None:
                reading.consumption = None
            else:
                consumption = reading.value - previous.value
                consumption = consumption.quantize(Decimal("0.001"))
                reading.consumption = consumption

            reading.save(update_fields=["consumption"])
            reading.refresh_from_db()
    except MeterReading.DoesNotExist:
        return None

    return {
        "reading_id": str(reading_id),
        "consumption": str(reading.consumption),
    }
