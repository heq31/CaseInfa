import csv
from math import isfinite
from pathlib import Path

from src.models import City, WeekForecast


def forecast_rows(week: WeekForecast):
    """Каждая строка содержит дату, минимум, максимум и сумму осадков."""
    rows = list(zip(week.time, week.temperature_2m_min, week.temperature_2m_max,
                    week.precipitation_sum, strict=True))
    for day, low, high, rain in rows:
        if not all(map(isfinite, (low, high, rain))) or low > high or rain < 0:
            raise ValueError(f"Некорректный прогноз за {day}")
    return rows


def save_csv(path, city: City, rows):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Город", "Дата", "Мин. °C", "Макс. °C", "Осадки, мм"])
        for row in rows:
            writer.writerow([city.name, *row])
