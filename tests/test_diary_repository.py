import pytest
from datetime import date
from src.diary_repository import DiaryRepository
from src.models import DiaryEntry

@pytest.fixture
def diary(tmp_path):
    path = tmp_path / "diary.json"
    repository = DiaryRepository(path)

    yield repository

    if path.exists():
        path.unlink()

def test_add_entry(diary):
    entry = DiaryEntry(
        day=date(2026, 12, 23),
        city="Оренбург",
        temperature=-10,
        note="Снег"
    )

    diary.add_entry(entry)

    assert len(diary.entries) == 1
    assert diary.entries[0] == entry

def test_save_load(diary):
    entry = DiaryEntry(
        day=date(2026, 12, 23),
        city="Оренбург",
        temperature=-10,
        note="Снег"
    )
    diary.add_entry(entry)
    diary.save()
    diary.entries = []
    diary.load()

    assert len(diary.entries) == 1
    assert diary.entries[0] == entry

def test_empty_file(diary):
    diary.path.write_text("", encoding="utf-8")

    diary.load()

    assert diary.entries == []

def test_missing_file(diary):
    diary.load()
    assert diary.entries == []

def test_invalid_json(diary):
    diary.path.write_text("ошибка", encoding="utf-8")

    with pytest.raises(RuntimeError):
        diary.load()

def test_filter_entries(diary):
    entry1 = DiaryEntry(
        day=date(2026, 12, 20),
        city = "Оренбург",
        temperature = -10,
        note = "Снег"
    )

    entry2 = DiaryEntry(
        day=date(2026, 12, 23),
        city="Москва",
        temperature=-5,
        note="Облачно"
    )

    diary.add_entry(entry1)
    diary.add_entry(entry2)

    assert diary.filter_entries(city="Оренбург") == [entry1]
    assert diary.filter_entries(start_date=date(2026, 12, 22)) == [entry2]
    assert diary.filter_entries(end_date=date(2026, 12, 21)) == [entry1]