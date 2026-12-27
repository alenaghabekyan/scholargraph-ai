from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.dependencies import get_current_user
from backend.app.db.session import get_db
from backend.app.models.user import User

from backend.app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceResponse,
    WorkspaceMemberCreate,
    WorkspaceMemberResponse,
)

from backend.app.services.workspace import WorkspaceService

from backend.app.core.exceptions import (
    WorkspaceError,
    WorkspaceNotFoundError,
    WorkspacePermissionError,
    WorkspaceMemberConflictError,
    WorkspaceMemberNotFoundError,
)


router = APIRouter(
    prefix="/workspaces",
    tags=["Workspaces"]
)


def to_http_error(exc: WorkspaceError) -> HTTPException:

    if isinstance(exc, WorkspaceNotFoundError):
        return HTTPException(
            status_code=404,
            detail="Workspace not found"
        )

    if isinstance(exc, WorkspacePermissionError):
        return HTTPException(
            status_code=403,
            detail="Insufficient permissions"
        )

    if isinstance(exc, WorkspaceMemberConflictError):
        return HTTPException(
            status_code=409,
            detail="User is already associated with workspace"
        )

    if isinstance(exc, WorkspaceMemberNotFoundError):
        return HTTPException(
            status_code=404,
            detail="User or membership not found"
        )

    return HTTPException(
        status_code=500,
        detail="Internal server error"
    )


@router.post(
    "",
    response_model=WorkspaceResponse,
    status_code=201
)
async def create_workspace(
    data: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = WorkspaceService(db)

    return await service.create_workspace(
        data,
        current_user.id
    )


@router.get(
    "",
    response_model=list[WorkspaceResponse]
)
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = WorkspaceService(db)

    return await service.list_workspaces(
        current_user.id
    )


@router.get(
    "/{workspace_id}",
    response_model=WorkspaceResponse
)
async def get_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = WorkspaceService(db)

    try:
        return await service.require_access(
            workspace_id,
            current_user.id
        )

    except WorkspaceError as exc:
        raise to_http_error(exc) from exc


@router.post(
    "/{workspace_id}/members",
    response_model=WorkspaceMemberResponse,
    status_code=201
)
async def add_member(
    workspace_id: UUID,
    data: WorkspaceMemberCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = WorkspaceService(db)

    try:
        return await service.add_member(
            workspace_id,
            current_user.id,
            data
        )

    except WorkspaceError as exc:
        raise to_http_error(exc) from exc


@router.delete(
    "/{workspace_id}/members/{user_id}",
    status_code=204,
    response_class=Response
)
async def remove_member(
    workspace_id: UUID,
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = WorkspaceService(db)

    try:
        await service.remove_member(
            workspace_id,
            current_user.id,
            user_id
        )

        return Response(status_code=204)

    except WorkspaceError as exc:
        raise to_http_error(exc) from exc