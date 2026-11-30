# Dental Atelier — Dental Clinic Management System (DCMS)

> Полноценная информационная система для стоматологической клиники.  
> Публичный сайт + CRM + API.

## Технологический стек

| Компонент | Технология |
|-----------|------------|
| Frontend | React 19 + TypeScript + Vite |
| Стили | Tailwind CSS + shadcn/ui |
| Формы | React Hook Form + Zod |
| Запросы | TanStack Query |
| Маршрутизация | React Router 7 |
| Календарь | FullCalendar |
| Backend | Python 3.12 + FastAPI |
| ORM | SQLAlchemy 2.0 |
| Миграции | Alembic |
| БД | PostgreSQL 16 |
| Кэш | Redis 7 |
| Авторизация | JWT + Argon2id |
| Инфраструктура | Docker + Nginx |

## Быстрый старт

### Требования

- Docker и Docker Compose
- Или: Node.js 22+, Python 3.12+, PostgreSQL 16+, Redis 7+

### Запуск через Docker

```bash
cp .env.example .env
# Отредактируйте .env — задайте пароли и секреты

docker compose up --build
```

После запуска:
- **Публичный сайт**: http://localhost:8080
- **CRM**: http://localhost:8080/admin
- **API (Swagger)**: http://localhost:8080/api/v1/docs
- **Health check**: http://localhost:8080/health

### Локальная разработка

#### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Настройте .env с подключением к PostgreSQL
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
npm install
npm run dev
# → http://localhost:5173
```

### Создание администратора

```bash
# Через переменные окружения в .env:
CLINIC_SEED_ADMIN_EMAIL=admin@dentalatelier.kz
CLINIC_SEED_ADMIN_PASSWORD=your-secure-password
CLINIC_SEED_CLINIC_NAME=Dental Atelier

# Запустите seed-скрипт:
python -m app.seed
```

### Миграции

```bash
cd backend
alembic upgrade head          # Применить
alembic downgrade -1          # Откатить
alembic revision --autogenerate -m "description"  # Создать
```

### Тесты

```bash
cd backend && pytest
```

## Структура проекта

```
dental-platform/
├── frontend/src/
│   ├── components/ui/     # shadcn/ui компоненты
│   ├── layouts/           # PublicLayout, AdminLayout
│   ├── pages/             # public/, admin/
│   ├── hooks/             # useAuth и др.
│   ├── services/          # API клиент
│   └── lib/               # utils, design-tokens
├── backend/
│   ├── app/
│   │   ├── api.py         # REST endpoints
│   │   ├── auth.py        # Identity store
│   │   ├── auth_api.py    # Auth routes
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── repositories.py
│   │   └── core/config.py
│   ├── alembic/           # Миграции
│   └── tests/
├── infrastructure/
│   ├── docker/
│   └── nginx/
├── docs/
├── docker-compose.yml
├── .env.example
├── AGENTS.md
└── ARCHITECTURE.md
```

## Лицензия

Проприетарная. © Dental Atelier.
