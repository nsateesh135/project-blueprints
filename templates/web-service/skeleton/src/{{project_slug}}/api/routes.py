import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..db import get_session
from ..models import Item
from ..schemas import ItemIn, ItemOut
from ..settings import get_settings

router = APIRouter()
DB = Annotated[Session, Depends(get_session)]


def require_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    """Minimal auth slot. Replace with IAP / OAuth / JWT as needed."""
    expected = get_settings().api_key
    if expected and not (x_api_key and secrets.compare_digest(x_api_key, expected)):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid API key")


Auth = Annotated[None, Depends(require_api_key)]


@router.get("/health", tags=["ops"])
def health() -> dict:
    return {"status": "ok"}


@router.get("/ready", tags=["ops"])
def ready(db: DB) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.get("/items", response_model=list[ItemOut], tags=["items"])
def list_items(db: DB, _: Auth) -> list[Item]:
    return list(db.scalars(select(Item).order_by(Item.id)))


@router.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED, tags=["items"])
def create_item(body: ItemIn, db: DB, _: Auth) -> Item:
    item = Item(**body.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/items/{item_id}", response_model=ItemOut, tags=["items"])
def get_item(item_id: int, db: DB, _: Auth) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "item not found")
    return item
