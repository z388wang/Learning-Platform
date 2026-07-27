import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Loads a local .env when present; on Lambda it is a no-op and the environment
# variables come from the function's configuration instead.
load_dotenv()

# Reads the database URL from an environment variable.
# Falls back to a local SQLite file so the app runs with zero setup.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./local.db")

# SQLite needs a special flag; PostgreSQL does not.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# Lambda freezes a container between invocations, which can leave a pooled
# connection dead on the server's side without us noticing. pre_ping tests a
# connection before handing it out and quietly replaces it if it's stale;
# recycle caps how long any one connection is kept.
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Dependency that gives each request its own database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
