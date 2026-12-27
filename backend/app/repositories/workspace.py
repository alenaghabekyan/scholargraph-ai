from uuid import UUID

from sqlalchemy import select, or_, exists
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.workspace import Workspace
from backend.app.models.workspace_member import WorkspaceMember


class WorkspaceRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        name: str,
        description: str | None,
        owner_id: UUID
    ) -> Workspace:

        workspace = Workspace(
            name=name,
            description=description,
            owner_id=owner_id
        )

        self.db.add(workspace)

        await self.db.flush()
        await self.db.refresh(workspace)

        return workspace

    async def get_by_id(
        self,
        workspace_id: UUID
    ) -> Workspace | None:

        return await self.db.get(
            Workspace,
            workspace_id
        )

    async def list_for_user(
        self,
        user_id: UUID
    ) -> list[Workspace]:

        member_exists = exists().where(
            WorkspaceMember.workspace_id == Workspace.id,
            WorkspaceMember.user_id == user_id
        )

        query = select(Workspace).where(
            or_(
                Workspace.owner_id == user_id,
                member_exists
            )
        ).order_by(Workspace.created_at.desc())

        result = await self.db.execute(query)

        return list(result.scalars().all())

    async def get_member(
        self,
        workspace_id: UUID,
        user_id: UUID
    ) -> WorkspaceMember | None:

        return await self.db.get(
            WorkspaceMember,
            (workspace_id, user_id)
        )

    async def add_member(
        self,
        workspace_id: UUID,
        user_id: UUID,
        role: str
    ) -> WorkspaceMember:

        member = WorkspaceMember(
            workspace_id=workspace_id,
            user_id=user_id,
            role=role
        )

        self.db.add(member)

        await self.db.flush()
        await self.db.refresh(member)

        return member

    async def remove_member(
        self,
        member: WorkspaceMember
    ) -> None:

        await self.db.delete(member)
        await self.db.flush()