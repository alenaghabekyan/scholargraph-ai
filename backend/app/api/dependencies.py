from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from sqlalchemy.ext.asyncio import AsyncSession
from jwt import InvalidTokenError

from backend.app.core.security import decode_access_token
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.repositories.user import UserRepository


bearer_scheme = HTTPBearer(auto_error=False)


def authentication_error() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db)
) -> User:

    if credentials is None:
        raise authentication_error()

    try:
        user_id = decode_access_token(
            credentials.credentials
        )

    except InvalidTokenError:
        raise authentication_error()

    repository = UserRepository(db)

    user = await repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise authentication_error()

    return user