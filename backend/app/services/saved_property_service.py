from datetime import datetime
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Property, SavedProperty, User
from app.services.serializers import property_dict


def save_property(db: Session, user: User, property_id: int) -> dict[str, bool]:
    if not db.get(Property, property_id):
        raise HTTPException(status_code=404, detail="Property not found")
    exists = db.scalar(
        select(SavedProperty.id).where(
            SavedProperty.user_id == user.id,
            SavedProperty.property_id == property_id,
        )
    )
    if not exists:
        db.add(SavedProperty(user_id=user.id, property_id=property_id, created_at=datetime.utcnow()))
        db.commit()
    return {"saved": True}


def unsave_property(db: Session, user: User, property_id: int) -> dict[str, bool]:
    saved = db.scalar(
        select(SavedProperty).where(
            SavedProperty.user_id == user.id,
            SavedProperty.property_id == property_id,
        )
    )
    if saved:
        db.delete(saved)
        db.commit()
    return {"saved": False}


def list_saved(db: Session, user: User) -> list[dict[str, Any]]:
    rows = db.scalars(
        select(Property)
        .join(SavedProperty, SavedProperty.property_id == Property.id)
        .where(SavedProperty.user_id == user.id)
        .order_by(SavedProperty.created_at.desc())
    ).all()
    return [property_dict(row) for row in rows]
