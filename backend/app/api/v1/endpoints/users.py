from fastapi import APIRouter, Depends

from backend.app.api.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.schemas.auth import UserResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user