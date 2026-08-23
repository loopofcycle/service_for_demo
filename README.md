# Сервис управления тендерами

Backend-приложение на Python (FastAPI) для создания тендеров, изменения их статусов и ведения истории изменений. Проект упакован в Docker и снабжён CI-проверкой линтерами.

## Быстрый старт

```bash
docker compose up --build
```

API будет доступно по адресу: http://localhost:8000  
Документация Swagger: http://localhost:8000/docs

---

## Задание 1. Backend на FastAPI

### Цель

Написать сервис с эндпоинтами для:
- создания тендера;
- обновления статуса (Черновик, Активен, Выигран, Проигран);
- логирования каждого изменения статуса в отдельную таблицу истории (кто, когда, почему).

### Как выполнено

**Стек:** FastAPI, SQLAlchemy, PostgreSQL, Pydantic.

**Модели данных:**

| Таблица | Назначение |
|---------|------------|
| `tenders` | Основная информация о тендере (название, описание, текущий статус) |
| `status_history` | История всех изменений статуса |

**Статусы тендера** (enum `TenderStatus`):

| Значение в API | Отображение |
|----------------|-------------|
| `draft` | Черновик |
| `active` | Активен |
| `won` | Выигран |
| `lost` | Проигран |

**Эндпоинты:**

| Метод | Путь | Описание |
|-------|------|----------|
| `POST` | `/tenders` | Создание тендера (статус по умолчанию — «Черновик») |
| `GET` | `/tenders/{id}` | Получение тендера по ID |
| `PATCH` | `/tenders/{id}/status` | Изменение статуса с указанием автора и причины |
| `GET` | `/tenders/{id}/history` | История всех изменений статуса |
| `GET` | `/health` | Проверка работоспособности сервиса |

**Логика истории статусов:**

При создании тендера в таблицу `status_history` автоматически добавляется первая запись с `changed_by = "system"` и причиной «Тендер создан».

При каждом изменении статуса через `PATCH /tenders/{id}/status` в историю записываются:
- предыдущий статус (`old_status`);
- новый статус (`new_status`);
- автор изменения (`changed_by`);
- причина (`reason`);
- время изменения (`changed_at`).

**Структура проекта:**

```
app/
├── main.py              # Точка входа FastAPI
├── config.py            # Настройки (DATABASE_URL, REDIS_URL)
├── database.py          # Подключение к PostgreSQL
├── models.py            # ORM-модели Tender и StatusHistory
├── schemas.py           # Pydantic-схемы запросов/ответов
├── routers/
│   └── tenders.py       # Эндпоинты тендеров
└── services/
    └── redis_client.py  # Публикация событий в Redis-очередь
```

### Примеры запросов

**Создать тендер:**
```bash
curl -X POST http://localhost:8000/tenders \
  -H "Content-Type: application/json" \
  -d '{"title": "Поставка оборудования", "description": "Закупка серверов"}'
```

**Изменить статус:**
```bash
curl -X PATCH http://localhost:8000/tenders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "active", "changed_by": "ivanov", "reason": "Документы проверены, тендер опубликован"}'
```

**Получить историю:**
```bash
curl http://localhost:8000/tenders/1/history
```

---

## Задание 2. Docker, docker-compose и GitHub Actions

### Цель

- Упаковать приложение в Docker-контейнер;
- Настроить `docker-compose.yml` с тремя сервисами: приложение, PostgreSQL, Redis;
- Написать GitHub Actions workflow для проверки кода линтерами flake8 и black.

### Как выполнено

**Docker (`Dockerfile`):**

- Базовый образ: `python:3.11-slim`
- Устанавливаются зависимости из `requirements.txt`
- Приложение запускается через `uvicorn app.main:app --host 0.0.0.0 --port 8000`

**docker-compose.yml — три контейнера:**

| Сервис | Образ | Назначение |
|--------|-------|------------|
| `app` | Сборка из `Dockerfile` | FastAPI-приложение (порт 8000) |
| `db` | `postgres:16-alpine` | База данных PostgreSQL (внутренняя сеть Docker) |
| `redis` | `redis:7-alpine` | Брокер очередей (внутренняя сеть Docker) |

Контейнер `app` ожидает готовности PostgreSQL (healthcheck через `pg_isready`) перед стартом. Переменные окружения `DATABASE_URL` и `REDIS_URL` передаются в приложение автоматически.

**Redis как брокер очередей:**

При каждом изменении статуса тендера событие публикуется в Redis-список `tender:status_changes` (LPUSH). Это позволяет в дальнейшем подключить фоновый worker для обработки уведомлений или аналитики.

**GitHub Actions (`.github/workflows/lint.yml`):**

Workflow запускается при каждом push и pull request:
1. Устанавливается Python 3.11
2. Устанавливаются `black` и `flake8`
3. `black --check app` — проверка форматирования
4. `flake8 app` — проверка стиля и ошибок

Конфигурация линтеров:
- `.flake8` — max line length 88, игнор E203/W503
- `pyproject.toml` — настройки black (line-length 88)

### Локальная проверка линтерами

```bash
pip install black flake8
black --check app
flake8 app
```

---

## Переменные окружения

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `DATABASE_URL` | `postgresql://tender:tender@localhost:5432/tender_db` | Строка подключения к PostgreSQL |
| `REDIS_URL` | `redis://localhost:6379/0` | Адрес Redis |

Пример файла: `.env.example`
