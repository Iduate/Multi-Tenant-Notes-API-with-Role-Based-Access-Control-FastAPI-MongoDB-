from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from bson import ObjectId
from ..db import get_db
from ..schemas import OrganizationCreate, OrganizationOut

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("/", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
async def create_organization(payload: OrganizationCreate):
    db = get_db()
    doc = {"name": payload.name, "created_at": datetime.utcnow()}
    try:
        res = await db.organizations.insert_one(doc)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Organization name may already exist")
    return OrganizationOut(id=str(res.inserted_id), name=doc["name"], created_at=doc["created_at"])