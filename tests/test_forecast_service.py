import csv
from datetime import date

import pytest

from src.forecast_service import forecast_rows, save_csv, weather_day_counts
from src.models import City, WeekForecast


@pytest.fixture
def week():
    return WeekForecast(
        time=[date(2026, 12, day) for day in range(1, 8)],
        temperature_2m_min=[-4] * 7,
        temperature_2m_max=list(range(7)),
        precipitation_sum=[0.5] * 7,
        weather_code=[0] * 7,
        precipitation_probability_max=[20] * 7,
    )


def test_rows(week):
    rows = forecast_rows(week)
    assert len(rows) == 7
    assert rows[-1] == (date(2026, 12, 7), -4, 6, 0.5)


@pytest.mark.parametrize("field,value", [
    ("temperature_2m_min", 10),
    ("precipitation_sum", -1),
    ("temperature_2m_max", float("inf")),
])
def test_bad_forecast(week, field, value):
    getattr(week, field)[0] = value
    with pytest.raises(ValueError):
        forecast_rows(week)


def test_save_csv(tmp_path, week):
    city = City(name="Москва", latitude=55.75, longitude=37.62)
    path = tmp_path / "forecast.csv"
    save_csv(path, city, forecast_rows(week))
    with path.open(encoding="utf-8-sig") as file:
        rows = list(csv.reader(file, delimiter=";"))
    assert len(rows) == 8
    assert rows[1] == ["Москва", "2026-12-01", "-4.0", "0.0", "0.5"]


def test_weather_day_counts():
    counts = weather_day_counts([61, 0, 80, 3, 63, 0, 71])
    assert counts == [("☂ Дождь", 3), ("☀ Ясно", 2), ("☁ Пасмурно", 1), ("❄ Снег", 1)]
