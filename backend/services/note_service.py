"""Provide business operations and validation for notes."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from backend.crud.notes_cruds import NotesCRUD
from backend.db import SessionLocal
from backend.models import Note
from backend.setting import NOTES_MAX_TITLE_LENGTH


class NoteService:
    """Validate note operations and delegate persistence to ``NotesCRUD``."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession] = SessionLocal,
    ):
        """Initialize the service with an async database session factory."""
        self.session_factory = session_factory

    async def create(self, title: str, content: str = "") -> Note:
        """Validate and persist a note."""
        title = self._validate_title(title)
        content = self._validate_content(content)

        async with self.session_factory() as session:
            return await NotesCRUD(session).create_note(title, content)

    async def read(self, note_id: int | str | None = None) -> list[Note] | Note:
        """Read all notes or retrieve one note by ID."""
        async with self.session_factory() as session:
            crud = NotesCRUD(session)
            if note_id is None:
                return await crud.get_notes()

            note = await crud.get_note(self._validate_note_id(note_id))
            if note is None:
                raise ValueError("Note not found.")
            return note

    async def edit(
        self,
        note_id: int | str,
        title: str | None = None,
        content: str | None = None,
    ) -> Note:
        """Validate and persist updates to an existing note."""
        async with self.session_factory() as session:
            crud = NotesCRUD(session)
            normalized_id = self._validate_note_id(note_id)
            if await crud.get_note(normalized_id) is None:
                raise ValueError("Note not found.")

            if title is not None:
                title = self._validate_title(title)
            if content is not None:
                content = self._validate_content(content)

            note = await crud.update_note(normalized_id, title, content)
            if note is None:
                raise ValueError("Note not found.")
            return note

    async def delete(self, note_id: int | str) -> Note:
        """Delete an existing note."""
        async with self.session_factory() as session:
            note = await NotesCRUD(session).delete_note(
                self._validate_note_id(note_id)
            )
            if note is None:
                raise ValueError("Note not found.")
            return note

    def _validate_note_id(self, note_id: int | str) -> int:
        """Convert a note ID to its integer database key."""
        try:
            return int(note_id)
        except (TypeError, ValueError):
            raise ValueError("Note not found.") from None

    def _validate_title(self, title: str) -> str:
        """Validate and normalize a note title."""
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title is required.")

        if len(title) > NOTES_MAX_TITLE_LENGTH:
            raise ValueError(
                f"Title cannot exceed {NOTES_MAX_TITLE_LENGTH} characters."
            )

        return title.strip()

    def _validate_content(self, content: str) -> str:
        """Validate a note's content."""
        if not isinstance(content, str):
            raise ValueError("Content must be a string.")

        return content
