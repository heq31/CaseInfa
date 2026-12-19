from pathlib import Path
import json
from pydantic import ValidationError
from src.models import City

class CityRepo:
    # для хранения городов. save/load - для data/cities.json. add/remove - добавление/удаления города из списка cities
    def __init__(self, path: Path) -> None:
        self.path = path
        self.cities: list[City] = []

    def load(self) -> list[City]:
        try:
            with open(self.path, "r", encoding="utf-8") as f:

                data = json.load(f)
                if not isinstance(data, list):
                    raise ValueError("Ожидался список городов")
                data = [City.model_validate(city) for city in data]
                self.cities = data

        except FileNotFoundError:
            self.cities = []
        except ValidationError as e:
            raise ValueError("Неверные данные") from e
        except PermissionError as e:
            raise RuntimeError("Нет доступа к файлу") from e
        except OSError as e:
            raise RuntimeError("Ошибка чтения файла") from e
        except json.JSONDecodeError as e:
            raise RuntimeError("Файл поврежден") from e

        return self.cities

    def save(self) -> None:

        try:
            data = [city.model_dump() for city in self.cities]
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)

        except PermissionError as e:
            raise RuntimeError("Нет доступа к файлу") from e
        except OSError as e:
            raise RuntimeError("Ошибка записи файла") from e

    def add(self, city: City) -> None:

        if city in self.cities:
            raise ValueError("Город уже добавлен")

        self.cities.append(city)
        try:
            self.save()
        except RuntimeError:
            self.cities.pop()
            raise

    def remove(self, city: City) -> None:

        if city not in self.cities:
            raise ValueError("Город не найден")
        index = self.cities.index(city)
        self.cities.pop(index)
        try:
            self.save()
        except RuntimeError:
            self.cities.insert(index, city)
            raise
