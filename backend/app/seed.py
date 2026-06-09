from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Property, User
from app.security.passwords import hash_password


def ensure_seed_data(db: Session) -> None:
    admin = db.scalar(select(User).where(User.email == "admin@realestate.com"))
    if not admin:
        db.add(User(name="Admin", email="admin@realestate.com", password_hash=hash_password("Admin@1234"), role="ADMIN"))

    has_properties = db.scalar(select(func.count(Property.id))) or 0
    if has_properties == 0:
        db.add_all(
            [
                Property(
                    title="Lakeview Family Villa",
                    description="Bright villa with open living spaces, garden views, and a quiet residential setting.",
                    price=Decimal("875000"),
                    property_type="HOUSE",
                    listing_type="SALE",
                    area_sqft=3250,
                    bedrooms=4,
                    bathrooms=3,
                    parking_spaces=2,
                    address_line1="48 Lakeview Drive",
                    city="Austin",
                    state="TX",
                    zip_code="78701",
                    latitude=Decimal("30.2672000"),
                    longitude=Decimal("-97.7431000"),
                    featured=True,
                ),
                Property(
                    title="Downtown Modern Condo",
                    description="Low-maintenance condo close to offices, restaurants, and transit.",
                    price=Decimal("420000"),
                    property_type="CONDO",
                    listing_type="SALE",
                    area_sqft=1180,
                    bedrooms=2,
                    bathrooms=2,
                    parking_spaces=1,
                    address_line1="120 Market Street",
                    city="Dallas",
                    state="TX",
                    zip_code="75201",
                    latitude=Decimal("32.7767000"),
                    longitude=Decimal("-96.7970000"),
                    featured=False,
                ),
            ]
        )
    db.commit()
