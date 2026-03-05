from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.services.note_service import NoteService
from app.schemas.note import NoteCreate, NoteUpdate, NoteInDB, NoteList
from app.api.dependencies import get_note_service

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteInDB, status_code=status.HTTP_201_CREATED)
async def create_note(
    note_data: NoteCreate,
    service: NoteService = Depends(get_note_service)
):
    """Create a new note"""
    return await service.create_note(note_data)


@router.get("", response_model=NoteList)
async def get_notes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    include_completed: bool = Query(True),
    service: NoteService = Depends(get_note_service)
):
    """Get all notes with pagination"""
    items, total = await service.get_all_notes(skip, limit, include_completed)
    return NoteList(total=total, items=items)


@router.get("/{note_id}", response_model=NoteInDB)
async def get_note(
    note_id: int,
    service: NoteService = Depends(get_note_service)
):
    """Get a specific note by ID"""
    note = await service.get_note(note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
    return note


@router.put("/{note_id}", response_model=NoteInDB)
async def update_note(
    note_id: int,
    note_data: NoteUpdate,
    service: NoteService = Depends(get_note_service)
):
    """Update a note"""
    note = await service.update_note(note_id, note_data)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
    return note


@router.patch("/{note_id}/complete", response_model=NoteInDB)
async def mark_note_completed(
    note_id: int,
    service: NoteService = Depends(get_note_service)
):
    """Mark a note as completed"""
    note = await service.mark_as_completed(note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    service: NoteService = Depends(get_note_service)
):
    """Delete a note"""
    deleted = await service.delete_note(note_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
    return None
