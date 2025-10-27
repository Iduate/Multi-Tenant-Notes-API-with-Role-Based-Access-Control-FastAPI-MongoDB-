from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from fastapi import status
from .db import get_db
from .schemas import Role


class TenantContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract headers if present; don't block routes that don't need context
        org_id = request.headers.get("X-Org-ID")
        user_id = request.headers.get("X-User-ID")
        ctx = None
        if org_id and user_id:
            try:
                from bson import ObjectId  # local import to avoid cost on routes that don't need it
                org_oid = ObjectId(org_id)
                user_oid = ObjectId(user_id)
                db = get_db()
                org = await db.organizations.find_one({"_id": org_oid})
                if org:
                    user = await db.users.find_one({"_id": user_oid, "org_id": org_oid})
                    if user:
                        from .dependencies import Context
                        ctx = Context(org_id=str(org["_id"]), user_id=str(user["_id"]), role=Role(user["role"]))
            except Exception:
                # Silently ignore; dependencies will raise if required
                pass
        # Attach to request.state if found
        if ctx:
            request.state.ctx = ctx
        return await call_next(request)
