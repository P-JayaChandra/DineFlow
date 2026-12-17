# DineFlow — Smart Hotel Restaurant Management

A local-first hotel restaurant operations platform. No third-party API keys or paid AI services are required.
The frontend includes a functional local demo mode; the Django backend provides the persistent application foundation.

## Features
- Role-oriented dashboard and restaurant operations
- Menu, tables, QR ordering, order lifecycle and kitchen display
- Inventory, recipe-based stock calculations, suppliers and purchases
- Billing, payment records, hotel rooms, room service and guest folios
- Analytics, local ML-style demand forecasting, feedback sentiment, recommendations,
  preparation estimates and anomaly rules
- Multi-branch data model and audit trail

## Stack
- Frontend: React + TypeScript + Vite
- Backend: Django + Django REST Framework
- Database: SQLite by default for easy local setup; PostgreSQL supported through DATABASE_URL
- AI: local Python algorithms; no external AI APIs
- Realtime: polling/local demo updates initially; WebSocket-ready architecture documented

## Run frontend
```bash
cd frontend
npm install
npm run dev
```

## Run backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend default: http://127.0.0.1:8000

## Notes
This is a development foundation, not a payment-provider integration or certified tax product.
Payment records are simulated locally. Configure applicable tax rules with an accountant before production use.
Never store card numbers or CVVs.


## Offline operations policy catalog (expanded)
The backend now includes a deterministic local policy catalog with 6,000 inspectable rules across inventory, kitchen, orders, reservations, staffing, billing, food quality, guest experience, analytics, maintenance, delivery, menu engineering, and security. It does not call external AI services or require API keys. Rules evaluate only metrics supplied by the application and produce suggested actions for human review.

Evaluate sample metrics from the backend directory:
```bash
python manage.py evaluate_local_policies --domain inventory --metrics '{"stock_days": 0, "waste_percent": 18}'
```

The catalog is a large configurable ruleset, not a claim that every enterprise workflow is production-certified. Review thresholds for your restaurant, and keep critical decisions under staff/manager supervision.

## Run with Docker

Requirements: Docker Desktop with Docker Compose enabled.

From the project root (the folder containing `docker-compose.yml`):

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Django admin: http://localhost:8000/admin/

Stop the services with `docker compose down`. Backend SQLite data is stored in the `dineflow_data` Docker volume.

## Makefile shortcuts

Run `make help` to see available commands. On Windows, use Git Bash, WSL, or another environment with GNU Make installed. The existing `backend/manage.py` is the Django application entry point.
