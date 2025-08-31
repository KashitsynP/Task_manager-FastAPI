import pytest
from uuid import uuid4
from datetime import datetime
from app.models import Task, TaskCreate, TaskUpdate, TaskStatus


class TestTaskStatus:
    """Тесты для enum TaskStatus"""
    
    def test_task_status_values(self):
        """Проверка значений статусов задач"""
        assert TaskStatus.CREATED == "created"
        assert TaskStatus.IN_PROGRESS == "in_progress"
        assert TaskStatus.COMPLETED == "completed"


class TestTaskCreate:
    """Тесты для модели TaskCreate"""
    
    def test_task_create_valid_data(self):
        """Тест создания задачи с валидными данными"""
        task_data = {
            "title": "Тестовая задача",
            "description": "Описание задачи",
            "status": TaskStatus.CREATED
        }
        task = TaskCreate(**task_data)
        
        assert task.title == "Тестовая задача"
        assert task.description == "Описание задачи"
        assert task.status == TaskStatus.CREATED
    
    def test_task_create_minimal_data(self):
        """Тест создания задачи с минимальными данными"""
        task_data = {"title": "Задача"}
        task = TaskCreate(**task_data)
        
        assert task.title == "Задача"
        assert task.description is None
        assert task.status == TaskStatus.CREATED
    
    def test_task_create_invalid_title_empty(self):
        """Тест валидации пустого названия"""
        with pytest.raises(ValueError):
            TaskCreate(title="")
    
    def test_task_create_invalid_title_too_long(self):
        """Тест валидации слишком длинного названия"""
        with pytest.raises(ValueError):
            TaskCreate(title="a" * 201)
    
    def test_task_create_invalid_description_too_long(self):
        """Тест валидации слишком длинного описания"""
        with pytest.raises(ValueError):
            TaskCreate(
                title="Задача",
                description="a" * 1001
            )


class TestTaskUpdate:
    """Тесты для модели TaskUpdate"""
    
    def test_task_update_all_fields(self):
        """Тест обновления всех полей"""
        update_data = {
            "title": "Обновленное название",
            "description": "Обновленное описание",
            "status": TaskStatus.COMPLETED
        }
        task_update = TaskUpdate(**update_data)
        
        assert task_update.title == "Обновленное название"
        assert task_update.description == "Обновленное описание"
        assert task_update.status == TaskStatus.COMPLETED
    
    def test_task_update_partial_fields(self):
        """Тест частичного обновления полей"""
        update_data = {"title": "Только название"}
        task_update = TaskUpdate(**update_data)
        
        assert task_update.title == "Только название"
        assert task_update.description is None
        assert task_update.status is None
    
    def test_task_update_empty_data(self):
        """Тест обновления с пустыми данными"""
        task_update = TaskUpdate()
        
        assert task_update.title is None
        assert task_update.description is None
        assert task_update.status is None


class TestTask:
    """Тесты для полной модели Task"""
    
    def test_task_creation(self):
        """Тест создания полной задачи"""
        task_data = TaskCreate(
            title="Полная задача",
            description="Описание",
            status=TaskStatus.IN_PROGRESS
        )
        task = Task(**task_data.model_dump())
        
        assert task.title == "Полная задача"
        assert task.description == "Описание"
        assert task.status == TaskStatus.IN_PROGRESS
        assert isinstance(task.id, uuid4().__class__)
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)
    
    def test_task_id_uniqueness(self):
        """Тест уникальности ID задач"""
        task1 = Task(title="Задача 1")
        task2 = Task(title="Задача 2")
        
        assert task1.id != task2.id
    
    def test_task_timestamps(self):
        """Тест временных меток"""
        task = Task(title="Задача с временными метками")
        
        assert task.created_at <= datetime.utcnow()
        assert task.updated_at <= datetime.utcnow()
        # При создании временные метки должны быть очень близки (в пределах микросекунд)
        time_diff = abs((task.created_at - task.updated_at).total_seconds())
        assert time_diff < 0.001  # Разница менее 1 миллисекунды 