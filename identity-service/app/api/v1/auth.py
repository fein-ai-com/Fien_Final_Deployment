"""Auth & identity routes under /api/v1."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Request, Response, status

from app.api.deps import AuthServiceDep, CurrentUserDep, LoadUserDep, require_roles
from app.core.errors import PermissionDenied
from app.models.user import Role
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    SessionOut,
    TokenPair,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, svc: AuthServiceDep) -> UserOut:
    user = await svc.register(
        email=body.email, password=body.password, full_name=body.full_name
    )
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenPair)
async def login(body: LoginRequest, request: Request, svc: AuthServiceDep) -> TokenPair:
    _, tokens = await svc.login(
        email=body.email,
        password=body.password,
        user_agent=request.headers.get("user-agent"),
        ip=request.client.host if request.client else None,
    )
    return tokens


@router.post("/refresh", response_model=TokenPair)
async def refresh(body: RefreshRequest, svc: AuthServiceDep) -> TokenPair:
    return await svc.refresh(refresh_token=body.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(body: RefreshRequest, svc: AuthServiceDep) -> Response:
    await svc.logout(refresh_token=body.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserOut)
async def me(user: LoadUserDep) -> UserOut:
    return UserOut.model_validate(user)


@router.get("/sessions", response_model=list[SessionOut])
async def list_sessions(current: CurrentUserDep, svc: AuthServiceDep) -> list[SessionOut]:
    rows = await svc.list_sessions(current.id)
    return [SessionOut.model_validate(r) for r in rows]


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_session(
    session_id: uuid.UUID, current: CurrentUserDep, svc: AuthServiceDep
) -> Response:
    # Users may only revoke their own sessions; admins may revoke any.
    owned = {s.id for s in await svc.list_sessions(current.id)}
    if session_id not in owned and Role.admin.value not in current.roles:
        raise PermissionDenied()
    await svc.revoke_session(session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Example role-gated admin endpoint (step-up / admin access per auth spec).
admin_router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_roles(Role.admin))]
)


@admin_router.get("/users/{user_id}/sessions", response_model=list[SessionOut])
async def admin_list_user_sessions(
    user_id: uuid.UUID, svc: AuthServiceDep
) -> list[SessionOut]:
    rows = await svc.list_sessions(user_id)
    return [SessionOut.model_validate(r) for r in rows]
