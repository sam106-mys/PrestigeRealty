from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True)
    title = Column(String(180), nullable=False)
    description = Column(Text)
    price = Column(Numeric(14, 2), nullable=False)
    property_type = Column(String(40), nullable=False, default="HOUSE")
    listing_type = Column(String(40), nullable=False, default="SALE")
    area_sqft = Column(Integer)
    bedrooms = Column(Integer)
    bathrooms = Column(Integer)
    parking_spaces = Column(Integer)
    year_built = Column(Integer)
    address_line1 = Column(String(255), nullable=False)
    city = Column(String(120), nullable=False, index=True)
    state = Column(String(120), nullable=False)
    zip_code = Column(String(30))
    latitude = Column(Numeric(10, 7))
    longitude = Column(Numeric(10, 7))
    featured = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    images = relationship("PropertyImage", cascade="all, delete-orphan", back_populates="property")
    inquiries = relationship("Inquiry", cascade="all, delete-orphan", back_populates="property")
