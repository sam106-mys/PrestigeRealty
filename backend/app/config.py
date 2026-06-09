import os
from pathlib import Path


def build_database_url() -> str:
    url = os.getenv("DATABASE_URL") or os.getenv("DB_URL")
    if not url:
        return "sqlite:///./realestate_local.db"

    if url.startswith("jdbc:mysql://"):
        host_db = url.removeprefix("jdbc:mysql://").split("?", 1)[0]
        user = os.getenv("DB_USER", "realestate")
        password = os.getenv("DB_PASSWORD", "realestate123")
        return f"mysql+pymysql://{user}:{password}@{host_db}"

    return url


DATABASE_URL = build_database_url()
JWT_SECRET = os.getenv("JWT_SECRET", "change-this-development-secret-change-this-development-secret")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "1440"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost").split(",")
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads")).resolve()
