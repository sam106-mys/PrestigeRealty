from typing import Literal

from pydantic import BaseModel, EmailStr, Field


InquiryStatus = Literal["NEW", "READ", "REPLIED", "CLOSED"]


class InquiryRequest(BaseModel):
    property_id: int = Field(gt=0, alias="propertyId")
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=50)
    message: str = Field(min_length=1, max_length=5000)
