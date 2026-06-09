from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AnalyticsEvent, Inquiry, Property, User


def dashboard(db: Session) -> dict[str, Any]:
    current_month = datetime.utcnow().strftime("%Y-%m")
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    views = (
        db.scalar(
            select(func.count(AnalyticsEvent.id)).where(
                AnalyticsEvent.event_type == "property_view",
                AnalyticsEvent.created_at >= month_start,
            )
        )
        or 0
    )
    return {
        "properties": db.scalar(select(func.count(Property.id))) or 0,
        "users": db.scalar(select(func.count(User.id))) or 0,
        "newInquiries": db.scalar(select(func.count(Inquiry.id)).where(Inquiry.status == "NEW")) or 0,
        "featuredProperties": db.scalar(select(func.count(Property.id)).where(Property.featured.is_(True))) or 0,
        "monthlyStats": [{"month": current_month, "property_view": views}],
    }
