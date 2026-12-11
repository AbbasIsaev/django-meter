import time

import redis
from django.http import StreamingHttpResponse, HttpResponseBadRequest
from django.views.generic import View
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Subscriber, MeterReading
from .serializers import (
    SubscriberDetailSerializer,
    SubscriberListSerializer,
    MeterReadingSerializer,
)
from .sse import get_redis_client, get_redis_channel_subscriber


class SubscriberViewSet(viewsets.ModelViewSet):
    """
    Абоненты
    """

    queryset = Subscriber.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["name", "meter_number"]
    search_fields = ["name", "address", "meter_number"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return SubscriberDetailSerializer
        return SubscriberListSerializer


class MeterReadingViewSet(viewsets.ModelViewSet):
    """
    Показания счетчиков
    """

    queryset = MeterReading.objects.select_related("subscriber").all()
    serializer_class = MeterReadingSerializer
    filterset_fields = {
        'subscriber': ['exact'],
        'reading_date': ['gte', 'lte'],
    }


class SSEView(View):
    """
    SSE endpoint для получения уведомлений о новых показаниях.
    GET /api/meter/sse/?subscriber_id={uuid}
    """

    def get(self, request):
        subscriber_id = request.GET.get("subscriber_id")
        if not subscriber_id:
            return HttpResponseBadRequest({"error": "subscriber_id parameter is required"})

        channel = get_redis_channel_subscriber(subscriber_id)

        def event_stream():
            while True:
                pubsub = None
                try:
                    pubsub = get_redis_client().pubsub()
                    pubsub.subscribe(channel)

                    # Heartbeat для поддержания соединения
                    yield ": heartbeat\n\n"

                    for message in pubsub.listen():
                        if message["type"] == "message":
                            yield f"event: reading_created\ndata: {message['data']}\n\n"

                except redis.exceptions.ConnectionError:
                    # Соединение с Redis потеряно, повторное подключение после задержки
                    if pubsub:
                        try:
                            pubsub.unsubscribe(channel)
                            pubsub.close()
                        except Exception:
                            pass
                    time.sleep(2)
                    continue
                except GeneratorExit:
                    # Клиент отключился
                    if pubsub:
                        try:
                            pubsub.unsubscribe(channel)
                            pubsub.close()
                        except Exception:
                            pass
                    break

        response = StreamingHttpResponse(
            event_stream(),
            content_type="text/event-stream",
        )
        response["Cache-Control"] = "no-cache"
        return response
