"""Test harness: every test gets its own app, database and fake upstreams. No test touches the network."""

import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
import pytest
from fastapi.testclient import TestClient

from weather_api.app import create_app
from weather_api.config import Settings

ADMIN_TOKEN = "test-admin-token"
OPENWEATHER_KEY = "test-openweather-key"


def openweather_payload(name: str = "Prague", temp: float = 21.46) -> dict[str, Any]:
    return {
        "cod": 200,
        "id": 3067696,
        "name": name,
        "sys": {"country": "CZ", "sunrise": 1765868400, "sunset": 1765897200},
        "weather": [{"description": "clear sky", "icon": "01d"}],
        "main": {
            "temp": temp,
            "feels_like": temp - 1,
            "temp_min": temp - 2,
            "temp_max": temp + 2,
            "pressure": 1012,
            "humidity": 40,
        },
        "wind": {"speed": 3.6, "deg": 220},
        "visibility": 10000,
    }


class FakeOpenWeather:
    """Answers like OpenWeather and records every request it gets."""

    def __init__(self) -> None:
        self.requests: list[httpx2.Request] = []
        self.status_code = 200
        self.unknown_cities: set[str] = set()

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        city = request.url.params["q"]
        if self.status_code != 200:
            return httpx2.Response(self.status_code, json={"cod": self.status_code, "message": "upstream down"})
        if city in self.unknown_cities:
            return httpx2.Response(404, json={"cod": "404", "message": "city not found"})
        return httpx2.Response(200, json=openweather_payload(name=city.split(",")[0]))


@dataclass
class FakeFunctionCall:
    name: str
    arguments: str
    call_id: str = "call-1"
    type: str = "function_call"


@dataclass
class FakeResponse:
    output: list[Any] = field(default_factory=list)
    output_text: str = ""


class FakeLLM:
    """Stands in for AsyncOpenAI: plays scripted responses or raises scripted errors, and records what it got."""

    def __init__(self, script: list[FakeResponse | Exception] | None = None) -> None:
        self.script = list(script or [])
        self.calls: list[dict[str, Any]] = []
        self.responses = self

    async def create(self, **kwargs: Any) -> FakeResponse:
        self.calls.append({**kwargs, "input": list(kwargs["input"])})
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

    def sent_text(self, call: int = 0) -> str:
        return json.dumps(self.calls[call]["input"], default=str)


@pytest.fixture
def fake_openweather() -> FakeOpenWeather:
    return FakeOpenWeather()


@pytest.fixture
def fake_llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture
def make_client(
    tmp_path: Path, fake_openweather: FakeOpenWeather, fake_llm: FakeLLM
) -> Iterator[Callable[..., TestClient]]:
    clients: list[TestClient] = []

    def make(*, with_llm: bool = True, **overrides: Any) -> TestClient:
        values: dict[str, Any] = {
            "openweather_api_key": OPENWEATHER_KEY,
            "admin_token": ADMIN_TOKEN,
            "openai_api_key": None,
            "database_path": str(tmp_path / "test.db"),
        }
        settings = Settings(_env_file=None, **(values | overrides))
        app = create_app(
            settings,
            weather_transport=httpx2.MockTransport(fake_openweather.handle),
            llm=fake_llm if with_llm else None,
        )
        client = TestClient(app)
        client.__enter__()
        clients.append(client)
        return client

    yield make
    for client in clients:
        client.__exit__(None, None, None)


@pytest.fixture
def client(make_client: Callable[..., TestClient]) -> TestClient:
    return make_client()
