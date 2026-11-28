# Publish and validate

This repository was created under the GitHub account `PRINCEKUMAR06`. The project source should be present in the repository before deployment. Keep `.env`, real API keys and bootstrap credentials out of Git.

The GitHub Actions workflow in `.github/workflows/ci.yml` runs the backend test suite and the React/Vite production build on pushes and pull requests.

Local commands:

```bash
cd backend
DATABASE_URL=sqlite:///./ci_test.db JWT_SECRET=ci-only-secret python -m pytest -q
cd ../frontend
npm install
npm run build
```

After a successful push, open the repository's Actions tab and confirm that both jobs pass. Only describe the frontend as built after the Vite build job succeeds.
