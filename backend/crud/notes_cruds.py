"""Provide class-based database CRUD operations for notes."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import Note


class NotesCRUD:
    """Create, retrieve, update, and delete notes using an async session."""

    def __init__(self, session: AsyncSession):
        """Initialize CRUD operations with an async SQLAlchemy session."""
        self.session = session

    async def create_note(self, title: str, content: str = "") -> Note:
        """Create and persist a new note."""
        note = Note(title=title, content=content)
        self.session.add(note)
        await self.session.commit()
        await self.session.refresh(note)
        return note

    async def get_notes(self) -> list[Note]:
        """Return all notes, ordered by ID."""
        result = await self.session.execute(select(Note).order_by(Note.id))
        return list(result.scalars().all())

    async def get_note(self, note_id: int) -> Note | None:
        """Return a note by ID, or ``None`` if it does not exist."""
        return await self.session.get(Note, note_id)

    async def update_note(
        self,
        note_id: int,
        title: str | None = None,
        content: str | None = None,
    ) -> Note | None:
        """Update provided fields of a note, or return ``None`` if missing."""
        note = await self.session.get(Note, note_id)
        if note is None:
            return None

        if title is not None:
            note.title = title
        if content is not None:
            note.content = content

        await self.session.commit()
        await self.session.refresh(note)
        return note

    async def delete_note(self, note_id: int) -> Note | None:
        """Delete a note by ID, or return ``None`` if it does not exist."""
        note = await self.session.get(Note, note_id)
        if note is None:
            return None

        await self.session.delete(note)
        await self.session.commit()
        return note
