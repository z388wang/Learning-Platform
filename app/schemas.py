from pydantic import BaseModel, ConfigDict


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
