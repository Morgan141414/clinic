# Dental Atelier DCMS — Database Schema

## Текущие таблицы (реализованы)

### Core
- `clinics` — Филиалы клиники
- `users` — Пользователи системы (сотрудники)
- `roles` — Роли (super_admin, owner, administrator, dentist, etc.)
- `permissions` — Права доступа
- `user_roles` — M2M связь пользователей и ролей
- `role_permissions` — M2M связь ролей и прав
- `refresh_sessions` — JWT refresh сессии

### Patients
- `patients` — Пациенты (ФИО, ИИН зашифрован, контакты)
- `patient_consents` — Согласия на обработку персональных данных

### Appointments
- `appointments` — Записи на приём
- `doctors` — Врачи
- `rooms` — Кабинеты
- `dental_chairs` — Стоматологические кресла

### Medical Records (append-only)
- `medical_record_versions` — Версии медицинских записей
- `diagnoses` — Диагнозы (привязаны к версии записи)
- `tooth_states` — Состояния зубов (привязаны к версии записи)
- `tooth_surface_states` — Состояния поверхностей зубов

### Public Booking
- `public_booking_requests` — Заявки с публичного сайта

## Запланированные таблицы

- `services` — Услуги клиники
- `doctor_schedules` — Графики работы врачей
- `doctor_breaks` — Перерывы и отпуска
- `treatment_plans` — Планы лечения
- `treatment_items` — Процедуры в плане
- `payments` — Платежи
- `invoices` — Счета
- `promotions` — Акции
- `reviews` — Отзывы
- `media` — Медиатека
- `notifications` — Уведомления
- `audit_logs` — Журнал действий

## Принципы

1. UUID как primary key (uuid4)
2. `clinic_id` — обязательный FK для мультифилиальности
3. Все даты — `DateTime(timezone=True)`, хранение в UTC
4. ИИН — зашифрован (`iin_encrypted`)
5. Медицинские данные — append-only, версионируемые
6. Именованные constraints через naming convention
7. Все изменения — через Alembic миграции
