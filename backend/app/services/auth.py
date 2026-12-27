from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from backend.app.core.exceptions import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
)

from backend.app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

from backend.app.models.user import User
from backend.app.repositories.user import UserRepository
from backend.app.schemas.auth import UserRegister, UserLogin


DUMMY_PASSWORD_HASH = hash_password("dummy-password-not-a-user")


class AuthService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repository = UserRepository(db)

    async def register(self, data: UserRegister) -> User:

        existing_user = await self.user_repository.get_by_email(
            data.email
        )

        if existing_user:
            raise EmailAlreadyExistsError()

        hashed_password = await run_in_threadpool(
            hash_password,
            data.password.get_secret_value()
        )

        try:
            user = await self.user_repository.create(
                email=data.email,
                full_name=data.full_name,
                password_hash=hashed_password
            )

            await self.db.commit()

            return user

        except IntegrityError as exc:
            await self.db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise EmailAlreadyExistsError() from exc

            raise

    async def login(self, data: UserLogin) -> str:

        user = await self.user_repository.get_by_email(
            data.email
        )

        stored_hash = (
            user.password_hash
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        valid_password = await run_in_threadpool(
            verify_password,
            data.password.get_secret_value(),
            stored_hash
        )

        if not user or not valid_password or not user.is_active:
            raise InvalidCredentialsError()

        return create_access_token(user.id)