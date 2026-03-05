from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.repositories.note_repository import NoteRepository
from app.services.note_service import NoteService


async def get_note_service(
    session: AsyncSession = Depends(get_db)
) -> NoteService:
    """DI для прокидывания note service"""
    repository = NoteRepository(session)
    return NoteService(repository)
