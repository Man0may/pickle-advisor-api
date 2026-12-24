"""Tests for the HTTP endpoints. The weather API is faked, so no network is needed."""
import pytest
import requests

from app import main


class FakeResponse:
    def __init__(self, current):
        self._current = current

    def raise_for_status(self):
        pass

    def json(self):
        return {"current": self._current}


@pytest.fixture
def client():
    return main.app.test_client()


def test_index_describes_the_service(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "usage" in response.get_json()


def test_health_reports_healthy(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_score_returns_score_and_weather(client, monkeypatch):
    sent = {}

    def fake_get(url, params, timeout):
        sent.update(params)
        return FakeResponse(
            {
                "temperature_2m": 74.1,
                "wind_speed_10m": 6.2,
                "precipitation_probability": 10,
                "dew_point_2m": 61.3,
            }
        )

    monkeypatch.setattr(main.requests, "get", fake_get)
    response = client.get("/score?latitude=38.89&longitude=-77.03")
    body = response.get_json()

    assert response.status_code == 200
    assert body["playability_score"] == 9.6
    assert body["weather"]["wind_mph"] == 6.2
    assert body["location"] == {"latitude": 38.89, "longitude": -77.03}
    assert (sent["latitude"], sent["longitude"]) == (38.89, -77.03)


@pytest.mark.parametrize(
    "query", ["", "?latitude=38.89", "?longitude=-77.03", "?latitude=abc&longitude=-77.03"]
)
def test_score_rejects_bad_coordinates(client, query):
    response = client.get("/score" + query)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_score_returns_502_when_weather_api_fails(client, monkeypatch):
    def failing_get(*args, **kwargs):
        raise requests.ConnectionError("no connection")

    monkeypatch.setattr(main.requests, "get", failing_get)
    response = client.get("/score?latitude=38.89&longitude=-77.03")
    assert response.status_code == 502
