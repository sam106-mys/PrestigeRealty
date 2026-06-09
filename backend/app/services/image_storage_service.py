import shutil
import uuid
from pathlib import Path
from typing import Any

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import UPLOAD_DIR
from app.models import Property, PropertyImage
from app.services.serializers import property_dict

ALLOWED_IMAGE_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def _upload_path_from_url(url: str) -> Path | None:
    if not url.startswith("/uploads/"):
        return None
    return UPLOAD_DIR / url.removeprefix("/uploads/")


def _delete_image_file(url: str) -> None:
    path = _upload_path_from_url(url)
    if path and path.exists():
        path.unlink()


def delete_property_uploads(property_id: int) -> None:
    directory = UPLOAD_DIR / "properties" / str(property_id)
    if directory.exists():
        shutil.rmtree(directory)


def upload_property_image(db: Session, property_id: int, file: UploadFile) -> dict[str, Any]:
    property_ = db.get(Property, property_id)
    if not property_:
        raise HTTPException(status_code=404, detail="Property not found")
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are allowed")

    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=400, detail="Image must be 10 MB or smaller")

    suffix = Path(file.filename or "").suffix.lower() or ALLOWED_IMAGE_TYPES[file.content_type]
    directory = UPLOAD_DIR / "properties" / str(property_id)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4()}{suffix}"
    destination = directory / filename
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    image = PropertyImage(property_id=property_id, url=f"/uploads/properties/{property_id}/{filename}")
    db.add(image)
    db.commit()
    db.refresh(property_)
    return property_dict(property_)


def delete_property_image(db: Session, property_id: int, image_id: int) -> dict[str, bool]:
    image = db.get(PropertyImage, image_id)
    if not image or image.property_id != property_id:
        raise HTTPException(status_code=404, detail="Image not found")
    _delete_image_file(image.url)
    db.delete(image)
    db.commit()
    return {"deleted": True}
