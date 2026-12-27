from pydantic import BaseModel, Field, field_validator
from datetime import date

class City(BaseModel):
    # Город: назв не пустое, долгота от -90 до 90, широта от -180 до 180
    name: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    @field_validator("name")
    @classmethod
    def validate(cls, value):
        v = value.strip()
        if not v:
            raise ValueError("Название города строго не пустое")
        return v

class CurWeather(BaseModel):
    # Тек. погода: температура, влажность от 0 до 100 (%), скорость ветра от 0, код погоды от 0
    # Такие назв, потому что API такие даёт
    temperature_2m: float
    relative_humidity_2m: int = Field(ge=0, le=100)
    wind_speed_10m: float = Field(ge=0)
    weather_code: int = Field(ge=0)

class WeekForecast(BaseModel):
    # Прогноз на неделю: лист дат, лист макс температур, лист мин температур, лист осадков, лист кодов погоды
    # Такие назв, потому что API такие даёт
    time: list[date] = Field(min_length=7, max_length=7)
    temperature_2m_max: list[float] = Field(min_length=7, max_length=7)
    temperature_2m_min: list[float] = Field(min_length=7, max_length=7)
    precipitation_sum: list[float] = Field(min_length=7, max_length=7)
    weather_code: list[int] = Field(min_length=7, max_length=7)
    # API может не дать вероятность для какого-то дня, тогда приходит None
    precipitation_probability_max: list[int | None] = Field(min_length=7, max_length=7)

class WeatherAPI(BaseModel):
    # ответ API: погода на сегодня, прогноз на 7 дней
    current: CurWeather
    daily: WeekForecast

class DiaryEntry(BaseModel):
    day: date
    city: str
    temperature: float
    note: str
