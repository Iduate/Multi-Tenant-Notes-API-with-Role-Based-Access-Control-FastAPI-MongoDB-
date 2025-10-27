import asyncio
import pytest
from app.schemas import Role
from app.dependencies import Context, require_writer_or_admin, require_admin

pytestmark = pytest.mark.asyncio


async def test_writer_can_create():
    ctx = Context(org_id="o1", user_id="u1", role=Role.writer)
    out = await require_writer_or_admin(ctx)
    assert out is ctx


async def test_reader_cannot_create():
    ctx = Context(org_id="o1", user_id="u1", role=Role.reader)
    with pytest.raises(Exception):
        await require_writer_or_admin(ctx)


async def test_admin_can_delete():
    ctx = Context(org_id="o1", user_id="u1", role=Role.admin)
    out = await require_admin(ctx)
    assert out is ctx


async def test_writer_cannot_delete():
    ctx = Context(org_id="o1", user_id="u1", role=Role.writer)
    with pytest.raises(Exception):
        await require_admin(ctx)
