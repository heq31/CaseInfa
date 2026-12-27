from src.models import City, WeatherAPI
from pydantic import ValidationError
import requests

class ReqToAPI:
    def search_city(self, name: str) -> City:
        # По названию ищет город, его долготу широту через апи. Возвращает класс City
        url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {
            "name": name,
            "count": 1,
            "language": "ru"
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
        
            data = response.json()

            results = data.get("results", [])
            if not results:
                raise ValueError("Город не найден")
            
            city = City.model_validate(results[0])
            return city
        
        except requests.HTTPError as e:
            raise RuntimeError(f"Ошибка: {e}") from e
        except requests.Timeout as e:
            raise RuntimeError("Превышено время ожидания")
        except requests.ConnectionError as e:
            raise RuntimeError("Ошибка подключения")
        except requests.RequestException as e:
            raise ValueError(f"Ошибка: {e}") from e
        except ValidationError as e:
            raise ValueError("Получены неверные данные")

    def get_weather(self, city: City) -> WeatherAPI:
        # Ищет погоду на неделю, включая сегодня, через апи. Возвращает класс WeatherAPI

        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": city.latitude,
            "longitude": city.longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,precipitation_probability_max",
            "forecast_days": "7",
            "timezone": "auto"
        }  

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            result = WeatherAPI.model_validate(data)
            return result
        
        except requests.HTTPError as e:
            raise RuntimeError(f"Ошибка: {e}") from e
        except requests.Timeout as e:
            raise RuntimeError("Превышено время ожидания")
        except requests.ConnectionError as e:
            raise RuntimeError("Ошибка подключения")
        except requests.RequestException as e:
            raise ValueError(f"Ошибка: {e}") from e
        except ValidationError as e:
            raise ValueError("Получены неверные данные")