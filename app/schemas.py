from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class Role(str, Enum):
    reader = "reader"
    writer = "writer"
    admin = "admin"


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class OrganizationOut(BaseModel):
    id: str
    name: str
    created_at: datetime


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    role: Role


class UserOut(BaseModel):
    id: str
    org_id: str
    name: str
    role: Role


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class NoteOut(BaseModel):
    id: str
    org_id: str
    author_id: str
    title: str
    content: str
    created_at: datetime
