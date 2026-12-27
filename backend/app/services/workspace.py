from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.exceptions import (
    WorkspaceNotFoundError,
    WorkspacePermissionError,
    WorkspaceMemberConflictError,
    WorkspaceMemberNotFoundError,
)

from backend.app.models.workspace import Workspace
from backend.app.models.workspace_member import WorkspaceMember

from backend.app.repositories.workspace import WorkspaceRepository
from backend.app.repositories.user import UserRepository

from backend.app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceMemberCreate,
)


class WorkspaceService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = WorkspaceRepository(db)
        self.user_repository = UserRepository(db)

    async def create_workspace(
        self,
        data: WorkspaceCreate,
        user_id: UUID
    ) -> Workspace:

        workspace = await self.repository.create(
            name=data.name,
            description=data.description,
            owner_id=user_id
        )

        await self.db.commit()

        return workspace

    async def list_workspaces(
        self,
        user_id: UUID
    ) -> list[Workspace]:

        return await self.repository.list_for_user(user_id)

    async def require_access(
        self,
        workspace_id: UUID,
        user_id: UUID,
        allowed_roles: tuple[str, ...] = (
            "owner", "editor", "viewer"
        )
    ) -> Workspace:

        workspace = await self.repository.get_by_id(
            workspace_id
        )

        if workspace is None:
            raise WorkspaceNotFoundError()

        if workspace.owner_id == user_id:
            role = "owner"

        else:
            member = await self.repository.get_member(
                workspace_id,
                user_id
            )

            if member is None:
                raise WorkspaceNotFoundError()

            role = member.role

        if role not in allowed_roles:
            raise WorkspacePermissionError()

        return workspace

    async def add_member(
        self,
        workspace_id: UUID,
        actor_id: UUID,
        data: WorkspaceMemberCreate
    ) -> WorkspaceMember:

        workspace = await self.require_access(
            workspace_id,
            actor_id,
            allowed_roles=("owner",)
        )

        if workspace.owner_id == data.user_id:
            raise WorkspaceMemberConflictError()

        target_user = await self.user_repository.get_by_id(
            data.user_id
        )

        if target_user is None or not target_user.is_active:
            raise WorkspaceMemberNotFoundError()

        existing_member = await self.repository.get_member(
            workspace_id,
            data.user_id
        )

        if existing_member:
            raise WorkspaceMemberConflictError()

        try:
            member = await self.repository.add_member(
                workspace_id=workspace_id,
                user_id=data.user_id,
                role=data.role
            )

            await self.db.commit()

            return member

        except IntegrityError as exc:
            await self.db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise WorkspaceMemberConflictError() from exc

            raise

    async def remove_member(
        self,
        workspace_id: UUID,
        actor_id: UUID,
        target_user_id: UUID
    ) -> None:

        await self.require_access(
            workspace_id,
            actor_id,
            allowed_roles=("owner",)
        )

        member = await self.repository.get_member(
            workspace_id,
            target_user_id
        )

        if member is None:
            raise WorkspaceMemberNotFoundError()

        await self.repository.remove_member(member)

        await self.db.commit()