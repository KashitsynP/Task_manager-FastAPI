import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.models import Task, TaskCreate, TaskStatus


class TestRootEndpoint:
    """Тесты для корневого эндпоинта"""
    
    def test_root_endpoint(self, client):
        """Тест корневого эндпоинта"""
        response = client.get("/")
        
        assert response.status_code == 200
        assert response.json() == {"message": "Добро пожаловать в Менеджер задач!"}


class TestHealthEndpoint:
    """Тесты для эндпоинта проверки состояния"""
    
    def test_health_check(self, client):
        """Тест проверки состояния сервиса"""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "service": "task-manager"}


class TestCreateTask:
    """Тесты для создания задач"""
    
    def test_create_task_success(self, client, sample_task_data):
        """Тест успешного создания задачи"""
        response = client.post("/tasks/", json=sample_task_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["title"] == sample_task_data["title"]
        assert data["description"] == sample_task_data["description"]
        assert data["status"] == sample_task_data["status"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_task_minimal_data(self, client):
        """Тест создания задачи с минимальными данными"""
        task_data = {"title": "Минимальная задача"}
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["title"] == "Минимальная задача"
        assert data["description"] is None
        assert data["status"] == "created"
    
    def test_create_task_invalid_title_empty(self, client):
        """Тест создания задачи с пустым названием"""
        task_data = {"title": ""}
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == 422
    
    def test_create_task_invalid_title_too_long(self, client):
        """Тест создания задачи с слишком длинным названием"""
        task_data = {"title": "a" * 201}
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == 422
    
    def test_create_task_missing_title(self, client):
        """Тест создания задачи без названия"""
        task_data = {"description": "Описание без названия"}
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == 422


class TestGetTasks:
    """Тесты для получения задач"""
    
    def test_get_tasks_empty(self, client):
        """Тест получения пустого списка задач"""
        response = client.get("/tasks/")
        
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_tasks_multiple(self, client):
        """Тест получения нескольких задач"""
        # Создаем несколько задач
        task1_data = {"title": "Задача 1"}
        task2_data = {"title": "Задача 2", "status": "in_progress"}
        
        client.post("/tasks/", json=task1_data)
        client.post("/tasks/", json=task2_data)
        
        response = client.get("/tasks/")
        
        assert response.status_code == 200
        tasks = response.json()
        
        assert len(tasks) == 2
        titles = [task["title"] for task in tasks]
        assert "Задача 1" in titles
        assert "Задача 2" in titles


class TestGetTask:
    """Тесты для получения одной задачи"""
    
    def test_get_task_success(self, client, sample_task_data):
        """Тест успешного получения задачи"""
        # Создаем задачу
        create_response = client.post("/tasks/", json=sample_task_data)
        task_id = create_response.json()["id"]
        
        # Получаем задачу
        response = client.get(f"/tasks/{task_id}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == task_id
        assert data["title"] == sample_task_data["title"]
        assert data["description"] == sample_task_data["description"]
        assert data["status"] == sample_task_data["status"]
    
    def test_get_task_not_found(self, client):
        """Тест получения несуществующей задачи"""
        nonexistent_id = str(uuid4())
        response = client.get(f"/tasks/{nonexistent_id}")
        
        assert response.status_code == 404
        assert "не найдена" in response.json()["detail"]
    
    def test_get_task_invalid_uuid(self, client):
        """Тест получения задачи с невалидным UUID"""
        response = client.get("/tasks/invalid-uuid")
        
        assert response.status_code == 422


class TestUpdateTask:
    """Тесты для обновления задач"""
    
    def test_update_task_success(self, client, sample_task_data):
        """Тест успешного обновления задачи"""
        # Создаем задачу
        create_response = client.post("/tasks/", json=sample_task_data)
        task_id = create_response.json()["id"]
        
        # Обновляем задачу
        update_data = {
            "title": "Обновленное название",
            "description": "Обновленное описание",
            "status": "completed"
        }
        response = client.put(f"/tasks/{task_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["title"] == "Обновленное название"
        assert data["description"] == "Обновленное описание"
        assert data["status"] == "completed"
    
    def test_update_task_partial(self, client, sample_task_data):
        """Тест частичного обновления задачи"""
        # Создаем задачу
        create_response = client.post("/tasks/", json=sample_task_data)
        task_id = create_response.json()["id"]
        
        # Обновляем только название
        update_data = {"title": "Только название обновлено"}
        response = client.put(f"/tasks/{task_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["title"] == "Только название обновлено"
        assert data["description"] == sample_task_data["description"]  # Не изменилось
        assert data["status"] == sample_task_data["status"]  # Не изменилось
    
    def test_update_task_not_found(self, client):
        """Тест обновления несуществующей задачи"""
        nonexistent_id = str(uuid4())
        update_data = {"title": "Новое название"}
        response = client.put(f"/tasks/{nonexistent_id}", json=update_data)
        
        assert response.status_code == 404
        assert "не найдена" in response.json()["detail"]
    
    def test_update_task_invalid_uuid(self, client):
        """Тест обновления задачи с невалидным UUID"""
        update_data = {"title": "Новое название"}
        response = client.put("/tasks/invalid-uuid", json=update_data)
        
        assert response.status_code == 422


class TestDeleteTask:
    """Тесты для удаления задач"""
    
    def test_delete_task_success(self, client, sample_task_data):
        """Тест успешного удаления задачи"""
        # Создаем задачу
        create_response = client.post("/tasks/", json=sample_task_data)
        task_id = create_response.json()["id"]
        
        # Удаляем задачу
        response = client.delete(f"/tasks/{task_id}")
        
        assert response.status_code == 204
        
        # Проверяем, что задача действительно удалена
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 404
    
    def test_delete_task_not_found(self, client):
        """Тест удаления несуществующей задачи"""
        nonexistent_id = str(uuid4())
        response = client.delete(f"/tasks/{nonexistent_id}")
        
        assert response.status_code == 404
        assert "не найдена" in response.json()["detail"]
    
    def test_delete_task_invalid_uuid(self, client):
        """Тест удаления задачи с невалидным UUID"""
        response = client.delete("/tasks/invalid-uuid")
        
        assert response.status_code == 422


class TestGetTasksByStatus:
    """Тесты для получения задач по статусу"""
    
    def test_get_tasks_by_status_empty(self, client):
        """Тест получения задач по статусу из пустой базы"""
        response = client.get("/tasks/status/created")
        
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_tasks_by_status_filtered(self, client):
        """Тест фильтрации задач по статусу"""
        # Создаем задачи с разными статусами
        task1_data = {"title": "Задача 1", "status": "created"}
        task2_data = {"title": "Задача 2", "status": "in_progress"}
        task3_data = {"title": "Задача 3", "status": "completed"}
        task4_data = {"title": "Задача 4", "status": "in_progress"}
        
        client.post("/tasks/", json=task1_data)
        client.post("/tasks/", json=task2_data)
        client.post("/tasks/", json=task3_data)
        client.post("/tasks/", json=task4_data)
        
        # Получаем задачи в работе
        response = client.get("/tasks/status/in_progress")
        
        assert response.status_code == 200
        tasks = response.json()
        
        assert len(tasks) == 2
        for task in tasks:
            assert task["status"] == "in_progress"
    
    def test_get_tasks_by_status_invalid(self, client):
        """Тест получения задач с невалидным статусом"""
        response = client.get("/tasks/status/invalid_status")
        
        assert response.status_code == 422 