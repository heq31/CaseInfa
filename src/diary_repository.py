import json
from pathlib import Path
from src.models import DiaryEntry
from pydantic import ValidationError

class DiaryRepository:
    def __init__(self, path: Path):
        self.path = path
        self.entries: list[DiaryEntry] = []

    def add_entry(self, entry: DiaryEntry):
        self.entries.append(entry)

    def save(self):
        data = []
        for entry in self.entries:
            data.append(entry.model_dump(mode="json"))

        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                content = file.read()

                if not content.strip():
                    self.entries = []
                    return

                data = json.loads(content)

                if not isinstance(data, list):
                    raise ValueError("Ожидался список записей")

                self.entries = []

                for item in data:
                    self.entries.append(DiaryEntry.model_validate(item))
        except FileNotFoundError:
            self.entries = []
        except json.JSONDecodeError:
            raise RuntimeError("Файл дневника поврежден")
        except ValidationError:
            raise ValueError("Некорректные данные в записи дневника")

    def filter_entries(self, city=None, start_date=None, end_date=None):
        result = []

        for entry in self.entries:
            if city is not None and entry.city != city:
                continue

            if start_date is not None and entry.day < start_date:
                continue

            if end_date is not None and entry.day > end_date:
                continue
            result.append(entry)
        return result
