from fastapi import APIRouter,Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.session import get_db
from backend.app.schemas.health import HealthResponse
from backend.app.core.config import get_settings
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
router = APIRouter(tags=["Health"])
settings = get_settings()




@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        service=settings.app_name,
        version=settings.app_version,
    )

@router.get("/ready")
async def readiness(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("SELECT 1"))

        if result.scalar() == 1:
            return {
                "status": "ready",
                "database": "connected"
            }

        raise HTTPException(
            status_code=503,
            detail="Unexpected database response"
        )

    except (SQLAlchemyError, OSError):
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )