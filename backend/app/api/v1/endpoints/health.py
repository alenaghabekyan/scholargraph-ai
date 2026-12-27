from fastapi import APIRouter
from backend.app.schemas.health import HealthResponse
from backend.app.core.config import get_settings

router = APIRouter(tags=["Health"])
settings = get_settings()




@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        service=settings.app_name,
        version=settings.app_version,
    )