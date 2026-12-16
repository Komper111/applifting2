import logging
from typing import Annotated, Any, Literal

import httpx2
from cachetools import TTLCache
from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from weather_api.config import Settings
from weather_api.db import Db, now
from weather_api.errors import NotFoundError, UpstreamError

logger = logging.getLogger(__name__)

Units = Literal["metric", "imperial"]


class Weather(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: int
    name: str
    country: str
    description: str
    icon: str
    temp: float
    feels_like: float
    temp_min: float
    temp_max: float
    pressure: int
    humidity: int
    wind_speed: float
    wind_deg: int | None = None
    visibility: int | None = None
    sunrise: int  # Unix timestamp: the client formats it in the viewer's time zone.
    sunset: int
    units: Units


class OpenWeatherClient:
    """Current weather from OpenWeather, cached per (city, units) for a configurable time."""

    def __init__(self, http: httpx2.AsyncClient, settings: Settings) -> None:
        self._http = http
        self._url = settings.openweather_url
        self._api_key = settings.openweather_api_key
        self._cache: TTLCache[tuple[str, Units], Weather] = TTLCache(
            maxsize=1024, ttl=settings.weather_cache_ttl_seconds
        )

    async def get_current(self, city: str, units: Units = "metric") -> Weather:
        key = (city.strip().lower(), units)
        if (cached := self._cache.get(key)) is not None:
            return cached

        params = {"q": city, "units": units, "appid": self._api_key.get_secret_value()}
        try:
            response = await self._http.get(self._url, params=params)
        except httpx2.HTTPError as error:
            logger.warning("OpenWeather request failed: %s", type(error).__name__)
            raise UpstreamError("The weather service is unavailable") from error

        if response.status_code == 404:
            raise NotFoundError(f"City not found: {city}")
        if response.status_code != 200:
            logger.warning("OpenWeather answered %s", response.status_code)
            raise UpstreamError("The weather service is unavailable")

        weather = _parse(response.json(), units)
        self._cache[key] = weather
        return weather


def _parse(data: dict[str, Any], units: Units) -> Weather:
    main = data["main"]
    return Weather(
        id=data["id"],
        name=data["name"],
        country=data["sys"]["country"],
        description=data["weather"][0]["description"],
        icon=data["weather"][0]["icon"],
        temp=round(main["temp"], 1),
        feels_like=round(main["feels_like"], 1),
        temp_min=round(main["temp_min"], 1),
        temp_max=round(main["temp_max"], 1),
        pressure=main["pressure"],
        humidity=main["humidity"],
        wind_speed=data["wind"]["speed"],
        wind_deg=data["wind"].get("deg"),
        visibility=data.get("visibility"),
        sunrise=data["sys"]["sunrise"],
        sunset=data["sys"]["sunset"],
        units=units,
    )


def get_weather_client(request: Request) -> OpenWeatherClient:
    return request.app.state.weather_client


WeatherClient = Annotated[OpenWeatherClient, Depends(get_weather_client)]

router = APIRouter(tags=["weather"])


@router.get("/weather", response_model=Weather)
async def get_weather(
    city: Annotated[str, Query(min_length=1, max_length=100)],
    weather_client: WeatherClient,
    db: Db,
    units: Units = "metric",
) -> Weather:
    weather = await weather_client.get_current(city, units)
    with db:
        db.execute("INSERT INTO searches (city, searched_at) VALUES (?, ?)", (city, now()))
    return weather
