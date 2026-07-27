# My API

A monorepo with a FastAPI backend and a Next.js frontend.

## Structure

```
backend/     FastAPI service, deployed to AWS Lambda
  app/         entry point, models, schemas, routers, auth
  alembic/     database migrations
  tests/       pytest suite
frontend/    Next.js app — React, Tailwind, TypeScript (App Router)
  app/         routes: / (project hub), /games (the game)
  components/  atomic design — atoms/ (shadcn/ui), molecules/, organisms/
  lib/         data + helpers
```

## Backend

From `backend/` (Windows PowerShell):

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:

- http://127.0.0.1:8000 — root
- http://127.0.0.1:8000/docs — interactive API docs
- http://127.0.0.1:8000/health — health check

By default the app uses a local SQLite file (`backend/local.db`), so it runs with
no database setup. To use PostgreSQL instead, set `DATABASE_URL` (see
`backend/.env.example`).

### Endpoints

| Method | Path           | Auth | What it does           |
|--------|----------------|------|------------------------|
| GET    | /              | —    | hello message          |
| GET    | /health        | —    | health check           |
| POST   | /auth/register | —    | create a user account  |
| POST   | /auth/login    | —    | log in, returns a JWT  |
| GET    | /auth/me       | ✓    | the current user       |
| POST   | /items         | —    | create an item         |
| GET    | /items         | —    | list items             |
| GET    | /items/{id}    | —    | get one item           |
| DELETE | /items/{id}    | —    | delete an item         |

The JWT auth system (register → login → `Authorization: Bearer <token>`) still
backs `/auth/me`, but the `/items` endpoints are currently **open** — no token
required.

## Frontend

Live on GitHub Pages: **https://z388wang.github.io/Learning-Platform/**

A pure-frontend app (no backend calls). From `frontend/`:

```powershell
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000:

- **/** — project hub listing the available projects
- **/games** — 看图猜成语, a five-level "guess the four-character idiom from an
  image" game

Components follow atomic design: `components/atoms/` (shadcn/ui primitives),
`components/molecules/`, and `components/organisms/` (e.g. the game and the
project grid).

## Deployment

- **Backend** — AWS Lambda Function URL:
  **https://n554irou7eocwuqzwupy664i6a0rbkvr.lambda-url.us-east-1.on.aws**
  (try `/docs` or `/health`). A push to `master` touching `backend/**` runs
  `.github/workflows/deploy.yml` (test → migrate → deploy to Lambda).
- **Frontend** — GitHub Pages:
  **https://z388wang.github.io/Learning-Platform/**. A push touching `frontend/**`
  runs `.github/workflows/deploy-pages.yml`, a static export served under the
  `/Learning-Platform` base path.
