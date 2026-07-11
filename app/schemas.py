from pydantic import BaseModel


# What the client sends when creating an item
class ItemCreate(BaseModel):
    name: str
    description: str | None = None


# What the API sends back
class ItemRead(BaseModel):
    id: int
    name: str
    description: str | None = None

    class Config:
        from_attributes = True
