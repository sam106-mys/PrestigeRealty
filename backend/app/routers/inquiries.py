from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user, current_user
from app.models import User
from app.schemas.inquiry import InquiryRequest, InquiryStatus
from app.services import inquiry_service

router = APIRouter(prefix="/api/inquiries", tags=["inquiries"])


@router.post("")
def create_inquiry(
    request: InquiryRequest,
    _: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return inquiry_service.create_inquiry(db, request)


@router.get("")
def list_inquiries(
    page: int = Query(0, ge=0),
    size: int = Query(10, ge=1, le=100),
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return inquiry_service.list_inquiries(db, page, size)


@router.put("/{inquiry_id}/status")
def update_inquiry_status(
    inquiry_id: int,
    status: InquiryStatus,
    _: User = Depends(admin_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return inquiry_service.update_inquiry_status(db, inquiry_id, status)
