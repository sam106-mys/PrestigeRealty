from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user
from app.models import User
from app.services import admin_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/dashboard")
def dashboard(_: User = Depends(admin_user), db: Session = Depends(get_db)) -> dict[str, Any]:
    return admin_service.dashboard(db)
