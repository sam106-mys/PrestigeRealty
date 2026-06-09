from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Inquiry, Property
from app.schemas.inquiry import InquiryRequest, InquiryStatus
from app.schemas.pagination import page_response
from app.services.serializers import inquiry_dict


def create_inquiry(db: Session, request: InquiryRequest) -> dict[str, Any]:
    if not db.get(Property, request.property_id):
        raise HTTPException(status_code=404, detail="Property not found")
    inquiry = Inquiry(
        property_id=request.property_id,
        name=request.name.strip(),
        email=str(request.email).lower(),
        phone=request.phone,
        message=request.message.strip(),
        status="NEW",
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return inquiry_dict(inquiry)


def list_inquiries(db: Session, page: int, size: int) -> dict[str, Any]:
    total = db.scalar(select(func.count(Inquiry.id))) or 0
    rows = db.scalars(select(Inquiry).order_by(Inquiry.created_at.desc()).offset(page * size).limit(size)).all()
    return page_response([inquiry_dict(row) for row in rows], page, size, total)


def update_inquiry_status(db: Session, inquiry_id: int, status: InquiryStatus) -> dict[str, Any]:
    inquiry = db.get(Inquiry, inquiry_id)
    if not inquiry:
        raise HTTPException(status_code=404, detail="Inquiry not found")
    inquiry.status = status
    db.commit()
    db.refresh(inquiry)
    return inquiry_dict(inquiry)
