from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import items

# Create database tables on startup (for learning; use migrations in production)
Base.metadata.create_all(bind=engine)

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
app.include_router(items.router)


@app.get("/")
def read_root():
    return {"message": "It works"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
