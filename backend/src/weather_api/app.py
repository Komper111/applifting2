from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import httpx2
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import AsyncOpenAI

from weather_api import assistant, cities, suggestions, weather
from weather_api.config import Settings
from weather_api.db import init_db
from weather_api.errors import register_error_handlers


def create_app(
    settings: Settings | None = None,
    *,
    weather_transport: httpx2.AsyncBaseTransport | None = None,
    llm: Any | None = None,
) -> FastAPI:
    """Build the app. Tests pass their own settings, HTTP transport and LLM client."""
    settings = settings or Settings()  # type: ignore[call-arg]  # read from the environment

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        init_db(settings.database_path)
        async with httpx2.AsyncClient(
            timeout=settings.openweather_timeout_seconds, transport=weather_transport
        ) as http:
            app.state.weather_client = weather.OpenWeatherClient(http, settings)
            app.state.llm = llm
            if llm is None and settings.openai_api_key is not None:
                app.state.llm = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())
            yield

    app = FastAPI(title="Weather API", lifespan=lifespan)
    app.state.settings = settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    register_error_handlers(app)

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        """Liveness probe: answers without calling any upstream service."""
        return {"status": "ok"}

    app.include_router(weather.router)
    app.include_router(cities.router)
    app.include_router(assistant.router)
    app.include_router(suggestions.router)
    return app
