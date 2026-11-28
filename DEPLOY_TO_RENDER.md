# Deploy the full stack to Render

The repository includes `render.yaml`, defining a React/Vite static site, a FastAPI Docker web service, and a managed PostgreSQL database. The frontend API base URL and backend CORS origin use Render service references.

## Before deployment

- Connect this GitHub repository to Render.
- Review the Blueprint resources and pricing in your Render workspace before applying.
- The Blueprint requests Free plans and uses Singapore for the API and database.
- Treat this as a portfolio demo, not production hosting. Check the Render dashboard for current free-plan limits, spin-down behavior and database retention.
- The LLM integration has a deterministic fallback. No external model API key is needed for the base demo.

## Blueprint services

1. `enterprise-operations-api`: Docker-based FastAPI web service, health check at `/healthz`.
2. `enterprise-operations-frontend`: React/Vite static site. Build runs from the `frontend` root and publishes `dist`. A fallback rewrite serves `index.html`.
3. `enterprise-operations-db`: PostgreSQL database.

## Required secrets

At the first Blueprint sync, set `BOOTSTRAP_ADMIN_EMAIL` and a unique `BOOTSTRAP_ADMIN_PASSWORD` (at least 12 characters) as Render environment secrets. Do not place these values in Git or share them in chat. The API creates or reconciles the first admin during startup. Public self-registration assigns only the `viewer` role.

After provisioning, open the frontend service URL and sign in with the credentials you configured. Verify that `https://<api-host>/healthz` returns `{"status":"ok"}` and `https://<api-host>/docs` loads.

## Security boundary

This is a learning/portfolio prototype. It does not execute infrastructure actions. AI triage is advisory, and admin approval only records a decision. Complete the security and reliability hardening described in the README before considering real operational use.
