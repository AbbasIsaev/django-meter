import random
from datetime import date

import requests

BASE_URL = "http://localhost:8000/api/meter"


def create_subscriber(name, address, meter_number):
    """Создать нового абонента."""
    response = requests.post(
        f"{BASE_URL}/subscribers/",
        json={
            "name": name,
            "address": address,
            "meter_number": meter_number,
        },
    )

    if response.status_code == 201:
        subscriber = response.json()
        print(f"✓ Абонент создан {subscriber['name']}: {subscriber['id']}")
        return subscriber
    else:
        print(f"✗ Ошибка создания абонента: {response.status_code}")
        print(response.text)
        return None


def create_reading(subscriber_id, reading_date, value):
    """Создать показание счётчика."""
    response = requests.post(
        f"{BASE_URL}/readings/",
        json={
            "subscriber": subscriber_id,
            "reading_date": reading_date,
            "value": value,
        },
    )

    if response.status_code == 201:
        reading = response.json()

        print(
            f"✓ Показание добавлено {reading_date}: value={value}"
        )
        return reading
    else:
        print(f"✗ Ошибка создания показания: {response.status_code}")
        print(response.text)
        return None


def get_last_value(subscriber_id):
    """Получаем последнее показание."""
    response = requests.get(
        f"{BASE_URL}/readings/",
        params={
            "subscriber": subscriber_id,
            "ordering": "-reading_date",
            "page": 1,
            "page_size": 1,
        },
    )

    if response.status_code == 200:
        reading = response.json()
        results = reading["results"]
        if results:
            return float(results[0]['value'])
        return None
    else:
        print(f"✗ Ошибка получения показания: {response.status_code}")
        print(response.text)
        return None


def main():
    # Создаём абонента
    subscriber = create_subscriber(
        name="Попов Сергей Васильевич",
        address="ул. Кирова, д. 1, кв. 1",
        meter_number="MTR-014"
    )

    subscriber_id = subscriber["id"]
    # subscriber_id = 'cb7853ef-2d1b-480d-bad0-419fd4b8724d'

    last_value = get_last_value(subscriber_id)

    base_value = 100
    if last_value:
        base_value = last_value

    # Создаем 12 показаний
    for month in range(1, 13):
        reading_date = date(2026, month, 1)
        # Случайное число от 10 до 100, прибавляемое к base_value
        value = base_value + random.randint(10, 100)
        base_value = value

        create_reading(subscriber_id, reading_date.strftime("%Y-%m-%d"), value)


if __name__ == "__main__":
    main()
