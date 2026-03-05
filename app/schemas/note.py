from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class NoteBase(BaseModel):
    title: str
    content: Optional[str] = None
    is_completed: bool = False


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_completed: Optional[bool] = None


class NoteInDB(NoteBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class NoteList(BaseModel):
    total: int
    items: list[NoteInDB]
