from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from ..db import get_db
from ..schemas import NoteCreate, NoteOut
from ..dependencies import get_context, require_admin, require_writer_or_admin, Context

router = APIRouter(prefix="/notes", tags=["notes"])


def to_oid(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")


@router.post("/", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(payload: NoteCreate, ctx: Context = Depends(require_writer_or_admin)):
    db = get_db()
    org_oid = ObjectId(ctx.org_id)
    author_oid = ObjectId(ctx.user_id)
    doc = {
        "org_id": org_oid,
        "author_id": author_oid,
        "title": payload.title,
        "content": payload.content,
        "created_at": datetime.utcnow(),
    }
    res = await db.notes.insert_one(doc)
    return NoteOut(
        id=str(res.inserted_id),
        org_id=ctx.org_id,
        author_id=ctx.user_id,
        title=doc["title"],
        content=doc["content"],
        created_at=doc["created_at"],
    )


@router.get("/", response_model=List[NoteOut])
async def list_notes(ctx: Context = Depends(get_context)):
    db = get_db()
    org_oid = ObjectId(ctx.org_id)
    cursor = db.notes.find({"org_id": org_oid}).sort("created_at", -1)
    items = []
    async for n in cursor:
        items.append(
            NoteOut(
                id=str(n["_id"]),
                org_id=str(n["org_id"]),
                author_id=str(n["author_id"]),
                title=n["title"],
                content=n["content"],
                created_at=n["created_at"],
            )
        )
    return items


@router.get("/{note_id}", response_model=NoteOut)
async def get_note(note_id: str, ctx: Context = Depends(get_context)):
    db = get_db()
    org_oid = ObjectId(ctx.org_id)
    oid = to_oid(note_id)
    n = await db.notes.find_one({"_id": oid, "org_id": org_oid})
    if not n:
        raise HTTPException(status_code=404, detail="Note not found")
    return NoteOut(
        id=str(n["_id"]),
        org_id=str(n["org_id"]),
        author_id=str(n["author_id"]),
        title=n["title"],
        content=n["content"],
        created_at=n["created_at"],
    )


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(note_id: str, ctx: Context = Depends(require_admin)):
    db = get_db()
    org_oid = ObjectId(ctx.org_id)
    oid = to_oid(note_id)
    res = await db.notes.delete_one({"_id": oid, "org_id": org_oid})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return None
