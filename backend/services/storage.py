
import json
from pathlib import Path


class Storage:
    def __init__(self, file_path=None):
        if file_path is None:
            project_root = Path(__file__).resolve().parents[2]
            file_path = project_root / "data" / "notes.json"

        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            self._write([])

    def _read(self):
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError:
            return []

    def _write(self, notes):
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(notes, file, indent=4, ensure_ascii=False)

    def get_all(self):
        return self._read()

    def save_all(self, notes):
        self._write(notes)
