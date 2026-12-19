from unittest.mock import patch

import pytest
import requests

from src.api_client import ReqToAPI
from src.models import WeatherAPI


@pytest.fixture
def mock_get():
    with patch("src.api_client.requests.get") as get:
        yield get


def test_search_city(mock_get, city):
    mock_get.return_value.json.return_value = {"results": [city.model_dump()]}
    result = ReqToAPI().search_city("Москва")
    assert result == city
    mock_get.assert_called_once_with(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": "Москва", "count": 1, "language": "ru"},
        timeout=10,
    )


@pytest.mark.parametrize("data", [{}, {"results": []}])
def test_city_not_found(mock_get, data):
    mock_get.return_value.json.return_value = data
    with pytest.raises(ValueError, match="Город не найден"):
        ReqToAPI().search_city("Неизвестный город")


def test_get_weather(mock_get, city, weather_data):
    mock_get.return_value.json.return_value = weather_data
    weather = ReqToAPI().get_weather(city)
    assert isinstance(weather, WeatherAPI)
    assert weather.current.temperature_2m == -4.5
    assert len(weather.daily.time) == 7
    assert mock_get.call_args.args[0] == "https://api.open-meteo.com/v1/forecast"
    params = mock_get.call_args.kwargs["params"]
    assert params["latitude"] == city.latitude
    assert params["longitude"] == city.longitude
    assert int(params["forecast_days"]) == 7
    assert set(params["current"].split(",")) == set(weather_data["current"])
    assert set(params["daily"].split(",")) == set(weather_data["daily"]) - {"time"}


@pytest.fixture(params=["search_city", "get_weather"])
def api_call(request, city):
    client = ReqToAPI()
    if request.param == "search_city":
        return lambda: client.search_city(city.name)
    return lambda: client.get_weather(city)


@pytest.mark.parametrize("error, expected, message", [
    (requests.Timeout, RuntimeError, "Превышено время ожидания"),
    (requests.ConnectionError, RuntimeError, "Ошибка подключения"),
    (requests.RequestException, ValueError, "Ошибка"),
])
def test_request_error(mock_get, api_call, error, expected, message):
    mock_get.side_effect = error
    with pytest.raises(expected, match=message):
        api_call()


def test_http_error(mock_get, api_call):
    response = mock_get.return_value
    response.raise_for_status.side_effect = requests.HTTPError("503")
    with pytest.raises(RuntimeError, match="503"):
        api_call()
    response.json.assert_not_called()


def test_invalid_response(mock_get, api_call):
    mock_get.return_value.json.return_value = {"results": [{}]}
    with pytest.raises(ValueError, match="Получены неверные данные"):
        api_call()
