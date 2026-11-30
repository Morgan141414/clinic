# Архитектура — Dental Atelier DCMS

## Обзор

```
┌──────────────────────────────────────────────────┐
│                   NGINX (port 8080)               │
│  ┌────────────────┐  ┌─────────────────────────┐ │
│  │  Static Files   │  │  Reverse Proxy /api/    │ │
│  │  React SPA      │  │  → FastAPI (port 8000)  │ │
│  └────────────────┘  └─────────────────────────┘ │
└──────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   PostgreSQL           Redis             S3 Storage
   (port 5432)       (port 6379)         (images)
```

## Frontend Architecture

React SPA с двумя доменами маршрутов:

- `/` — Публичный сайт (PublicLayout)
- `/admin/*` — CRM (AdminLayout, защищён авторизацией)

### Feature-based structure

```
frontend/src/
├── components/ui/     — shadcn/ui базовые компоненты
├── layouts/           — PublicLayout, AdminLayout
├── pages/
│   ├── public/        — Страницы публичного сайта
│   └── admin/         — Страницы CRM
├── features/          — Доменные модули (patients, appointments, etc.)
├── hooks/             — Общие хуки (useAuth, etc.)
├── services/          — API client
└── lib/               — Утилиты и дизайн-токены
```

## Backend Architecture

```
backend/app/
├── main.py            — FastAPI application
├── core/config.py     — Pydantic Settings
├── db/                — Database engine, session, base
├── models/domain.py   — SQLAlchemy ORM models
├── schemas.py         — Pydantic request/response schemas
├── repositories.py    — Data access layer
├── services/          — Business logic layer
├── auth.py            — Identity stores
├── auth_api.py        — Auth endpoints + RBAC
├── api.py             — Domain API endpoints
├── integrations/      — External services (GBD FL, etc.)
└── tasks/             — Background tasks
```

### Слои

1. **API Layer** (api.py, auth_api.py) — HTTP, валидация, авторизация
2. **Service Layer** (services/) — Бизнес-логика, транзакции
3. **Repository Layer** (repositories.py) — Доступ к данным
4. **Model Layer** (models/) — ORM-сущности

## Security

- JWT: Access (15 мин) + Refresh (14 дней)
- Argon2id для паролей
- RBAC на backend для каждого endpoint
- Rate limiting через Redis
- Audit log для медицинских данных
- clinic_id isolation для мультифилиальности

## Database

PostgreSQL 16 с именованными ограничениями.  
Все миграции через Alembic.  
Медицинские данные версионируемые (append-only).

## Deployment

Docker Compose с 4 сервисами:
- `db` — PostgreSQL
- `redis` — Redis
- `api` — FastAPI (read-only container, no-new-privileges)
- `web` — Nginx + React static files
