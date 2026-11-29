import json
from pathlib import Path
from typing import Optional
from datetime import date, datetime

from .models import Course, Deadline, ScheduleEntry


class Storage:
    def __init__(self, data_dir: Optional[Path] = None):
        if data_dir is None:
            data_dir = Path.cwd() / "data"
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.courses_file = self.data_dir / "courses.json"
        self.deadlines_file = self.data_dir / "deadlines.json"
        self.schedule_file = self.data_dir / "schedule.json"

    def _read_json(self, filepath: Path):
        if not filepath.exists():
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _write_json(self, filepath: Path, data: list) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_courses(self):
        return [Course.from_dict(d) for d in self._read_json(self.courses_file)]

    def save_courses(self, courses) -> None:
        self._write_json(self.courses_file, [c.to_dict() for c in courses])

    def load_deadlines(self):
        return [Deadline.from_dict(d) for d in self._read_json(self.deadlines_file)]

    def save_deadlines(self, deadlines) -> None:
        self._write_json(self.deadlines_file, [d.to_dict() for d in deadlines])

    def load_schedule(self):
        return [ScheduleEntry.from_dict(d) for d in self._read_json(self.schedule_file)]

    def save_schedule(self, schedule) -> None:
        self._write_json(self.schedule_file, [s.to_dict() for s in schedule])


_storage: Optional[Storage] = None


def get_storage() -> Storage:
    global _storage
    if _storage is None:
        _storage = Storage()
    return _storage