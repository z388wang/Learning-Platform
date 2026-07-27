from pydantic import BaseModel, ConfigDict, EmailStr, Field


# What the client sends when creating an item
class ItemCreate(BaseModel):
    name: str
    description: str | None = None


# What the API sends back
class ItemRead(BaseModel):
    # from_attributes lets Pydantic read the SQLAlchemy row objects the routes
    # return. The class-based Config this replaces is deprecated in Pydantic v2.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None


class UserCreate(BaseModel):
    email: EmailStr
    # bcrypt silently ignores anything past 72 bytes, which would make two
    # different long passwords interchangeable. Reject them instead.
    password: str = Field(min_length=8, max_length=72)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    # Note there is no password field here: the hash must never leave the server.


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
