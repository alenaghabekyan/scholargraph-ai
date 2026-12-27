import asyncio
from uuid import uuid4

from sqlalchemy import select

from backend.app.db.session import AsyncSessionLocal, engine
from backend.app.models.user import User


async def main():
    try:
        async with AsyncSessionLocal() as session:

            # CREATE
            user = User(
                email=f"test-{uuid4()}@example.com",
                full_name="Test User",
                password_hash="test_hash_not_for_auth"
            )

            session.add(user)
            await session.flush()

            print("Created:", user.id)

            # READ
            query = select(User).where(User.id == user.id)

            result = await session.execute(query)
            found_user = result.scalar_one()

            print("Found:", found_user.email)

            # UPDATE
            found_user.full_name = "Updated Test User"
            await session.flush()

            print("Updated:", found_user.full_name)

            # DELETE
            await session.delete(found_user)
            await session.flush()

            print("Deleted successfully")

            # Do not persist test changes
            await session.rollback()

            print("CRUD test completed")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())