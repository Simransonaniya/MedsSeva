from fastapi import APIRouter

from app.db.mongodb import ping_mongo
from app.schemas.common import DBHealthResponse, HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok", service="healthcare-chatbot")


@router.get("/health/db", response_model=DBHealthResponse)
async def db_health_check() -> DBHealthResponse:
    connected = await ping_mongo()
    return DBHealthResponse(
        status="ok" if connected else "unavailable",
        database="mongodb",
        connected=connected,
    )
