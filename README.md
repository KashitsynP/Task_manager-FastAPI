# Менеджер задач

Веб-сервис на FastAPI для управления задачами с полным набором CRUD операций.

## Функциональность

- **CRUD операции для задач:**
  - Создание задач (Create)
  - Получение списка всех задач (Read - List)
  - Получение задачи по ID (Read - Single)
  - Обновление задач (Update)
  - Удаление задач (Delete)

- **Модель задачи включает:**
  - Уникальный UUID идентификатор
  - Название задачи
  - Описание задачи (опционально)
  - Статус: создано, в работе, завершено
  - Временные метки создания и обновления

- **Дополнительные возможности:**
  - Фильтрация задач по статусу
  - Автоматическая Swagger документация
  - Проверка состояния сервиса

## Технологии

- **Backend:** FastAPI
- **База данных:** PostgreSQL, SQLite для тестов
- **ORM:** SQLAlchemy 2.0
- **Миграции:** Alembic
- **Тестирование:** pytest
- **Валидация данных:** Pydantic
- **Контейнеризация:** Docker
- **Документация:** Swagger/OpenAPI

## Требования

- Python 3.8+
- PostgreSQL 12+ (для локальной разработки)
- Docker (опционально)

## Быстрый старт

### Вариант 1: Локальная установка

1. **Клонируйте репозиторий:**
```bash
git clone https://github.com/KashitsynP/Task_manager-FastAPI.git
cd task-manager
```

2. **Создайте виртуальное окружение:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

4. **Настройте переменные окружения:**
```bash
# Скопируйте пример файла
cp env.example .env

# Отредактируйте .env файл
```

5. **Настройте базу данных PostgreSQL:**
```bash
# Создайте базу данных
createdb task_manager

# Или используйте переменные окружения
export DATABASE_URL="postgresql://postgres:password@localhost:5432/task_manager"
```

6. **Примените миграции:**
```bash
alembic upgrade head
```

7. **Запустите приложение:**
```bash
uvicorn app.main:app --reload
```

8. **Откройте в браузере:**
   - API: http://localhost:8000
   - Swagger документация: http://localhost:8000/docs
   - ReDoc документация: http://localhost:8000/redoc

### Вариант 2: Docker

1. **Подготовка окружения:**
```bash
# Скопируйте пример файла окружения
cp env.example .env

# Отредактируйте .env файл
```

2. **Запуск с помощью скрипта (рекомендуется):**
```bash
# Запуск с автоматической настройкой
./scripts/docker-start.sh
```

3. **Или запуск вручную:**
```bash
# Сборка и запуск с Docker Compose
docker compose up --build

# Запуск в фоновом режиме
docker compose up --build -d

# Просмотр логов
docker compose logs -f

# Остановка
docker compose down
```

4. **Проверка работы:**
   - API: http://localhost:8000
   - Swagger документация: http://localhost:8000/docs
   - ReDoc документация: http://localhost:8000/redoc

### Настройка переменных окружения для Docker

**Важно:** В Docker контейнере `DATABASE_URL` должен указывать на `postgres` (имя сервиса), а не на `localhost`.

**Пример .env для Docker:**
```bash
# База данных
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=task_manager
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# URL для Docker (используйте postgres как хост)
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/task_manager
```

**Пример .env для локальной разработки:**
```bash
# База данных
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=task_manager
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# URL для локальной разработки
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/task_manager
```

## Запуск тестов

```bash
# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -vv

# Запуск с покрытием кода
pytest --cov=app

# Запуск конкретного теста
pytest tests/test_api.py::TestCreateTask::test_create_task_success

# Запуск конкретной группы тестов
pytest tests/test_api.py      # API тесты
pytest tests/test_database.py # Тесты базы данных
pytest tests/test_models.py   # Тесты моделей
```

## API Endpoints

### Основные эндпоинты

| Метод  | Endpoint                 | Описание          |
|--------|--------------------------|-------------------|
| `GET`  | `/`                      | Корневой эндпоинт |
| `GET`  | `/health`                | Проверка состояния сервиса |
| `POST` | `/tasks/`                | Создание новой задачи  |
| `GET`  | `/tasks/`                | Получение всех задач   |
| `GET`  | `/tasks/{task_id}`       | Получение задачи по ID |
| `PUT`  | `/tasks/{task_id}`       | Обновление задачи          |
|`DELETE`| `/tasks/{task_id}`       | Удаление задачи            | 
| `GET`  | `/tasks/status/{status}` | Получение задач по статусу |

### Примеры использования

#### Создание задачи
```bash
curl -X POST "http://localhost:8000/tasks/" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Новая задача",
       "description": "Описание задачи",
       "status": "created"
     }'
```

#### Получение всех задач
```bash
curl -X GET "http://localhost:8000/tasks/"
```

#### Обновление задачи
```bash
curl -X PUT "http://localhost:8000/tasks/{task_id}" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Обновленное название",
       "status": "in_progress"
     }'
```

#### Удаление задачи
```bash
curl -X DELETE "http://localhost:8000/tasks/{task_id}"
```

## Статусы задач

- `created` - Создано
- `in_progress` - В работе
- `completed` - Завершено

## Структура проекта

```
task-manager/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Основное FastAPI приложение
│   ├── db/                     # Модули базы данных
│   │   ├── __init__.py         # Экспорты для удобного импорта
│   │   ├── connection.py       # SQLAlchemy engine, Base, get_db
│   │   ├── models.py           # SQLAlchemy ORM модели
│   │   └── repository.py       # Синхронный TaskDatabase
│   ├── core/                   # Основные настройки
│   │   ├── __init__.py
│   │   └── config.py           # Конфигурация приложения
│   └── models/                 # Pydantic модели
│       ├── __init__.py         # Экспорт схем
│       └── schemas.py          # Pydantic схемы
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Конфигурация pytest
│   ├── test_models.py          # Тесты моделей
│   ├── test_database.py        # Тесты базы данных
│   ├── test_database_postgres.py # Тесты PostgreSQL
│   └── test_api.py             # Тесты API
├── alembic/                    # Миграции базы данных
│   ├── versions/               # Файлы миграций
│   ├── env.py                  # Конфигурация Alembic
│   └── script.py.mako          # Шаблон миграций
├── scripts/                    # Скрипты
│   ├── run_migrations.py       # Скрипт миграций
│   └── start.sh                # Скрипт запуска
├── requirements.txt            # Зависимости Python
├── alembic.ini                 # Конфигурация Alembic
├── Dockerfile                  # Docker конфигурация
├── docker-compose.yml          # Docker Compose конфигурация
└── README.md                   # Документация
```

## Покрытие тестами

Проект включает комплексные тесты для всех компонентов:

- ✅ **Модели данных** - валидация, создание, обновление
- ✅ **База данных** - CRUD операции, обработка ошибок
- ✅ **API эндпоинты** - все HTTP методы, валидация, ошибки
- ✅ **Интеграционные тесты** - полный цикл работы с задачами

## Конфигурация

Приложение использует PostgreSQL в качестве основной базы данных. Для разработки и тестирования используется SQLite in-memory.

### Переменные окружения:

**Основные настройки:**
- `APP_NAME` - Название приложения
- `APP_VERSION` - Версия приложения
- `DEBUG` - Режим отладки (true/false)
- `HOST` - Хост для запуска сервера
- `PORT` - Порт для запуска сервера

**Безопасность:**
- `SECRET_KEY` - Секретный ключ для приложения

**База данных:**
- `POSTGRES_HOST` - Хост PostgreSQL
- `POSTGRES_PORT` - Порт PostgreSQL
- `POSTGRES_DB` - Имя базы данных
- `POSTGRES_USER` - Пользователь базы данных
- `POSTGRES_PASSWORD` - Пароль базы данных

### Миграции:

```bash
# Создание новой миграции
alembic revision --autogenerate -m "Описание изменений"

# Применение миграций
alembic upgrade head

# Откат миграции
alembic downgrade -1

# Просмотр истории миграций
alembic history
```
