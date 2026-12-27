from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import User


class UserRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(
        self,
        user_id: UUID
    ) -> User | None:

        return await self.db.get(User, user_id)

    async def get_by_email(
        self,
        email: str
    ) -> User | None:

        query = select(User).where(
            User.email == email
        )

        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def create(
        self,
        email: str,
        full_name: str,
        password_hash: str
    ) -> User:

        user = User(
            email=email,
            full_name=full_name,
            password_hash=password_hash
        )

        self.db.add(user)

        await self.db.flush()

        await self.db.refresh(user)

        return user