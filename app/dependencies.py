from fastapi import Header, HTTPException, Request, status, Depends
from typing import Optional
from bson import ObjectId
from .db import get_db
from .schemas import Role


class Context:
    def __init__(self, org_id: str, user_id: str, role: Role):
        self.org_id = org_id
        self.user_id = user_id
        self.role = role


def validate_object_id(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")


async def get_context(
    request: Request,
    x_org_id: Optional[str] = Header(None, alias="X-Org-ID"),
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
):
    # If middleware already attached context, reuse it
    if hasattr(request.state, "ctx") and request.state.ctx:
        return request.state.ctx

    if not x_org_id or not x_user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing X-Org-ID or X-User-ID headers")

    db = get_db()
    org_oid = validate_object_id(x_org_id)
    user_oid = validate_object_id(x_user_id)

    org = await db.organizations.find_one({"_id": org_oid})
    if not org:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Organization not found")

    user = await db.users.find_one({"_id": user_oid, "org_id": org_oid})
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found in organization")

    return Context(org_id=str(org["_id"]), user_id=str(user["_id"]), role=Role(user["role"]))


async def require_writer_or_admin(ctx: Context = Depends(get_context)) -> Context:
    if ctx.role not in (Role.writer, Role.admin):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    return ctx


async def require_admin(ctx: Context = Depends(get_context)) -> Context:
    if ctx.role != Role.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return ctx
