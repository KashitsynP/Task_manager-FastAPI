#!/bin/bash

# Ждем готовности PostgreSQL
echo "Ожидание готовности PostgreSQL..."
until pg_isready -h postgres -p 5432 -U postgres; do
    echo "PostgreSQL не готов, ждем..."
    sleep 2
done

echo "PostgreSQL готов!"

# Запускаем миграции
echo "Применение миграций..."
python scripts/run_migrations.py

# Запускаем приложение
echo "Запуск приложения..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 