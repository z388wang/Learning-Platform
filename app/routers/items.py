from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import require_user
from app.database import get_db

# Attached to the router, not to each route, so a route added later is protected
# by default rather than by remembering to. "/" and "/health" stay public so CI
# and uptime checks can reach them without a credential.
router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(require_user)],
)


# Paths are "" rather than "/" so the full route is "/items", not "/items/".
# Lambda function URLs strip a trailing slash, so a route ending in one can
# never be matched: FastAPI redirects to add the slash and the URL strips it
# again, which loops forever.
@router.post("", response_model=schemas.ItemRead)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    db_item = models.Item(name=item.name, description=item.description)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.get("", response_model=list[schemas.ItemRead])
def list_items(db: Session = Depends(get_db)):
    return db.query(models.Item).all()


@router.get("/{item_id}", response_model=schemas.ItemRead)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return {"deleted": item_id}
