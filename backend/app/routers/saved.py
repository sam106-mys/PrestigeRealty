from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import current_user
from app.models import User
from app.services import saved_property_service

router = APIRouter(prefix="/api/saved", tags=["saved"])


@router.post("/{property_id}")
def save_property(property_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict[str, bool]:
    return saved_property_service.save_property(db, user, property_id)


@router.delete("/{property_id}")
def unsave_property(property_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict[str, bool]:
    return saved_property_service.unsave_property(db, user, property_id)


@router.get("")
def list_saved(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    return saved_property_service.list_saved(db, user)
