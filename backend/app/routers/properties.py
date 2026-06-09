from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user
from app.models import User
from app.schemas.property import PropertyRequest
from app.services import image_storage_service, property_service

router = APIRouter(prefix="/api/properties", tags=["properties"])


@router.get("")
def list_properties(
    page: int = Query(0, ge=0),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return property_service.list_properties(db, page, size)


@router.get("/search")
def search_properties(
    city: str | None = Query(default=None, max_length=120),
    minPrice: Decimal | None = Query(default=None, ge=0),
    maxPrice: Decimal | None = Query(default=None, ge=0),
    page: int = Query(0, ge=0),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return property_service.search_properties(db, city, minPrice, maxPrice, page, size)


@router.get("/{property_id}")
def get_property(property_id: int, db: Session = Depends(get_db)) -> dict[str, Any]:
    return property_service.get_property(db, property_id)


@router.post("")
def create_property(
    request: PropertyRequest,
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return property_service.create_property(db, request)


@router.put("/{property_id}")
def update_property(
    property_id: int,
    request: PropertyRequest,
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return property_service.update_property(db, property_id, request)


@router.delete("/{property_id}")
def delete_property(property_id: int, _: User = Depends(admin_user), db: Session = Depends(get_db)) -> dict[str, bool]:
    return property_service.delete_property(db, property_id)


@router.post("/{property_id}/images")
def upload_property_image(
    property_id: int,
    file: UploadFile = File(...),
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return image_storage_service.upload_property_image(db, property_id, file)


@router.delete("/{property_id}/images/{image_id}")
def delete_property_image(
    property_id: int,
    image_id: int,
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    return image_storage_service.delete_property_image(db, property_id, image_id)
