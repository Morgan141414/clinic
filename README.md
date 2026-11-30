# Dental Atelier — Dental Clinic Management System

MVP-платформа для премиальной стоматологической клиники: публичный сайт Dental Atelier и внутренняя CRM для пациентов, расписания, лечения и финансов.

## Статус

Проект находится в активной разработке. Текущая версия — демонстрационный MVP без реальных медицинских данных и подключённых государственных/платёжных интеграций.

## Быстрый старт

```bash
# Frontend
npm install
npm run dev

# Backend
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

Подробности архитектуры и ограничения MVP описаны в `ARCHITECTURE.md` и `AGENTS.md`.

