import pytest
import os
import tempfile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.main import app
from app.db.models import Base
from app.models import Task, TaskCreate, TaskStatus
from app.db.connection import get_db
from uuid import uuid4


@pytest.fixture
def client():
    """Фикстура для тестового клиента FastAPI"""
    return TestClient(app)


@pytest.fixture
def sample_task_data():
    """Фикстура с тестовыми данными задачи"""
    return {
        "title": "Тестовая задача",
        "description": "Описание тестовой задачи",
        "status": TaskStatus.CREATED
    }


@pytest.fixture
def sample_task():
    """Фикстура с созданной задачей"""
    task_data = TaskCreate(
        title="Тестовая задача",
        description="Описание тестовой задачи",
        status=TaskStatus.CREATED
    )
    task = Task(**task_data.model_dump())
    return task


@pytest.fixture
def db_session():
    """Синхронная сессия базы данных для тестов (SQLite in-memory)."""
    test_engine = create_engine("sqlite:///:memory:", echo=False)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    # Создаем таблицы
    Base.metadata.create_all(bind=test_engine)

    # Сессия
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(autouse=True)
def clean_database():
    """Автоматическая очистка базы данных перед каждым тестом"""
    # Для in-memory тестов очистка происходит автоматически
    yield


@pytest.fixture(autouse=True)
def override_dependency():
    """Переопределяем зависимость get_db для использования тестовой БД."""
    # Создаем временный файл для SQLite
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()
    
    try:
        # Создаем engine для временного файла
        test_engine = create_engine(f"sqlite:///{temp_db.name}", echo=False)
        
        # Создаем все таблицы
        Base.metadata.create_all(bind=test_engine)
        
        # Создаем сессию
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        db = TestingSessionLocal()
        
        def _get_db_override():
            try:
                yield db
            finally:
                pass

        app.dependency_overrides[get_db] = _get_db_override
        yield
        
        # Очищаем
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        
    finally:
        # Удаляем временный файл
        if os.path.exists(temp_db.name):
            os.unlink(temp_db.name)


@pytest.fixture
def test_db():
    """Создает тестовую БД для API тестов."""
    # Создаем in-memory SQLite для тестов
    test_engine = create_engine("sqlite:///:memory:", echo=False)
    
    # Создаем все таблицы
    Base.metadata.create_all(bind=test_engine)
    
    # Создаем сессию
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()
    
    try:
        yield db
    finally:
        db.close()
        # Очищаем таблицы
        Base.metadata.drop_all(bind=test_engine)
