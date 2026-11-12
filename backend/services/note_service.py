
"""Provide business operations and validation for notes."""

import uuid

from backend.services.storage import Storage


class NoteService:
    """Create, retrieve, update, and delete notes."""

    MAX_TITLE_LENGTH = 100

    def __init__(self, storage=None):
        """Initialize the service with a storage backend.

        Args:
            storage: Storage-compatible object to use. A default ``Storage``
                instance is created when omitted.
        """
        self.storage = storage or Storage()

    def _validate_title(self, title):
        """Validate and normalize a note title.

        Args:
            title: Title value to validate.

        Returns:
            The title with surrounding whitespace removed.

        Raises:
            ValueError: If the title is missing, is not a string, or exceeds
                the maximum allowed length.
        """
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title is required.")

        if len(title) > self.MAX_TITLE_LENGTH:
            raise ValueError("Title cannot exceed 100 characters.")

        return title.strip()

    def _validate_content(self, content):
        """Validate a note's content.

        Args:
            content: Content value to validate.

        Returns:
            The unchanged content string.

        Raises:
            ValueError: If content is not a string.
        """
        if not isinstance(content, str):
            raise ValueError("Content must be a string.")

        return content

    def create(self, title, content=""):
        """Create and persist a note.

        Args:
            title: Non-empty title, limited to ``MAX_TITLE_LENGTH`` characters.
            content: Note body. Defaults to an empty string.

        Returns:
            The created note, including its generated ID.

        Raises:
            ValueError: If the title or content is invalid.
        """
        title = self._validate_title(title)
        content = self._validate_content(content)

        notes = self.storage.get_all()

        note = {
            "id": str(uuid.uuid4()),
            "title": title,
            "content": content
        }

        notes[note["id"]] = note
        self.storage.save_all(notes)

        return note

    def read(self, note_id=None):
        """Read all notes or retrieve one note by ID.

        Args:
            note_id: ID of the note to retrieve. If omitted, all notes are
                returned.

        Returns:
            A list of notes when ``note_id`` is omitted; otherwise, the
            matching note.

        Raises:
            ValueError: If ``note_id`` does not match an existing note.
        """
        notes = self.storage.get_all()

        if note_id is None:
            return list(notes.values())

        if note_id in notes:
            return notes[note_id]

        raise ValueError("Note not found.")

    def edit(self, note_id, title=None, content=None):
        """Update the provided fields of a note and persist the result.

        Args:
            note_id: ID of the note to update.
            title: Replacement title, or ``None`` to leave it unchanged.
            content: Replacement content, or ``None`` to leave it unchanged.

        Returns:
            The updated note.

        Raises:
            ValueError: If the note is not found or an updated field is
                invalid.
        """
        notes = self.storage.get_all()

        if note_id in notes:
            note = notes[note_id]

            if title is not None:
                note["title"] = self._validate_title(title)

            if content is not None:
                note["content"] = self._validate_content(content)

            self.storage.save_all(notes)

            return note

        raise ValueError("Note not found.")

    def delete(self, note_id):
        """Delete a note and persist the remaining notes.

        Args:
            note_id: ID of the note to delete.

        Returns:
            The deleted note.

        Raises:
            ValueError: If no note has the provided ID.
        """
        notes = self.storage.get_all()

        if note_id in notes:
            deleted_note = notes.pop(note_id)
            self.storage.save_all(notes)
            return deleted_note

        raise ValueError("Note not found.")
