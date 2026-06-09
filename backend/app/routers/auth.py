from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import current_user
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
def register_user(request: RegisterRequest, db: Session = Depends(get_db)) -> dict:
    return auth_service.register_user(request, db)


@router.post("/login")
def login_user(request: LoginRequest, db: Session = Depends(get_db)) -> dict:
    return auth_service.login_user(request, db)


@router.get("/me")
def get_me(user: User = Depends(current_user)) -> dict:
    return auth_service.current_user_payload(user)
