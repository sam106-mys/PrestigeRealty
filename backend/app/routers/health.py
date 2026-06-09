from fastapi import APIRouter

router = APIRouter()


@router.get("/actuator/health")
@router.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "UP"}
