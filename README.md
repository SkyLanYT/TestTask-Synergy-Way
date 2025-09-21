# Synergy Way Test Task

Проєкт для тестового завдання (**FastAPI + SQLAlchemy + Celery + Redis**).  

---

## Швидкий старт

### Запуск у Docker
```bash
docker compose up --build
```

- API: [http://localhost:8000/api/](http://localhost:8000/api/)  
- Swagger: [http://localhost:8000/api/docs](http://localhost:8000/api/docs)  
- OpenAPI schema: [http://localhost:8000/api/schema](http://localhost:8000/api/schema)  

---

## Міграції БД
```bash
docker compose exec web alembic upgrade head
```

---

## Тести
```bash
docker compose exec web pytest -q
```

---

## Лінтери та форматування
### Перевірка Ruff
```bash
docker compose exec web ruff check .
```

### Автофікс Ruff
```bash
docker compose exec web ruff check . --fix
```

### Форматування Black
```bash
docker compose exec web black .
```

---

## Celery Worker
```bash
docker compose exec worker celery -A app.core.celery_app.celery worker --loglevel=info
```

---

## Виконання задач вручну
```bash
docker compose exec worker python - <<'PY'
from app.tasks.users import fetch_users_task
res = fetch_users_task.delay()
print("task_id:", res.id)
PY
```

---

## Deploy to AWS

### Option A — ECS Fargate (рекомендовано)

**Передумови**
- AWS CLI v2 (`aws configure`)
- Створені ECR репозиторії для `web`, `worker`, `beat`
- Redis (Amazon ElastiCache) та Postgres (Amazon RDS)

**Збірка та пуш образів**
```bash
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <aws_account>.dkr.ecr.<region>.amazonaws.com

docker build -t synergy-web -f docker/web.Dockerfile .
docker tag synergy-web:latest $ECR_REPO_WEB:latest
docker push $ECR_REPO_WEB:latest

docker build -t synergy-worker -f docker/worker.Dockerfile .
docker tag synergy-worker:latest $ECR_REPO_WORKER:latest
docker push $ECR_REPO_WORKER:latest

docker build -t synergy-beat -f docker/beat.Dockerfile .
docker tag synergy-beat:latest $ECR_REPO_BEAT:latest
docker push $ECR_REPO_BEAT:latest
```

**ECS Setup**
- VPC + сабнети
- ALB + Target Group для `web`
- Task Definitions для `web`, `worker`, `beat`
- ECS Services (Fargate) для кожного контейнера

**Команди**
- `web`: `uvicorn app.api.main:app --host 0.0.0.0 --port 8000`
- `worker`: `celery -A app.core.celery_app.celery worker --loglevel=info --concurrency=2`
- `beat`: `celery -A app.core.celery_app.celery beat --loglevel=info`

**Env vars**
- `DATABASE_URL=postgresql+psycopg://<user>:<pass>@<rds-host>:5432/<db>`
- `REDIS_URL=redis://<elasticache-host>:6379/0`
- `PYTHONUNBUFFERED=1`

---

### Option B — EC2 + docker-compose (демо)

**Кроки**
1. Підняти EC2, встановити Docker + Docker Compose
2. Налаштувати `.env` з `DATABASE_URL` і `REDIS_URL`
3. Скопіювати `docker-compose.yml` на сервер
4. Запустити:
   ```bash
   docker compose pull
   docker compose up -d
   ```
5. Повісити Nginx/ALB перед `web`

**Приклад services**
```yaml
services:
  web:
    image: <aws_account>.dkr.ecr.<region>.amazonaws.com/synergy-web:latest
    env_file: .env
    ports: ["80:8000"]
    command: uvicorn app.api.main:app --host 0.0.0.0 --port 8000
    depends_on: [redis, db]

  worker:
    image: <aws_account>.dkr.ecr.<region>.amazonaws.com/synergy-worker:latest
    env_file: .env
    command: celery -A app.core.celery_app.celery worker --loglevel=info --concurrency=2
    depends_on: [redis, db]

  beat:
    image: <aws_account>.dkr.ecr.<region>.amazonaws.com/synergy-beat:latest
    env_file: .env
    command: celery -A app.core.celery_app.celery beat --loglevel=info
    depends_on: [redis, db]

  redis:
    image: redis:7-alpine
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: synergy
      POSTGRES_USER: synergy
      POSTGRES_PASSWORD: synergy
```

---

## Healthcheck
```python
@app.get("/healthz")
def healthz():
    return {"ok": True}
```
