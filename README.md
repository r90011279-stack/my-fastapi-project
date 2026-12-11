# FastAPI Microservices: ToDo & Short URL

Два микросервиса на базе FastAPI с хранением данных в SQLite и упаковкой в Docker.

## Структура проекта
- `todo_app/` — ToDo-сервис (CRUD для задач)
- `shorturl_app/` — Сервис сокращения URL

## Запуск через Docker

1. Создайте именованные тома:
```bash
docker volume create todo_data
docker volume create shorturl_data
```

2. Сборка образов:
```bash
docker build -t renzo91529/todo-service:latest todo_app/
docker build -t renzo91529/shorturl-service:latest shorturl_app/
```

3. Запуск контейнеров:
```bash
docker run -d -p 8000:80 -v todo_data:/app/data renzo91529/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data renzo91529/shorturl-service:latest
```

## Документация API (Swagger)
- ToDo-сервис: http://localhost:8000/docs
- Short URL сервис: http://localhost:8001/docs
