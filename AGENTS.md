# AGENTS.md — Правила разработки Dental Atelier DCMS

## Проект

Dental Atelier — Dental Clinic Management System (DCMS).  
Два продукта: публичный сайт + CRM для управления клиникой.

## Технологические ограничения

### Backend
- **Только** FastAPI + Python 3.12+.
- **Только** SQLAlchemy 2.0 + PostgreSQL. Никаких других БД.
- Все схемы API — Pydantic v2.
- Все миграции — Alembic. Никаких ручных ALTER TABLE.
- Пароли хешируются **только** через Argon2id.
- JWT: access token (15 мин) + refresh token (14 дней).
- Секреты **никогда** не хранятся в коде. Только через `.env`.
- Redis для кэширования и rate limiting.

### Frontend
- **Только** React + TypeScript.
- **Только** Tailwind CSS + shadcn/ui для стилей.
- Маршрутизация — React Router.
- Запросы к API — TanStack Query.
- Формы — React Hook Form + Zod.
- Иконки — Lucide React.
- Календарь — FullCalendar.
- Сборка — Vite.
- Алиас `@/` указывает на `frontend/src/`.

## Архитектурные правила

1. Бизнес-логика — **только на backend** (services/).
2. Frontend **не** содержит бизнес-логику. Только отображение и валидация форм.
3. Все запросы к БД — через ORM и repositories.
4. RBAC проверяется на **backend**, не только в UI.
5. Медицинские данные **версионируемые** — нельзя удалить или перезаписать.
6. `clinic_id` обязателен для всех доменных сущностей (мультифилиальность).
7. Время хранится в **UTC**, отображается в **Asia/Almaty**.
8. Денежные суммы — `Numeric`/`Decimal`, **не float**.

## Правила кода

- Не создавать дублирующие компоненты.
- Не смешивать UI и логику.
- Все новые функции — с тестами.
- Линтеры и тесты — перед завершением задачи.
- Не использовать реальные данные пациентов в тестах.
- Демо-данные явно помечаются как `[ДЕМО]`.

## Запрещено

- Хранить данные в localStorage (кроме JWT tokens).
- Создавать кнопки без действий.
- Подменять backend фронтендом.
- Игнорировать адаптивность.
- Использовать фиктивную авторизацию в production.
- Передавать мед. данные в сторонние сервисы без правового основания.
- Использовать неофициальные API государственных систем.

## Структура API

```
/api/v1/auth/        — Авторизация
/api/v1/patients/    — Пациенты
/api/v1/doctors/     — Врачи
/api/v1/appointments/— Записи
/api/v1/schedules/   — Расписание
/api/v1/services/    — Услуги
/api/v1/odontogram/  — Зубная карта
/api/v1/treatment-plans/ — Планы лечения
/api/v1/payments/    — Платежи
/api/v1/promotions/  — Акции
/api/v1/media/       — Медиатека
/api/v1/integrations/— Интеграции (ГБД ФЛ)
/api/v1/analytics/   — Аналитика
```

## Роли

| Роль | Код |
|------|-----|
| Super Admin | `super_admin` |
| Owner / Director | `owner` |
| Administrator | `administrator` |
| Dentist | `dentist` |
| Assistant | `assistant` |
| Accountant | `accountant` |
| Marketing Manager | `marketing` |
