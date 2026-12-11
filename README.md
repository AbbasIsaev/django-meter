# Система учёта показаний счётчиков

Сервис для управления абонентами и мониторинга потребления ресурсов с отображением графиков в реальном времени.

Задача из собеседования. Данный проект работает в связке с [react-meter](https://github.com/AbbasIsaev/react-meter).

## Возможности

- Список абонентов с поиском и пагинацией
- Детальная информация по абоненту — показания счётчиков
- Столбчатая диаграмма потребления по месяцам
- Автоматическое обновление графика при появлении новых показаний (SSE)

## Стек

- **Python 3.14**
- **Django 6.1** + **Django REST Framework**
- **PostgreSQL** — основная база данных
- **Redis** — брокер Celery + Pub/Sub для SSE
- **Celery** — асинхронные задачи
- **Flower** — мониторинг Celery

## Запуск

### Django (REST API)

```bash
python manage.py runserver
```

### Celery Worker

```bash
celery -A server worker --pool=threads --concurrency=4 --loglevel=info -n worker1@%h
celery -A server worker --pool=threads --concurrency=4 --loglevel=info -n worker2@%h
```

Или для отладки — в однопоточном режиме:

```bash
celery -A server worker --pool=solo --loglevel=info
```

### Flower (мониторинг Celery)

```bash
celery -A server flower --port=5555
```

### Тесты

```bash
# Все тесты
python manage.py test

# Тесты конкретного приложения
python manage.py test meter -v 2
```