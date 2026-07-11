from dotenv import load_dotenv
load_dotenv()
import os


from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Reads the database URL from an environment variable.
# Falls back to a local SQLite file so the app runs with zero setup.
# Later, point this at your local PostgreSQL, then at RDS in production.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./local.db")

# SQLite needs a special flag; PostgreSQL does not.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Dependency that gives each request its own database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
