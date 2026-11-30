# API Specification — MVP

## Общие правила

- Base path: `/api/v1`.
- Формат: JSON, UTF-8. Ошибки — единый объект `{ "code", "message", "details", "request_id" }`.
- Время: ISO 8601 с timezone на входе; хранение UTC; клиническая timezone: `Asia/Almaty`.
- Пагинация: `page`, `page_size` с серверным максимумом.
- Идентификаторы: UUID. ИИН никогда не передаётся в URL и не попадает в обычные логи.
- Защищённые методы требуют Bearer access token и backend-проверку permission.

## Auth

| Метод | Endpoint | Назначение | Доступ |
|---|---|---|---|
| POST | `/auth/login` | Вход, access/refresh | public, rate-limited |
| POST | `/auth/refresh` | Ротация refresh-токена | authenticated session |
| POST | `/auth/logout` | Отзыв refresh-сессии | authenticated |
| GET | `/auth/me` | Текущий пользователь и permissions | authenticated |

## Публичный сайт

| Метод | Endpoint | Назначение |
|---|---|---|
| GET | `/public/services` | Опубликованные услуги и цены |
| GET | `/public/doctors` | Опубликованные профили врачей |
| GET | `/public/promotions` | Активные акции |
| GET | `/public/reviews` | Опубликованные отзывы |
| GET | `/public/availability` | Свободные слоты без медданных |
| POST | `/public/appointments` | Заявка на запись с consent |

`POST /public/appointments` требует услугу, дату/время, контакт, выбранную локаль и идентификатор согласия. Ответ не раскрывает данные других пациентов.

## CRM

| Метод | Endpoint | Permission |
|---|---|---|
| GET/POST | `/patients` | `patients:read/create` |
| GET/PATCH | `/patients/{id}` | `patients:read/update` |
| GET/POST/PATCH | `/appointments` | `appointments:read/write` |
| GET | `/schedules/availability` | `schedule:read` |
| GET/POST | `/doctors` | `doctors:read/write` |
| GET/POST | `/patients/{id}/consents` | `patients:read/write` |
| GET | `/patients/{id}/medical-record` | `medical:read` |
| POST | `/patients/{id}/medical-record/versions` | `medical:write` |
| GET | `/patients/{id}/odontogram` | `medical:read` |
| POST | `/patients/{id}/odontogram/versions` | `medical:write` |
| GET/POST/PATCH | `/treatment-plans` | `treatment:read/write` |
| GET/POST | `/payments` | `finance:read/write` |
| GET/POST/PATCH | `/promotions` | `content:read/write` |
| GET/POST/PATCH | `/media` | `content:read/write` |
| GET | `/audit-logs` | `audit:read` |

## Iteration 2: mock API для CRM

Iteration 2 подключает CRM к demo/mock API для сценариев пациентов и расписания. Контракт ниже описывает интеграционный слой и не означает наличие production-хранилища или реальных внешних интеграций.

### Общие правила mock API

- CRM использует единый API base URL, задаваемый конфигурацией окружения; URL не должен быть зашит в компонентах.
- Ответы и ошибки проходят через типизированный клиент. Минимальные состояния UI: `loading`, `success`, `empty`, `error`.
- Mock-данные синтетические, могут сбрасываться при перезапуске и маркируются `DEMO`.
- Для списков используются `page` и `page_size`; сервер ограничивает максимальный размер страницы.
- Demo API не принимает реальные ИИН, медицинские документы, платежи или снимки.

### Пациенты

| Метод | Endpoint | Назначение | Permission |
|---|---|---|---|
| GET | `/patients?page={page}&page_size={page_size}&search={query}` | Список и поиск demo-пациентов | `patients:read` |
| POST | `/patients` | Создание demo-пациента с consent | `patients:create` |
| GET | `/patients/{id}` | Карточка demo-пациента | `patients:read` |

Минимальные поля создания: `first_name`, `last_name`, `phone`, `consent_id`. ИИН в Iteration 2 не обязателен и не должен быть выдуман. Ответ содержит только синтетические demo-данные.

### Расписание

| Метод | Endpoint | Назначение | Permission |
|---|---|---|---|
| GET | `/appointments?from={iso_datetime}&to={iso_datetime}&doctor_id={id}&status={status}` | Записи за период | `appointments:read` |
| GET | `/schedules/availability?from={iso_datetime}&to={iso_datetime}&doctor_id={id}&service_id={id}` | Свободные demo-слоты | `schedule:read` |
| POST | `/appointments` | Создание записи на свободный слот | `appointments:write` |
| PATCH | `/appointments/{id}` | Перенос или изменение статуса | `appointments:write` |

Время передаётся как ISO 8601 с timezone. Клиент отображает время в `Asia/Almaty`. При пересечении врача, кабинета, кресла, длительности или ограниченного оборудования API возвращает `409 APPOINTMENT_CONFLICT` и не создаёт запись.

Пример тела создания записи:

```json
{
  "patient_id": "demo-patient-001",
  "doctor_id": "demo-doctor-001",
  "service_id": "demo-service-cleaning",
  "start_at": "2026-12-01T10:00:00+05:00",
  "duration_minutes": 60,
  "clinic_id": "demo-clinic-001"
}
```

### Ошибки и ограничения Iteration 2

- `400 VALIDATION_ERROR` — неверные поля запроса.
- `404 RESOURCE_NOT_FOUND` — demo-ресурс отсутствует или недоступен в текущем scope.
- `409 APPOINTMENT_CONFLICT` — слот уже занят или нарушены ограничения расписания.
- `422 CONSENT_REQUIRED` — отсутствует требуемое согласие для публичного/пациентского действия.
- `503 MOCK_API_UNAVAILABLE` — mock API недоступен; CRM должна сохранить введённые несекретные поля формы локально только на время текущего шага и предложить повторить запрос.

Mock API не обеспечивает production-гарантии хранения, восстановления, аудита, конкурентного доступа и юридически значимой обработки медицинских данных. Реальные интеграции, PostgreSQL, JWT/RBAC и внешние уведомления остаются за пределами Iteration 2.

## Запись и конфликты

Backend атомарно проверяет врача, кабинет, кресло, длительность и оборудование в транзакции. При конфликте возвращается `409 APPOINTMENT_CONFLICT`; клиент не должен повторять создание вслепую. Статусы: `new`, `pending_confirmation`, `confirmed`, `checked_in`, `completed`, `cancelled`, `no_show`.

## RBAC

Роль задаёт набор permissions, но permission-check выполняется для каждой операции и объекта. Минимальные роли и права описаны в `docs/security/rbac.md`. UI может скрывать недоступные действия только как удобство, не как механизм безопасности.

## Versioning и audit

Изменение медкарты или одонтограммы создаёт новую версию с `version`, `created_by`, `created_at`, `reason`, снимком данных и ссылкой на предыдущую версию. DELETE для медицинских записей отсутствует. Ошибки доступа не должны раскрывать существование чужой карточки: использовать `404`/`403` согласно политике ресурса.

## Future endpoints

Интеграция `/integrations/gbdfl/lookup`, уведомления, склад, бонусы, реальные платежи и GDPR-портability не входят в MVP. Их контракты нельзя реализовывать как рабочие без подтверждённого провайдера и юридических требований.

