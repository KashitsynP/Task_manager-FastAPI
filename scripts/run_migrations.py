#!/usr/bin/env python3
"""
Скрипт для запуска миграций базы данных
"""
import subprocess
import sys
import time


def wait_for_postgres():
    """Ожидание готовности PostgreSQL"""
    print("Ожидание готовности PostgreSQL...")
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        try:
            result = subprocess.run([
                "pg_isready", "-h", "localhost", "-p", "5432", "-U", "postgres"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("PostgreSQL готов!")
                return True
        except FileNotFoundError:
            print("pg_isready не найден, пропускаем проверку...")
            return True
        
        attempt += 1
        print(f"Попытка {attempt}/{max_attempts}...")
        time.sleep(2)
    
    print("PostgreSQL не готов после максимального количества попыток")
    return False


def run_migrations():
    """Запуск миграций"""
    print("Запуск миграций...")
    
    try:
        # Создаем миграцию
        result = subprocess.run([
            "alembic", "upgrade", "head"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Миграции успешно применены!")
            print(result.stdout)
        else:
            print("Ошибка при применении миграций:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"Ошибка при запуске миграций: {e}")
        return False
    
    return True


def main():
    """Основная функция"""
    print("=== Запуск миграций базы данных ===")
    
    # Проверяем готовность PostgreSQL
    if not wait_for_postgres():
        sys.exit(1)
    
    # Запускаем миграции
    if not run_migrations():
        sys.exit(1)
    
    print("=== Миграции завершены успешно ===")


if __name__ == "__main__":
    main()
