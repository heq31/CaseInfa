import json
from unittest.mock import patch

import pytest

from src.city_repository import CityRepo
from src.models import City


@pytest.fixture
def repo(tmp_path):
    return CityRepo(tmp_path / "cities.json")


def test_save_and_load(repo, city):
    repo.cities = [city]
    repo.save()
    assert json.loads(repo.path.read_text(encoding="utf-8")) == [city.model_dump()]
    other = CityRepo(repo.path)
    assert other.load() == [city]
    assert other.load() == [city]


def test_missing_file(repo):
    assert repo.load() == []


def test_add_city(repo, city):
    repo.add(city)
    assert repo.cities == [city]
    assert CityRepo(repo.path).load() == [city]


def test_duplicate_city(repo, city):
    repo.add(city)
    with pytest.raises(ValueError, match="Город уже добавлен"):
        repo.add(city.model_copy())
    assert repo.cities == [city]


def test_remove_last_city(repo, city):
    repo.add(city)
    repo.remove(city)
    assert repo.cities == []
    assert json.loads(repo.path.read_text(encoding="utf-8")) == []


def test_remove_missing_city(repo, city):
    with pytest.raises(ValueError, match="Город не найден"):
        repo.remove(city)


@pytest.mark.parametrize("content, error, message", [
    ("[", RuntimeError, "Файл поврежден"),
    ("{}", ValueError, "Ожидался список городов"),
    ("[{}]", ValueError, "Неверные данные"),
])
def test_invalid_file(repo, content, error, message):
    repo.path.write_text(content, encoding="utf-8")
    with pytest.raises(error, match=message):
        repo.load()


@pytest.mark.parametrize("error, message", [
    (PermissionError, "Нет доступа к файлу"),
    (OSError, "Ошибка чтения файла"),
])
def test_read_error(repo, error, message):
    with patch("src.city_repository.open", side_effect=error):
        with pytest.raises(RuntimeError, match=message):
            repo.load()


@pytest.mark.parametrize("error, message", [
    (PermissionError, "Нет доступа к файлу"),
    (OSError, "Ошибка записи файла"),
])
def test_failed_save(repo, city, error, message):
    second = City(name="Казань", latitude=55.79, longitude=49.12)
    repo.add(city)
    with patch("src.city_repository.open", side_effect=error):
        with pytest.raises(RuntimeError, match=message):
            repo.add(second)
        assert repo.cities == [city]
        with pytest.raises(RuntimeError, match=message):
            repo.remove(city)
        assert repo.cities == [city]
    assert CityRepo(repo.path).load() == [city]
