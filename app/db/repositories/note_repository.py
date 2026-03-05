from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql import func
from typing import Optional, List
from app.models.note import Note
from app.schemas.note import NoteCreate, NoteUpdate


class NoteRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, note_data: NoteCreate) -> Note:
        """Создать"""
        db_note = Note(**note_data.model_dump())
        self.session.add(db_note)
        await self.session.commit()
        await self.session.refresh(db_note)
        return db_note

    async def get(self, note_id: int) -> Optional[Note]:
        """Получить по ID"""
        result = await self.session.execute(
            select(Note).where(Note.id == note_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        include_completed: bool = True
    ) -> tuple[List[Note], int]:
        """Получить для пагинации"""
        query = select(Note)

        if not include_completed:
            query = query.where(Note.is_completed == False)

        count_query = select(func.count()).select_from(query.subquery())
        total = await self.session.scalar(count_query)

        result = await self.session.execute(
            query.offset(skip).limit(limit).order_by(Note.created_at.desc())
        )
        notes = result.scalars().all()

        return notes, total or 0

    async def update(
        self,
        note_id: int,
        note_data: NoteUpdate
    ) -> Optional[Note]:
        """Обновить по ID"""
        update_data = note_data.model_dump(exclude_unset=True)

        if update_data.get('is_completed') == True:
            update_data['completed_at'] = func.now()
        elif update_data.get('is_completed') == False:
            update_data['completed_at'] = None

        if update_data:
            await self.session.execute(
                update(Note)
                .where(Note.id == note_id)
                .values(**update_data)
            )
            await self.session.commit()

        return await self.get(note_id)

    async def delete(self, note_id: int) -> bool:
        """Удалить"""
        result = await self.session.execute(
            delete(Note).where(Note.id == note_id)
        )
        await self.session.commit()
        return result.rowcount > 0
