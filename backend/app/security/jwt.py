from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt

from app.config import ACCESS_TOKEN_MINUTES, JWT_ALGORITHM, JWT_SECRET
from app.models import User


def create_token(user: User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_MINUTES)
    payload = {"sub": user.email, "role": user.role, "user_id": user.id, "exp": expires}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def auth_payload(user: User) -> dict[str, Any]:
    return {
        "token": create_token(user),
        "userId": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }
