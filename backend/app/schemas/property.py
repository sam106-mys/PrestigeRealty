from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class PropertyRequest(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    description: str | None = Field(default=None, max_length=5000)
    price: Decimal = Field(gt=0)
    property_type: Literal["HOUSE", "CONDO", "TOWNHOUSE", "APARTMENT", "LAND", "COMMERCIAL"] = Field(default="HOUSE", alias="propertyType")
    listing_type: Literal["SALE", "RENT"] = Field(default="SALE", alias="listingType")
    area_sqft: int | None = Field(default=None, ge=0, alias="areaSqft")
    bedrooms: int | None = Field(default=None, ge=0)
    bathrooms: int | None = Field(default=None, ge=0)
    parking_spaces: int | None = Field(default=None, ge=0, alias="parkingSpaces")
    year_built: int | None = Field(default=None, ge=1800, le=2200, alias="yearBuilt")
    address_line1: str = Field(min_length=1, max_length=255, alias="addressLine1")
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=1, max_length=120)
    zip_code: str | None = Field(default=None, max_length=30, alias="zipCode")
    latitude: Decimal | None = Field(default=None, ge=-90, le=90)
    longitude: Decimal | None = Field(default=None, ge=-180, le=180)
    featured: bool = False

    @model_validator(mode="after")
    def validate_price_for_rent(self):
        if self.listing_type == "RENT" and self.price > Decimal("1000000"):
            raise ValueError("Rent listings must use a monthly price")
        return self
