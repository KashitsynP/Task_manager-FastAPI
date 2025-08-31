#!/usr/bin/env python3
"""
Скрипт для тестирования подключения к базе данных
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

def test_db_connection():
    """Тестирует подключение к базе данных"""
    
    # Получаем URL из переменных окружения
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        print("❌ DATABASE_URL не найден в переменных окружения")
        return False
    
    print(f"🔗 Тестируем подключение к: {database_url}")
    
    try:
        # Создаем engine
        engine = create_engine(database_url)
        
        # Тестируем подключение
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ Подключение успешно!")
            print(f"📊 Версия PostgreSQL: {version}")
            
            # Тестируем создание таблицы
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS test_connection (
                    id SERIAL PRIMARY KEY,
                    message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            print("✅ Тестовая таблица создана успешно")
            
            # Тестируем вставку данных
            connection.execute(text("""
                INSERT INTO test_connection (message) VALUES ('Тест подключения')
            """))
            print("✅ Тестовая запись добавлена успешно")
            
            # Тестируем чтение данных
            result = connection.execute(text("SELECT * FROM test_connection"))
            rows = result.fetchall()
            print(f"✅ Прочитано записей: {len(rows)}")
            
            # Очищаем тестовую таблицу
            connection.execute(text("DROP TABLE test_connection"))
            print("✅ Тестовая таблица удалена")
            
            connection.commit()
            
        return True
        
    except OperationalError as e:
        print(f"❌ Ошибка подключения: {e}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Тестирование подключения к базе данных...")
    print("=" * 50)
    
    success = test_db_connection()
    
    print("=" * 50)
    if success:
        print("🎉 Все тесты прошли успешно!")
        sys.exit(0)
    else:
        print("💥 Тесты не прошли!")
        sys.exit(1) 