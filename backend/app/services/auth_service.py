from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.security.jwt import auth_payload
from app.security.passwords import hash_password, verify_password


def register_user(request: RegisterRequest, db: Session) -> dict:
    email = str(request.email).lower()
    exists = db.scalar(select(User).where(User.email == email))
    if exists:
        raise HTTPException(status_code=409, detail="Email is already registered")
    user = User(name=request.name.strip(), email=email, password_hash=hash_password(request.password), role="USER", active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return auth_payload(user)


def login_user(request: LoginRequest, db: Session) -> dict:
    user = db.scalar(select(User).where(User.email == str(request.email).lower()))
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.active:
        raise HTTPException(status_code=403, detail="Account is disabled")
    return auth_payload(user)


def current_user_payload(user: User) -> dict:
    return {
        "userId": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }
