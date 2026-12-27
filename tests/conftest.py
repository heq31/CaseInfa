import pytest

from src.models import City


@pytest.fixture
def city():
    return City(name="Москва", latitude=55.75, longitude=37.62)


@pytest.fixture
def weather_data():
    return {
        "current": {
            "temperature_2m": -4.5,
            "relative_humidity_2m": 75,
            "wind_speed_10m": 0,
            "weather_code": 0,
        },
        "daily": {
            "time": [f"2026-12-{day}" for day in range(19, 26)],
            "temperature_2m_max": [-2, 0, 1, -3, -4, -6, -5],
            "temperature_2m_min": [-7, -5, -4, -8, -9, -11, -10],
            "precipitation_sum": [0, 1.5, 0, 2, 0, 0, 3],
            "weather_code": [0, 61, 3, 71, 0, 3, 73],
            "precipitation_probability_max": [0, 80, 10, 90, None, 5, 100],
        },
    }
