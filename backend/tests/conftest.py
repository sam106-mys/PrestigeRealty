import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_realestate.db"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-tests"
os.environ["UPLOAD_DIR"] = str(Path("test_uploads").resolve())

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.seed import ensure_seed_data


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        ensure_seed_data(db)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def admin_headers(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@realestate.com", "password": "Admin@1234"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


@pytest.fixture()
def property_payload():
    return {
        "title": "Test Townhome",
        "description": "A clean test listing.",
        "price": 515000,
        "propertyType": "HOUSE",
        "listingType": "SALE",
        "areaSqft": 1800,
        "bedrooms": 3,
        "bathrooms": 2,
        "parkingSpaces": 1,
        "yearBuilt": 2019,
        "addressLine1": "10 Test Lane",
        "city": "Austin",
        "state": "TX",
        "zipCode": "78702",
        "latitude": 30.25,
        "longitude": -97.75,
        "featured": False,
    }
