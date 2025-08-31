#!/bin/bash

# Скрипт для запуска Docker с правильными настройками

echo "🚀 Запуск Task Manager в Docker..."

# Проверяем наличие .env файла
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден!"
    echo "📋 Создайте .env файл на основе env.example:"
    echo "   cp env.example .env"
    echo "   # Отредактируйте .env файл под ваши нужды"
    exit 1
fi

# Останавливаем существующие контейнеры
echo "🛑 Останавливаем существующие контейнеры..."
docker-compose down

# Удаляем старые volumes (опционально, раскомментируйте при необходимости)
# echo "🗑️  Удаляем старые volumes..."
# docker-compose down -v

# Собираем и запускаем
echo "🔨 Собираем и запускаем контейнеры..."
docker-compose up --build -d

# Ждем готовности базы данных
echo "⏳ Ждем готовности базы данных..."
sleep 10

# Проверяем статус
echo "📊 Статус сервисов:"
docker-compose ps

echo ""
echo "✅ Task Manager запущен!"
echo "🌐 API: http://localhost:8000"
echo "📚 Swagger: http://localhost:8000/docs"
echo "📖 ReDoc: http://localhost:8000/redoc"
echo ""
echo "📋 Логи: docker-compose logs -f"
echo "🛑 Остановка: docker-compose down" 