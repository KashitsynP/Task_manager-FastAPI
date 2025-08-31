from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session
from app.models import Task, TaskCreate, TaskUpdate, TaskStatus
from app.db.models import TaskDB


class TaskDatabase:
    """PostgreSQL база данных для задач"""

    def __init__(self, session: Session):
        self.session = session

    def create_task(self, task_data: TaskCreate) -> Task:
        """Создать новую задачу"""
        db_task = TaskDB(
            title=task_data.title,
            description=task_data.description,
            status=task_data.status
        )

        self.session.add(db_task)
        self.session.commit()
        self.session.refresh(db_task)

        return self._db_to_model(db_task)

    def get_task(self, task_id: UUID) -> Optional[Task]:
        """Получить задачу по ID"""
        result = self.session.execute(
            select(TaskDB).where(TaskDB.id == str(task_id))
        )
        db_task = result.scalar_one_or_none()

        if db_task is None:
            return None

        return self._db_to_model(db_task)

    def get_all_tasks(self) -> List[Task]:
        """Получить все задачи"""
        result = self.session.execute(select(TaskDB))
        db_tasks = result.scalars().all()

        return [self._db_to_model(task) for task in db_tasks]

    def update_task(self, task_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        """Обновить задачу"""
        result = self.session.execute(
            select(TaskDB).where(TaskDB.id == str(task_id))
        )
        db_task = result.scalar_one_or_none()

        if db_task is None:
            return None

        update_data = {}
        if task_update.title is not None:
            update_data["title"] = task_update.title
        if task_update.description is not None:
            update_data["description"] = task_update.description
        if task_update.status is not None:
            update_data["status"] = task_update.status

        if update_data:
            # Добавляем обновление времени
            from datetime import datetime, timezone
            update_data["updated_at"] = datetime.now(timezone.utc)
            
            self.session.execute(
                update(TaskDB)
                .where(TaskDB.id == str(task_id))
                .values(**update_data)
            )
            self.session.commit()
            self.session.refresh(db_task)

        return self._db_to_model(db_task)

    def delete_task(self, task_id: UUID) -> bool:
        """Удалить задачу"""
        result = self.session.execute(
            delete(TaskDB).where(TaskDB.id == str(task_id))
        )
        self.session.commit()

        return result.rowcount > 0

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        """Получить задачи по статусу"""
        result = self.session.execute(
            select(TaskDB).where(TaskDB.status == status)
        )
        db_tasks = result.scalars().all()

        return [self._db_to_model(task) for task in db_tasks]

    def _db_to_model(self, db_task: TaskDB) -> Task:
        """Преобразовать DB модель в Pydantic модель"""
        # Проверяем, является ли ID уже UUID объектом
        task_id = db_task.id if isinstance(db_task.id, UUID) else UUID(db_task.id)
        
        return Task(
            id=task_id,
            title=db_task.title,
            description=db_task.description,
            status=db_task.status,
            created_at=db_task.created_at,
            updated_at=db_task.updated_at
        )
