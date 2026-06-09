from decimal import Decimal
from typing import Any

from app.models import Inquiry, Property


def number(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    return value


def property_dict(property_: Property) -> dict[str, Any]:
    images = [image.url for image in property_.images]
    return {
        "id": property_.id,
        "title": property_.title,
        "description": property_.description,
        "price": number(property_.price),
        "propertyType": property_.property_type,
        "listingType": property_.listing_type,
        "areaSqft": property_.area_sqft,
        "bedrooms": property_.bedrooms,
        "bathrooms": property_.bathrooms,
        "parkingSpaces": property_.parking_spaces,
        "yearBuilt": property_.year_built,
        "addressLine1": property_.address_line1,
        "city": property_.city,
        "state": property_.state,
        "zipCode": property_.zip_code,
        "latitude": number(property_.latitude),
        "longitude": number(property_.longitude),
        "featured": property_.featured,
        "images": images,
        "imageUrl": images[0] if images else None,
        "createdAt": property_.created_at.isoformat(),
        "updatedAt": property_.updated_at.isoformat() if property_.updated_at else None,
    }


def inquiry_dict(inquiry: Inquiry) -> dict[str, Any]:
    return {
        "id": inquiry.id,
        "propertyId": inquiry.property_id,
        "propertyTitle": inquiry.property.title if inquiry.property else None,
        "name": inquiry.name,
        "email": inquiry.email,
        "phone": inquiry.phone,
        "message": inquiry.message,
        "status": inquiry.status,
        "createdAt": inquiry.created_at.isoformat(),
    }
