import asyncio
from fastapi import FastAPI
from .middleware import TenantContextMiddleware
from .db import ensure_indexes
from .routers.organizations import router as org_router
from .routers.users import router as users_router
from .routers.notes import router as notes_router

app = FastAPI(title="Multi-Tenant Notes API")

app.add_middleware(TenantContextMiddleware)

app.include_router(org_router)
app.include_router(users_router)
app.include_router(notes_router)


@app.on_event("startup")
async def on_startup():
    # ensure indexes without blocking
    asyncio.create_task(ensure_indexes())
