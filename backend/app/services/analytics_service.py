import logging
from datetime import datetime

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def record_property_view(db: Session, property_id: int) -> None:
    inspector = inspect(db.bind)
    columns = {column["name"] for column in inspector.get_columns("analytics_events")}
    now = datetime.utcnow()

    values = {}
    if "event_type" in columns:
        values["event_type"] = "property_view"
    if "type" in columns:
        values["type"] = "property_view"
    if "property_id" in columns:
        values["property_id"] = property_id
    if "created_at" in columns:
        values["created_at"] = now
    if "occurred_at" in columns:
        values["occurred_at"] = now

    if not values:
        return

    try:
        column_names = ", ".join(values)
        placeholders = ", ".join(f":{key}" for key in values)
        db.execute(text(f"INSERT INTO analytics_events ({column_names}) VALUES ({placeholders})"), values)
        db.commit()
    except SQLAlchemyError:
        logger.exception("Failed to record property view for property_id=%s", property_id)
        db.rollback()
