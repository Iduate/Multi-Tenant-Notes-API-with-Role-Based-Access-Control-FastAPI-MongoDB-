from fastapi import APIRouter, HTTPException, status
from bson import ObjectId
from ..db import get_db
from ..schemas import UserCreate, UserOut, Role

router = APIRouter(prefix="/organizations/{org_id}/users", tags=["users"])


def to_object_id(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format")


@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(org_id: str, payload: UserCreate):
    db = get_db()
    org_oid = to_object_id(org_id)
    org = await db.organizations.find_one({"_id": org_oid})
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    doc = {
        "org_id": org_oid,
        "name": payload.name,
        "role": payload.role.value,
    }
    res = await db.users.insert_one(doc)
    return UserOut(id=str(res.inserted_id), org_id=str(org_oid), name=doc["name"], role=Role(doc["role"]))
