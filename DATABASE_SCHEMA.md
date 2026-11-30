# Database Schema — MVP

## Принципы

PostgreSQL — источник истины. Все таблицы имеют UUID primary key, `created_at`, `updated_at` в UTC; бизнес-данные клиники несут `clinic_id`. Схема меняется только миграциями Alembic.

## Основные таблицы

| Таблица | Назначение | Важные связи |
|---|---|---|
| `clinics` | филиал/клиника | владелец врачей, кабинетов, услуг |
| `users` | учётные записи сотрудников | роли, audit logs |
| `roles`, `permissions`, `role_permissions` | RBAC | many-to-many |
| `patients` | демографические данные | clinic, consents, records |
| `patient_consents` | согласия и версия текста | patient, purpose |
| `patient_medical_record_versions` | версия медкарты | patient, author, previous_version |
| `doctors` | профиль врача | user, clinic |
| `doctor_schedules`, `doctor_breaks` | доступность | doctor |
| `rooms`, `chairs` | ресурс записи | clinic |
| `services` | услуги, цены, duration | clinic, publication state |
| `appointments`, `appointment_status_history` | записи и история статусов | patient, doctor, room, chair, service |
| `treatment_plans`, `treatment_items` | планы лечения | patient, author, service, tooth |
| `odontogram_versions`, `tooth_conditions`, `tooth_surfaces` | версионируемая зубная карта | patient, version, FDI tooth |
| `payments`, `invoices` | финансы | patient, appointment, plan |
| `promotions`, `reviews`, `media` | управляемый контент | clinic, media references |
| `audit_logs` | неизменяемый журнал действий | actor, clinic, resource |

## Одонтограмма

Постоянные зубы используют FDI/ISO 3950: 11–18, 21–28, 31–38, 41–48. Состояние поверхности хранится отдельно для `occlusal`, `mesial`, `distal`, `vestibular`, `oral`. Снимок версии должен позволять восстановить состояние на конкретный момент и сравнить версии. Молочные зубы — future work, отдельный тип набора, не смешивать с постоянными.

## Ограничения целостности

- unique `(clinic_id, external_id)` для импортируемых сущностей;
- unique FDI tooth внутри одной версии одонтограммы;
- check: сумма платежей не отрицательна, цена и duration не отрицательны;
- check: `valid_to > valid_from` для расписаний;
- exclusion/transaction lock или эквивалентная серверная проверка для пересекающихся ресурсов записи;
- `audit_logs` append-only: приложению запрещены UPDATE/DELETE.

## Чувствительные данные

ИИН, медицинские сведения и документы имеют отдельные поля/таблицы, минимальные индексы и ограниченный доступ. Не логировать их значения. Шифрование at rest, retention, локализация и трансграничная репликация требуют отдельного legal/security решения и помечены future work.

## Demo fixtures

Fixtures используют только синтетические записи с префиксом `DEMO-`. Реальные персональные данные и снимки запрещены. Mock GBDFL не создаёт записи пациентов автоматически и возвращает только явно обозначенный демонстрационный ответ.

