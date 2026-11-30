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

## Запись и конфликты

Backend атомарно проверяет врача, кабинет, кресло, длительность и оборудование в транзакции. При конфликте возвращается `409 APPOINTMENT_CONFLICT`; клиент не должен повторять создание вслепую. Статусы: `new`, `pending_confirmation`, `confirmed`, `checked_in`, `completed`, `cancelled`, `no_show`.

## RBAC

Роль задаёт набор permissions, но permission-check выполняется для каждой операции и объекта. Минимальные роли и права описаны в `docs/security/rbac.md`. UI может скрывать недоступные действия только как удобство, не как механизм безопасности.

## Versioning и audit

Изменение медкарты или одонтограммы создаёт новую версию с `version`, `created_by`, `created_at`, `reason`, снимком данных и ссылкой на предыдущую версию. DELETE для медицинских записей отсутствует. Ошибки доступа не должны раскрывать существование чужой карточки: использовать `404`/`403` согласно политике ресурса.

## Future endpoints

Интеграция `/integrations/gbdfl/lookup`, уведомления, склад, бонусы, реальные платежи и GDPR-портability не входят в MVP. Их контракты нельзя реализовывать как рабочие без подтверждённого провайдера и юридических требований.

