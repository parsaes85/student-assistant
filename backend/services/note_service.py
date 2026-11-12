
import uuid

from backend.services.storage import Storage


class NoteService:
    MAX_TITLE_LENGTH = 100

    def __init__(self, storage=None):
        self.storage = storage or Storage()

    def _validate_title(self, title):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title is required.")

        if len(title) > self.MAX_TITLE_LENGTH:
            raise ValueError("Title cannot exceed 100 characters.")

        return title.strip()

    def _validate_content(self, content):
        if not isinstance(content, str):
            raise ValueError("Content must be a string.")

        return content

    def create(self, title, content=""):
        title = self._validate_title(title)
        content = self._validate_content(content)

        notes = self.storage.get_all()

        note = {
            "id": str(uuid.uuid4()),
            "title": title,
            "content": content
        }

        notes.append(note)
        self.storage.save_all(notes)

        return note

    def read(self, note_id=None):
        notes = self.storage.get_all()

        if note_id is None:
            return notes

        for note in notes:
            if note["id"] == note_id:
                return note

        raise ValueError("Note not found.")

    def edit(self, note_id, title=None, content=None):
        notes = self.storage.get_all()

        for note in notes:
            if note["id"] == note_id:

                if title is not None:
                    note["title"] = self._validate_title(title)

                if content is not None:
                    note["content"] = self._validate_content(content)

                self.storage.save_all(notes)

                return note

        raise ValueError("Note not found.")

    def delete(self, note_id):
        notes = self.storage.get_all()

        for index, note in enumerate(notes):
            if note["id"] == note_id:
                deleted_note = notes.pop(index)
                self.storage.save_all(notes)
                return deleted_note

        raise ValueError("Note not found.")
