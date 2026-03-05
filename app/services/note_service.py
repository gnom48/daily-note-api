from typing import Optional, List
from app.db.repositories.note_repository import NoteRepository
from app.schemas.note import NoteCreate, NoteUpdate, NoteInDB
from app.core.cache import cache_service
import hashlib
import json


class NoteService:
    def __init__(self, repository: NoteRepository):
        self.repository = repository

    def _get_cache_key(self, note_id: int) -> str:
        """Генерация 1 ключа для кеша"""
        return f"note:{note_id}"

    def _get_list_cache_key(self, page: int, limit: int, include_completed: bool) -> str:
        """Генерация ключей для листа для кеша"""
        params = f"list:{page}:{limit}:{include_completed}"
        return f"notes:{hashlib.md5(params.encode()).hexdigest()}"

    async def create_note(self, note_data: NoteCreate) -> NoteInDB:
        """Создать и сбросить кеш"""
        note = await self.repository.create(note_data)

        await cache_service.delete_pattern("notes:*")

        return NoteInDB.model_validate(note)

    async def get_note(self, note_id: int) -> Optional[NoteInDB]:
        """Получить по ID с кеша или бд"""
        cache_key = self._get_cache_key(note_id)
        cached_note = await cache_service.get(cache_key)

        if cached_note:
            return NoteInDB.model_validate(cached_note)

        note = await self.repository.get(note_id)
        if note:
            note_schema = NoteInDB.model_validate(note)
            await cache_service.set(cache_key, note_schema.model_dump())
            return note_schema

        return None

    async def get_all_notes(
        self,
        skip: int = 0,
        limit: int = 100,
        include_completed: bool = True
    ) -> tuple[List[NoteInDB], int]:
        """Получить для пагинации с кешем"""
        page = skip // limit + 1 if limit > 0 else 1

        cache_key = self._get_list_cache_key(page, limit, include_completed)
        cached_result = await cache_service.get(cache_key)

        if cached_result:
            items = [NoteInDB.model_validate(item)
                     for item in cached_result['items']]
            return items, cached_result['total']

        notes, total = await self.repository.get_all(skip, limit, include_completed)
        items = [NoteInDB.model_validate(note) for note in notes]

        await cache_service.set(
            cache_key,
            {
                'items': [item.model_dump() for item in items],
                'total': total
            }
        )

        return items, total

    async def update_note(self, note_id: int, note_data: NoteUpdate) -> Optional[NoteInDB]:
        """Обновить и сбросить кеш"""
        note = await self.repository.update(note_id, note_data)

        if note:
            note_schema = NoteInDB.model_validate(note)

            await cache_service.set(
                self._get_cache_key(note_id),
                note_schema.model_dump()
            )

            await cache_service.delete_pattern("notes:*")

            return note_schema

        return None

    async def delete_note(self, note_id: int) -> bool:
        """Удалить и сбрость кеш"""
        result = await self.repository.delete(note_id)

        if result:
            await cache_service.delete(self._get_cache_key(note_id))

            await cache_service.delete_pattern("notes:*")

        return result

    async def mark_as_completed(self, note_id: int) -> Optional[NoteInDB]:
        """Пометить выполненной"""
        return await self.update_note(
            note_id,
            NoteUpdate(is_completed=True)
        )
