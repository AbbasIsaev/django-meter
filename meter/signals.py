from celery.signals import task_success
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MeterReading
from .tasks import recalculate_consumption, send_sse_notification


@receiver(post_save, sender=MeterReading)
def meter_reading_saved(sender, instance, created, **kwargs):
    """При создании показания запускает Celery-задачу."""
    if created:
        recalculate_consumption.delay(instance.id)


@task_success.connect
def on_consumption_calculated(sender=None, result=None, task_id=None, **kwargs):
    """
    При успешном завершении задачи recalculate_consumption
    запускает задачу отправки SSE-уведомления.
    """
    if sender.name != "meter.tasks.recalculate_consumption":
        return

    if not result or "reading_id" not in result:
        return

    send_sse_notification.delay(result["reading_id"])
