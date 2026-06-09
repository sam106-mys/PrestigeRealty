import io
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

os.environ.setdefault("UPLOAD_DIR", str(Path("test_uploads").resolve()))

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal, ensure_sqlite_compatibility
from app.models import User
from app.services.auth_service import hash_password

ensure_sqlite_compatibility()

client = TestClient(app)

with SessionLocal() as db:
    admin = db.query(User).filter(User.email == "admin@prestigerealty.com").first()
    if not admin:
        admin = User(name="Admin", email="admin@prestigerealty.com", password_hash=hash_password("Admin123!"), role="ADMIN")
        db.add(admin)
        db.commit()

login = client.post("/api/auth/login", json={"email": "admin@prestigerealty.com", "password": "Admin123!"})
print("login", login.status_code, login.json())
token = login.json().get("token")
headers = {"Authorization": f"Bearer {token}"}

created = client.post(
    "/api/properties",
    json={
        "title": "Upload test",
        "price": 100000,
        "addressLine1": "1 Test St",
        "city": "Austin",
        "state": "TX",
    },
    headers=headers,
)
print("create", created.status_code, created.json())
property_id = created.json()["id"]

png = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
    b"\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)
upload = client.post(
    f"/api/properties/{property_id}/images",
    headers=headers,
    files={"file": ("test.png", io.BytesIO(png), "image/png")},
)
print("upload", upload.status_code, upload.json())
