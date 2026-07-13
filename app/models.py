from sqlalchemy import Column, Integer, String

from app.database import Base


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    # unique is enforced by the database, not just by the register route, so a
    # race between two simultaneous signups cannot create a duplicate account.
    email = Column(String, unique=True, nullable=False, index=True)
    # Only ever the bcrypt hash. The plaintext password is never stored.
    hashed_password = Column(String, nullable=False)
