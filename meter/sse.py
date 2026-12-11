import json

import redis

from server.settings import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD

redis_pool = redis.ConnectionPool(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD,
    decode_responses=True,
)


def get_redis_channel_subscriber(subscriber_id):
    return f"sse:subscriber:{subscriber_id}"


def get_redis_client():
    """Получить Redis-клиент с пулом соединений."""
    return redis.Redis(connection_pool=redis_pool)


# Конвертировать UUID в строки для JSON
def convert_uuids(obj):
    if isinstance(obj, dict):
        return {k: convert_uuids(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_uuids(i) for i in obj]
    if hasattr(obj, 'hex'):  # UUID
        return str(obj)
    return obj


def publish_reading(subscriber_id, reading_data):
    """
    Отправить SSE-событие через Redis Pub/Sub.
    reading_data — dict с полями показания.
    """
    reading_data = convert_uuids(reading_data)

    conn = get_redis_client()
    channel = get_redis_channel_subscriber(subscriber_id)
    event_data = json.dumps(reading_data, ensure_ascii=False)
    conn.publish(channel, event_data)
