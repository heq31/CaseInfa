from datetime import date

import pytest
from pydantic import ValidationError

from src.models import City, CurWeather, WeatherAPI, WeekForecast


def test_city():
    city = City(name="  Москва  ", latitude=55.75, longitude=37.62)
    assert city.name == "Москва"
    assert city.latitude == 55.75
    assert city.longitude == 37.62


@pytest.mark.parametrize("name", ["", "   "])
def test_empty_name(name):
    with pytest.raises(ValidationError):
        City(name=name, latitude=0, longitude=0)


@pytest.mark.parametrize("latitude, longitude", [(90, 180), (-90, -180)])
def test_coordinate_limits(latitude, longitude):
    city = City(name="Город", latitude=latitude, longitude=longitude)
    assert (city.latitude, city.longitude) == (latitude, longitude)


@pytest.mark.parametrize("latitude, longitude", [(91, 0), (-91, 0), (0, 181), (0, -181)])
def test_invalid_coordinates(latitude, longitude):
    with pytest.raises(ValidationError):
        City(name="Город", latitude=latitude, longitude=longitude)


@pytest.mark.parametrize("humidity", [0, 100])
def test_humidity_limits(weather_data, humidity):
    weather_data["current"]["relative_humidity_2m"] = humidity
    current = CurWeather.model_validate(weather_data["current"])
    assert current.relative_humidity_2m == humidity


@pytest.mark.parametrize("field, value", [
    ("relative_humidity_2m", -1),
    ("relative_humidity_2m", 101),
    ("wind_speed_10m", -1),
    ("weather_code", -1),
])
def test_invalid_weather(weather_data, field, value):
    weather_data["current"][field] = value
    with pytest.raises(ValidationError):
        CurWeather.model_validate(weather_data["current"])


def test_weather_response(weather_data):
    weather = WeatherAPI.model_validate(weather_data)
    assert isinstance(weather.current, CurWeather)
    assert isinstance(weather.daily, WeekForecast)
    assert weather.daily.time[0] == date(2026, 12, 19)
    assert weather.daily.precipitation_sum[1] == 1.5


@pytest.mark.parametrize("field", ["time", "temperature_2m_max", "temperature_2m_min", "precipitation_sum", "weather_code", "precipitation_probability_max"])
@pytest.mark.parametrize("length", [6, 8])
def test_forecast_length(weather_data, field, length):
    daily = weather_data["daily"]
    daily[field] = [daily[field][0]] * length
    with pytest.raises(ValidationError):
        WeekForecast.model_validate(daily)
