import asyncio
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, ConfigDict, Field

from weather_api.db import Db, now
from weather_api.errors import AppError, ConflictError, NotFoundError
from weather_api.security import require_admin
from weather_api.weather import OpenWeatherClient, Weather, WeatherClient


class CityCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=100, examples=["Prague,CZ"])]


class City(BaseModel):
    id: int
    name: str


class CityWithWeather(City):
    searches: int
    weather: Weather | None  # None when the weather service cannot answer for this city


async def list_cities_with_weather(db: sqlite3.Connection, weather_client: OpenWeatherClient) -> list[CityWithWeather]:
    rows = db.execute(
        """
        SELECT c.id, c.name, COUNT(s.id) AS searches
        FROM cities c LEFT JOIN searches s ON s.city = c.name
        GROUP BY c.id ORDER BY c.id
        """
    ).fetchall()
    weathers = await asyncio.gather(*(_weather_or_none(weather_client, row["name"]) for row in rows))
    return [
        CityWithWeather(id=row["id"], name=row["name"], searches=row["searches"], weather=weather)
        for row, weather in zip(rows, weathers, strict=True)
    ]


async def _weather_or_none(weather_client: OpenWeatherClient, city: str) -> Weather | None:
    try:
        return await weather_client.get_current(city)
    except AppError:
        return None


router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("", response_model=list[CityWithWeather])
async def list_cities(db: Db, weather_client: WeatherClient) -> list[CityWithWeather]:
    return await list_cities_with_weather(db, weather_client)


@router.post("", response_model=City, status_code=status.HTTP_201_CREATED)
async def add_city(city: CityCreate, db: Db) -> City:
    with db:
        if db.execute("SELECT 1 FROM cities WHERE name = ? COLLATE NOCASE", (city.name,)).fetchone():
            raise ConflictError(f"City already saved: {city.name}")
        cursor = db.execute("INSERT INTO cities (name, created) VALUES (?, ?)", (city.name, now()))
    assert cursor.lastrowid is not None
    return City(id=cursor.lastrowid, name=city.name)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_admin)])
async def delete_city(city_id: int, db: Db) -> Response:
    with db:
        if db.execute("DELETE FROM cities WHERE id = ?", (city_id,)).rowcount == 0:
            raise NotFoundError(f"City not found: {city_id}")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
