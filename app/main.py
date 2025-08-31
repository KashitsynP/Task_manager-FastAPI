from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import uvicorn

from app.core.config import settings
from app.db.connection import get_db
from app.db.repository import TaskDatabase
from app.models import Task, TaskCreate, TaskStatus, TaskUpdate

# Создание FastAPI приложения
app = FastAPI(
    title=settings.APP_NAME,
    description="API для управления задачами",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    debug=settings.DEBUG
)


@app.get("/", tags=["Root"])
def root():
    """Корневой эндпоинт"""
    return {"message": "Добро пожаловать в Менеджер задач!"}


@app.post("/tasks/", response_model=Task, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(
    task: TaskCreate,
    session: Session = Depends(get_db)
):
    """
    Создать новую задачу.
    
    - **title**: Название задачи (обязательно)
    - **description**: Описание задачи (опционально)
    - **status**: Статус задачи (по умолчанию "created")
    """
    task_db = TaskDatabase(session)
    created_task = task_db.create_task(task)
    return created_task


@app.get("/tasks/", response_model=List[Task], tags=["Tasks"])
def get_tasks(session: Session = Depends(get_db)):
    """
    Получить список всех задач.
    
    Возвращает массив всех задач в системе.
    """
    task_db = TaskDatabase(session)
    return task_db.get_all_tasks()


@app.get("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def get_task(
    task_id: UUID,
    session: Session = Depends(get_db)
):
    """
    Получить задачу по ID.
    
    - **task_id**: Уникальный идентификатор задачи.
    """
    task_db = TaskDatabase(session)
    task = task_db.get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена"
        )
    return task


@app.put("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    session: Session = Depends(get_db)
):
    """
    Обновить задачу.
    
    - **task_id**: Уникальный идентификатор задачи
    - **task_update**: Данные для обновления (все поля опциональны).
    """
    task_db = TaskDatabase(session)
    updated_task = task_db.update_task(task_id, task_update)
    if updated_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена"
        )
    return updated_task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(
    task_id: UUID,
    session: Session = Depends(get_db)
):
    """
    Удалить задачу.
    
    - **task_id**: Уникальный идентификатор задачи.
    """
    task_db = TaskDatabase(session)
    success = task_db.delete_task(task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с ID {task_id} не найдена"
        )
    return JSONResponse(content=None, status_code=status.HTTP_204_NO_CONTENT)


@app.get("/tasks/status/{status}", response_model=List[Task], tags=["Tasks"])
def get_tasks_by_status(
    status: TaskStatus,
    session: Session = Depends(get_db)
):
    """
    Получить задачи по статусу.
    
    - **status**: Статус задач для фильтрации.
    """
    task_db = TaskDatabase(session)
    return task_db.get_tasks_by_status(status)


@app.get("/health", tags=["Health"])
def health_check():
    """Проверка состояния сервиса."""
    return {"status": "healthy", "service": "task-manager"}


if __name__ == "__main__":
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
