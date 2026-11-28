# Enterprise Operations Platform with AI Agents (ForgeOps)

**Status:** Portfolio prototype / in development. This repository is being prepared for a demo deployment; it is not a production operations platform and has not been security-audited.

ForgeOps is an engineering-operations workspace for tracking work items and reviewing AI-assisted triage proposals. AI recommendations are advisory. An administrator must approve or reject each proposal; approval only records a decision and does not execute infrastructure or third-party actions.

## Stack

- Frontend: React, TypeScript, Vite
- API: Python, FastAPI, Pydantic, SQLAlchemy
- Database: PostgreSQL (SQLite for automated tests)
- Security: Argon2 password hashing, JWT access tokens, admin/engineer/viewer role checks
- AI: optional OpenAI-compatible completion for drafting; deterministic fallback without a model API key
- Operations: Docker, Docker Compose, structured JSON logs, Prometheus metrics, GitHub Actions

## Features

- Role-aware operations dashboard
- Create and view engineering work items with severity levels
- Draft AI-assisted triage proposals
- Human approval/rejection workflow with audit events
- Health and Prometheus metrics endpoints
- First administrator bootstrap through trusted environment variables

## Local development

Backend:

```bash
cd backend
python -m venv .venv
# Activate the virtual environment
pip install -r requirements.txt
DATABASE_URL=sqlite:///./local.db JWT_SECRET=replace-this python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
VITE_API_BASE=http://localhost:8000 npm run dev
```

Set both `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` before starting the API to bootstrap the first administrator. Use a unique password of at least 12 characters. Never commit secrets.

## Tests

```bash
cd backend
DATABASE_URL=sqlite:///./test.db JWT_SECRET=test-only-secret python -m pytest -q
```

Backend test suite: **10 tests passing** in the local validation environment. The frontend TypeScript files pass syntax transpilation checks. A full Vite build still needs npm registry access.

## API routes

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create a viewer account |
| POST | `/api/auth/login` | Obtain a JWT |
| GET / POST | `/api/work-items` | List / create work items |
| GET / POST | `/api/agent/proposals` | List / draft triage proposals |
| POST | `/api/agent/proposals/{id}/decision` | Admin approve / reject |
| GET | `/healthz` | Health check |
| GET | `/metrics` | Prometheus metrics |

## Deployment

A Render Blueprint is defined in [render.yaml](render.yaml), with a React/Vite static site, FastAPI Docker service, and PostgreSQL database. See [DEPLOY_TO_RENDER.md](DEPLOY_TO_RENDER.md).

The Blueprint is configured for a demo deployment. Review Render's current Free-plan limits and the proposed resources before applying. Do not use this setup for real operational workloads.

## Security and limitations

This is a learning/portfolio prototype, not a production operations platform. Before real operational use, add database migrations, refresh-token rotation/revocation, rate limiting, private metrics access, audit retention controls, dependency and container scanning, backup/restore procedures, threat modelling, and a security review. LLM output is only advisory and must never be trusted to execute commands.

## Current validation

- Backend automated tests: 10 passed.
- Frontend source: syntax/transpilation check passed.
- Frontend production bundle: not yet verified because the build environment cannot resolve the npm registry.
- GitHub publication: public repository created and source files committed.
- Cloud deployment: pending Render workspace selection and Blueprint review/approval.
