from collections.abc import Callable

from fastapi.testclient import TestClient

from conftest import ADMIN_TOKEN, FakeOpenWeather

AUTH = {"Authorization": f"Bearer {ADMIN_TOKEN}"}


def names(client: TestClient) -> list[str]:
    return [city["name"] for city in client.get("/cities").json()]


def test_lists_seeded_cities_with_weather_and_search_counts(client: TestClient) -> None:
    client.get("/weather", params={"city": "Prague,CZ"})

    cities = client.get("/cities").json()

    assert [c["name"] for c in cities] == ["Prague,CZ", "Barcelona,ES", "Banff,CA", "Dubai,AE"]
    assert cities[0]["searches"] == 1
    assert cities[0]["weather"]["name"] == "Prague"


def test_city_without_weather_is_still_listed(client: TestClient, fake_openweather: FakeOpenWeather) -> None:
    fake_openweather.unknown_cities.add("Banff,CA")

    banff = client.get("/cities").json()[2]

    assert banff["name"] == "Banff,CA"
    assert banff["weather"] is None


def test_add_city(client: TestClient) -> None:
    response = client.post("/cities", json={"name": "Brno,CZ"})

    assert response.status_code == 201
    assert response.json()["name"] == "Brno,CZ"
    assert "Brno,CZ" in names(client)


def test_sql_is_stored_literally(client: TestClient) -> None:
    payload = "x'); DROP TABLE cities;--"

    assert client.post("/cities", json={"name": payload}).status_code == 201
    assert payload in names(client)


def test_blank_name_is_rejected(client: TestClient) -> None:
    assert client.post("/cities", json={"name": "   "}).status_code == 422


def test_duplicate_city_is_409(client: TestClient) -> None:
    assert client.post("/cities", json={"name": "prague,cz"}).status_code == 409


def test_delete_requires_admin_token(client: TestClient) -> None:
    city_id = client.get("/cities").json()[0]["id"]

    assert client.delete(f"/cities/{city_id}").status_code == 401
    assert client.delete(f"/cities/{city_id}", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert client.delete(f"/cities/{city_id}", params={"token": ADMIN_TOKEN}).status_code == 401
    assert "Prague,CZ" in names(client)


def test_delete_with_admin_token(client: TestClient) -> None:
    city_id = client.get("/cities").json()[0]["id"]

    assert client.delete(f"/cities/{city_id}", headers=AUTH).status_code == 204
    assert "Prague,CZ" not in names(client)


def test_delete_unknown_city_is_404(client: TestClient) -> None:
    assert client.delete("/cities/9999", headers=AUTH).status_code == 404


def test_delete_is_disabled_without_configured_token(make_client: Callable[..., TestClient]) -> None:
    client = make_client(admin_token=None)

    assert client.delete("/cities/1", headers=AUTH).status_code == 403
