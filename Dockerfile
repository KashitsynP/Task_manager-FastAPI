# Используем официальный Python образ
FROM python:3.12-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY . .

# Делаем скрипт исполняемым
RUN chmod +x scripts/run_migrations.py

# Открываем порт
EXPOSE 8000

# Скрипт запуска с миграциями
COPY scripts/start.sh /start.sh
RUN chmod +x /start.sh

# Команда для запуска приложения
CMD ["/start.sh"] 