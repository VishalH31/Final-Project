# Counterfeit Pesticide Detection Platform

Mobile-first verification for farmers: scan QR/barcode, cross-check registry, analyze label images with CV.

**Documentation:** [docs/problemStatement.md](docs/problemStatement.md) · [docs/architecture.md](docs/architecture.md) · [docs/implementation-plan.md](docs/implementation-plan.md)

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose v2
- [Node.js](https://nodejs.org/) 20+ (frontend dev server)
- [Python](https://www.python.org/) 3.11+ (optional local backend without Docker)

## Quick start (Phase 0)

### 1. Infrastructure and services

```bash
cd infra
docker compose up --build
```

Services:

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| Mock CV | http://localhost:8001 |
| MinIO console | http://localhost:9001 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

Migrations run automatically when the API container starts.

### 2. Frontend (health check via proxy)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the app calls `GET /health` through the Vite proxy.

### 3. ML embedding spike (local)

```bash
cd ml
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
python scripts/embedding_spike.py
```

See [ml/README.md](ml/README.md) for baseline similarity notes.

## Repository layout

```text
frontend/     React PWA (Vite)
backend/      FastAPI + Alembic
ml/           Mock CV service + ML scripts
infra/        Docker Compose
shared/       OpenAPI contract
docs/         Product and engineering docs
```

## API contract

Canonical OpenAPI: [shared/openapi.yaml](shared/openapi.yaml). The backend serves the same spec at `/openapi.json`.

## Development commands

**Backend (local):**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Tests:**

```bash
cd backend && pytest
cd frontend && npm run lint && npm test
```

## CI

GitHub Actions runs backend tests and frontend lint/test on push (see `.github/workflows/ci.yml`).
