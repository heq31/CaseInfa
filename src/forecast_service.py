import csv
from collections import Counter
from math import isfinite
from pathlib import Path

from src.models import City, WeekForecast


def weather_icon(code: int) -> str:
    # коды погоды
    if code == 0:
        return "☀ Ясно"
    if code in (1, 2):
        return "⛅ Переменная облачность"
    if code == 3:
        return "☁ Пасмурно"
    if code in (45, 48):
        return "≋ Туман"
    if 51 <= code <= 57:
        return "☂ Морось"
    if 61 <= code <= 67 or 80 <= code <= 82:
        return "☂ Дождь"
    if 71 <= code <= 77 or code in (85, 86):
        return "❄ Снег"
    if code in (95, 96, 99):
        return "⚡ Гроза"
    return "—"


def weather_day_counts(codes: list[int]):
    """Пары (погода, количество дней), самые частые — первыми."""
    return Counter(weather_icon(code) for code in codes).most_common()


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
