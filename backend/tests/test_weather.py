from fastapi.testclient import TestClient

from conftest import OPENWEATHER_KEY, FakeOpenWeather


def test_health_answers_without_upstream_or_secrets(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert fake_openweather.requests == []


def test_weather_returns_current_weather(client: TestClient) -> None:
    response = client.get("/weather", params={"city": "Prague,CZ"})

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Prague"
    assert body["temp"] == 21.5
    assert body["feelsLike"] == 20.5
    assert body["units"] == "metric"
    assert OPENWEATHER_KEY not in response.text


def test_units_are_passed_to_upstream(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    response = client.get("/weather", params={"city": "Prague,CZ", "units": "imperial"})

    assert response.status_code == 200
    assert response.json()["units"] == "imperial"
    assert fake_openweather.requests[0].url.params["units"] == "imperial"


def test_invalid_units_are_rejected(client: TestClient) -> None:
    assert client.get("/weather", params={"city": "Prague,CZ", "units": "kelvin"}).status_code == 422


def test_missing_city_is_rejected(client: TestClient) -> None:
    assert client.get("/weather").status_code == 422


def test_unknown_city_is_404(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    fake_openweather.unknown_cities.add("Atlantis")

    assert client.get("/weather", params={"city": "Atlantis"}).status_code == 404


def test_upstream_failure_is_502(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    fake_openweather.status_code = 500

    response = client.get("/weather", params={"city": "Prague,CZ"})

    assert response.status_code == 502
    assert OPENWEATHER_KEY not in response.text


def test_cache_is_per_city_and_units(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    client.get("/weather", params={"city": "Prague,CZ", "units": "metric"})
    client.get("/weather", params={"city": "Prague,CZ", "units": "metric"})
    client.get("/weather", params={"city": "Prague,CZ", "units": "imperial"})

    assert [r.url.params["units"] for r in fake_openweather.requests] == ["metric", "imperial"]
