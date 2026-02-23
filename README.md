# Petsis Backend

Бэкенд-сервис для системы учёта безнадзорных животных.

**Стек:** Python 3.11, FastAPI, SQLAlchemy 2 (async), Alembic, PostgreSQL + PostGIS.

---

## Dev-окружение (локальная разработка)

### Требования

- Python >= 3.11
- [Poetry](https://python-poetry.org/docs/#installation)
- PostgreSQL 16 (или контейнер — см. раздел «Деплой»)

### Установка

```bash
# Клонировать репозиторий
git clone <repo-url> && cd petsis

# Установить зависимости
poetry install

# Скопировать шаблон переменных окружения и заполнить его
cp .env.example.ini .env
```

Отредактируйте `.env` — укажите данные подключения к вашей локальной БД.
Для локальной разработки замените значение переменной `DB_HOST` с `db` на `localhost`:

| Переменная     | Описание                      | По умолчанию |
|----------------|-------------------------------|--------------|
| `APP_ENV`      | Окружение (dev / prod)        | `dev`        |
| `APP_NAME`     | Название приложения           | `petsis`     |
| `LOG_LEVEL`    | Уровень логирования           | `INFO`       |
| `DB_USER`      | Пользователь PostgreSQL       | `petsis`     |
| `DB_PASSWORD`  | Пароль PostgreSQL             | `petsis`     |
| `DB_NAME`      | Имя базы данных               | `petsis`     |
| `DB_HOST`      | Хост БД                       | `localhost`  |
| `DB_PORT`      | Порт БД                       | `5432`       |

### Миграции

```bash
# Применить все миграции
poetry run alembic upgrade head

# Создать новую миграцию после изменения моделей
poetry run alembic revision --autogenerate -m "описание"
```

### Запуск dev-сервера

```bash
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

После запуска:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health-check: http://localhost:8000/health

---

## Деплой через Docker Compose

### Требования

- Docker >= 24
- Docker Compose v2

### Запуск

```bash
# Скопировать шаблон переменных окружения (если ещё не сделано)
cp .env.example.ini .env

# Собрать и запустить все сервисы
docker compose up --build -d
```

Compose поднимает три сервиса:

| Сервис       | Описание                                       | Порт                             |
|--------------|------------------------------------------------|----------------------------------|
| `db`         | PostgreSQL 16 + PostGIS                        | `${DB_PORT}`                     |
| `migrations` | Одноразовый контейнер — `alembic upgrade head` | —                                |
| `api`        | FastAPI-приложение (uvicorn)                   | `${APP_PORT}`, `${APP_PORT_OUT}` |

Порядок запуска: `db` (healthcheck) → `migrations` → `api`.

### Полезные команды

```bash
# Логи всех сервисов
docker compose logs -f

# Логи конкретного сервиса
docker compose logs -f api

# Остановить всё
docker compose down

# Остановить и удалить данные БД
docker compose down -v

# Пересобрать образ после изменений
docker compose up --build -d
```

### Переменные окружения

См. `.env.example.ini` — полный список переменных:

| Переменная     | Описание                      | По умолчанию |
|----------------|-------------------------------|--------------|
| `APP_ENV`      | Окружение (dev / prod)        | `dev`        |
| `APP_NAME`     | Название приложения           | `petsis`     |
| `LOG_LEVEL`    | Уровень логирования           | `INFO`       |
| `DB_USER`      | Пользователь PostgreSQL       | `petsis`     |
| `DB_PASSWORD`  | Пароль PostgreSQL             | `petsis`     |
| `DB_NAME`      | Имя базы данных               | `petsis`     |
| `DB_HOST`      | Хост БД                       | `db`         |
| `DB_PORT`      | Порт БД                       | `5432`       |
| `APP_PORT`     | Порт API                      | `8000`       |
| `APP_PORT_OUT` | Внешний порт API              | `8000`       |