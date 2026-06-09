from decimal import Decimal
from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Property
from app.schemas.pagination import page_response
from app.schemas.property import PropertyRequest
from app.services.analytics_service import record_property_view
from app.services.image_storage_service import delete_property_uploads
from app.services.serializers import property_dict


def apply_property_request(model: Property, data: PropertyRequest) -> None:
    values = data.model_dump(by_alias=False)
    for key, value in values.items():
        setattr(model, key, value)


def list_properties(db: Session, page: int, size: int) -> dict[str, Any]:
    total = db.scalar(select(func.count(Property.id))) or 0
    rows = db.scalars(select(Property).order_by(Property.created_at.desc()).offset(page * size).limit(size)).all()
    return page_response([property_dict(row) for row in rows], page, size, total)


def search_properties(db: Session, city: str | None, min_price: Decimal | None, max_price: Decimal | None, page: int, size: int) -> dict[str, Any]:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="minPrice cannot be greater than maxPrice")

    query = select(Property)
    count_query = select(func.count(Property.id))
    conditions = []
    if city:
        conditions.append(Property.city.ilike(f"%{city.strip()}%"))
    if min_price is not None:
        conditions.append(Property.price >= min_price)
    if max_price is not None:
        conditions.append(Property.price <= max_price)
    for condition in conditions:
        query = query.where(condition)
        count_query = count_query.where(condition)
    total = db.scalar(count_query) or 0
    rows = db.scalars(query.order_by(Property.created_at.desc()).offset(page * size).limit(size)).all()
    return page_response([property_dict(row) for row in rows], page, size, total)


def get_property(db: Session, property_id: int) -> dict[str, Any]:
    property_ = db.get(Property, property_id)
    if not property_:
        raise HTTPException(status_code=404, detail="Property not found")
    record_property_view(db, property_id)
    db.refresh(property_)
    return property_dict(property_)


def create_property(db: Session, request: PropertyRequest) -> dict[str, Any]:
    property_ = Property()
    apply_property_request(property_, request)
    db.add(property_)
    db.commit()
    db.refresh(property_)
    return property_dict(property_)


def update_property(db: Session, property_id: int, request: PropertyRequest) -> dict[str, Any]:
    property_ = db.get(Property, property_id)
    if not property_:
        raise HTTPException(status_code=404, detail="Property not found")
    apply_property_request(property_, request)
    db.commit()
    db.refresh(property_)
    return property_dict(property_)


def delete_property(db: Session, property_id: int) -> dict[str, bool]:
    property_ = db.get(Property, property_id)
    if not property_:
        raise HTTPException(status_code=404, detail="Property not found")
    db.delete(property_)
    db.commit()
    delete_property_uploads(property_id)
    return {"deleted": True}
