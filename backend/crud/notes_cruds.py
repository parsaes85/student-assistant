"""Provide database CRUD operations for notes.

These functions mirror the operations in
``backend.services.note_service.NoteService`` (create / read / edit /
delete), but persist ``backend.models.Note`` rows through an async
SQLAlchemy session instead of the in-memory dict storage.

Typical usage::

    async with SessionLocal() as session:
        note = await create_note(session, title="Shopping", content="Milk")
        notes = await get_notes(session)
        note = await get_note(session, note.id)
        note = await update_note(session, note.id, title="Groceries")
        await delete_note(session, note.id)
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import Note


async def create_note(
    session: AsyncSession, title: str, content: str = ""
) -> Note:
    """Create and persist a new note.

    Args:
        session: Async SQLAlchemy session (e.g. from ``SessionLocal``).
        title: Note title.
        content: Note body. Defaults to an empty string.

    Returns:
        The created note, including its generated ``id``.
    """
    note = Note(title=title, content=content)
    session.add(note)
    await session.commit()
    await session.refresh(note)
    return note


async def get_notes(session: AsyncSession) -> list[Note]:
    """Return all notes.

    Args:
        session: Async SQLAlchemy session.

    Returns:
        A list of all notes, ordered by ID.
    """
    result = await session.execute(select(Note).order_by(Note.id))
    return list(result.scalars().all())


async def get_note(session: AsyncSession, note_id: int) -> Note | None:
    """Return a single note by ID.

    Args:
        session: Async SQLAlchemy session.
        note_id: Primary key of the note to retrieve.

    Returns:
        The matching note, or ``None`` if no note has that ID.
    """
    return await session.get(Note, note_id)


async def update_note(
    session: AsyncSession,
    note_id: int,
    title: str | None = None,
    content: str | None = None,
) -> Note | None:
    """Update the provided fields of a note.

    Fields left as ``None`` keep their current value, mirroring
    ``NoteService.edit``.

    Args:
        session: Async SQLAlchemy session.
        note_id: Primary key of the note to update.
        title: Replacement title, or ``None`` to leave it unchanged.
        content: Replacement content, or ``None`` to leave it unchanged.

    Returns:
        The updated note, or ``None`` if no note has that ID.
    """
    note = await session.get(Note, note_id)
    if note is None:
        return None

    if title is not None:
        note.title = title
    if content is not None:
        note.content = content

    await session.commit()
    await session.refresh(note)
    return note


async def delete_note(session: AsyncSession, note_id: int) -> Note | None:
    """Delete a note by ID.

    Args:
        session: Async SQLAlchemy session.
        note_id: Primary key of the note to delete.

    Returns:
        The deleted note, or ``None`` if no note has that ID.
    """
    note = await session.get(Note, note_id)
    if note is None:
        return None

    await session.delete(note)
    await session.commit()
    return note
