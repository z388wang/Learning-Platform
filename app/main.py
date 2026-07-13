from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, items

# The schema is owned by Alembic ("alembic upgrade head", run from CI before
# each deploy). Creating tables from the app on startup would only ever add
# missing tables, never alter existing ones, so a new column would silently
# never reach the database.

app = FastAPI(title="My API", version="0.1.0")

# Allow a frontend to call this API. Credentials are deliberately not allowed:
# the CORS spec forbids pairing them with a wildcard origin, and this API has no
# cookies or auth to send anyway. Narrow allow_origins to real domains when one exists.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route groups
app.include_router(auth.router)
app.include_router(items.router)


@app.get("/")
def read_root():
    return {"message": "It works"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
