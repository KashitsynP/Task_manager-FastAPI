import pytest
from uuid import uuid4
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.repository import TaskDatabase
from app.models import Task, TaskCreate, TaskUpdate, TaskStatus


class TestTaskDatabase:
    """Тесты для класса TaskDatabase (SQLAlchemy)"""
    
    def test_create_task(self, db_session: Session):
        """Тест создания задачи"""
        task_data = TaskCreate(
            title="Тестовая задача",
            description="Описание",
            status=TaskStatus.CREATED
        )
        task_db = TaskDatabase(db_session)
        created_task = task_db.create_task(task_data)
        
        assert created_task.title == "Тестовая задача"
        assert created_task.description == "Описание"
        assert created_task.status == TaskStatus.CREATED
    
    def test_get_task_existing(self, db_session: Session):
        """Тест получения существующей задачи"""
        task_db = TaskDatabase(db_session)
        created_task = task_db.create_task(TaskCreate(title="Задача для получения"))
        
        retrieved_task = task_db.get_task(created_task.id)
        
        assert retrieved_task is not None
        assert retrieved_task.id == created_task.id
        assert retrieved_task.title == "Задача для получения"
    
    def test_get_task_nonexistent(self, db_session: Session):
        """Тест получения несуществующей задачи"""
        task_db = TaskDatabase(db_session)
        nonexistent_id = uuid4()
        retrieved_task = task_db.get_task(nonexistent_id)
        
        assert retrieved_task is None
    
    def test_get_all_tasks_empty(self, db_session: Session):
        """Тест получения всех задач из пустой базы"""
        task_db = TaskDatabase(db_session)
        tasks = task_db.get_all_tasks()
        
        assert tasks == []
        assert len(tasks) == 0
    
    def test_get_all_tasks_multiple(self, db_session: Session):
        """Тест получения всех задач"""
        task_db = TaskDatabase(db_session)
        task_db.create_task(TaskCreate(title="Задача 1"))
        task_db.create_task(TaskCreate(title="Задача 2"))
        task_db.create_task(TaskCreate(title="Задача 3"))
        
        tasks = task_db.get_all_tasks()
        
        assert len(tasks) == 3
        titles = [task.title for task in tasks]
        assert "Задача 1" in titles
        assert "Задача 2" in titles
        assert "Задача 3" in titles
    
    def test_update_task_existing(self, db_session: Session):
        """Тест обновления существующей задачи"""
        task_db = TaskDatabase(db_session)
        created_task = task_db.create_task(TaskCreate(title="Исходная задача"))
        
        update_data = TaskUpdate(
            title="Обновленная задача",
            description="Новое описание",
            status=TaskStatus.COMPLETED
        )
        
        updated_task = task_db.update_task(created_task.id, update_data)
        
        assert updated_task is not None
        assert updated_task.title == "Обновленная задача"
        assert updated_task.description == "Новое описание"
        assert updated_task.status == TaskStatus.COMPLETED
        assert updated_task.updated_at >= created_task.updated_at
    
    def test_update_task_partial(self, db_session: Session):
        """Тест частичного обновления задачи"""
        task_db = TaskDatabase(db_session)
        created_task = task_db.create_task(TaskCreate(title="Исходная задача", description="Исходное описание", status=TaskStatus.CREATED))
        
        update_data = TaskUpdate(title="Только название обновлено")
        
        updated_task = task_db.update_task(created_task.id, update_data)
        
        assert updated_task is not None
        assert updated_task.title == "Только название обновлено"
        assert updated_task.description == "Исходное описание"  # Не изменилось
        assert updated_task.status == TaskStatus.CREATED  # Не изменилось
    
    def test_update_task_nonexistent(self, db_session: Session):
        """Тест обновления несуществующей задачи"""
        task_db = TaskDatabase(db_session)
        nonexistent_id = uuid4()
        update_data = TaskUpdate(title="Новое название")
        
        updated_task = task_db.update_task(nonexistent_id, update_data)
        
        assert updated_task is None
    
    def test_delete_task_existing(self, db_session: Session):
        """Тест удаления существующей задачи"""
        task_db = TaskDatabase(db_session)
        created_task = task_db.create_task(TaskCreate(title="Задача для удаления"))
        
        success = task_db.delete_task(created_task.id)
        
        assert success is True
        assert task_db.get_task(created_task.id) is None
    
    def test_delete_task_nonexistent(self, db_session: Session):
        """Тест удаления несуществующей задачи"""
        task_db = TaskDatabase(db_session)
        nonexistent_id = uuid4()
        
        success = task_db.delete_task(nonexistent_id)
        
        assert success is False 