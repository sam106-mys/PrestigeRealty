# PrestigeRealty

Full-stack real estate listings manager with a Python FastAPI backend, React 18 frontend, JWT auth, admin property management, inquiries, analytics, saved properties, local image uploads, Docker, MySQL, and nginx reverse proxy.

## Local Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

By default the backend uses `backend/realestate_local.db` SQLite. To use MySQL, set:

```powershell
$env:DATABASE_URL="mysql+pymysql://realestate:realestate123@localhost:3306/realestate_db"
```

## Local Frontend

```powershell
cd frontend
npm install
npm start
```

Open `http://localhost:3000`.

Default admin login:

```text
admin@realestate.com / Admin@1234
```

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Backend health:

```bash
curl http://localhost/actuator/health
```

Frontend:

```text
http://localhost
```
