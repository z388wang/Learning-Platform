# My API

A small FastAPI backend with a database-backed `items` resource.

## Run locally (Windows PowerShell)

From the project folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:

- http://127.0.0.1:8000 — root, returns a hello message
- http://127.0.0.1:8000/docs — interactive API docs (try the endpoints here)
- http://127.0.0.1:8000/health — health check

By default the app uses a local SQLite file (`local.db`), so it runs with no
database setup. To use PostgreSQL instead, set the `DATABASE_URL` environment
variable (see `.env.example`).

## Structure

```
app/
  main.py        app entry point, wires everything together
  database.py    database connection + session handling
  models.py      database tables (SQLAlchemy models)
  schemas.py     request/response shapes (Pydantic)
  routers/
    items.py     the /items endpoints (create, list, get, delete)
requirements.txt dependencies
```

## Endpoints

| Method | Path          | What it does           |
|--------|---------------|------------------------|
| GET    | /             | hello message          |
| GET    | /health       | health check           |
| POST   | /items/       | create an item         |
| GET    | /items/       | list all items         |
| GET    | /items/{id}   | get one item           |
| DELETE | /items/{id}   | delete an item         |
