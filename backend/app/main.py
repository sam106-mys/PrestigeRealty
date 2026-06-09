from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import CORS_ORIGINS, UPLOAD_DIR
from app.database import Base, SessionLocal, engine, ensure_schema_compatibility
from app.exceptions import register_exception_handlers
from app.models import AnalyticsEvent, Inquiry, Property, PropertyImage, SavedProperty, User
from app.routers import admin, auth, health, inquiries, properties, saved
from app.seed import ensure_seed_data


def create_app() -> FastAPI:
    app = FastAPI(title="PrestigeRealty API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

    register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(properties.router)
    app.include_router(saved.router)
    app.include_router(inquiries.router)
    app.include_router(admin.router)
    return app


app = create_app()


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_schema_compatibility()
    with SessionLocal() as db:
        ensure_seed_data(db)
