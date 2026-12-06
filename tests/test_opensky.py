"""Тесты клиента OpenSky."""

import pytest
import requests
import responses

from src.config import OPENSKY_URL
from src.opensky import get_aircraft


@responses.activate
def test_get_aircraft(country: dict) -> None:
    responses.get(
        OPENSKY_URL,
        json={
            "time": 1767272400,
            "states": [
                [
                    "abc123",
                    "ACA123 ",
                    "Germany",
                    1767272400,
                    1767272400,
                    13.4,
                    52.5,
                    10000.0,
                    False,
                    250.0,
                    90.0,
                    0.0,
                    None,
                    10200.0,
                    "1234",
                    False,
                    0,
                ],
                ["bad"],
            ],
        },
    )

    aircraft = get_aircraft(country)

    assert len(aircraft) == 1
    assert aircraft[0]["icao24"] == "abc123"
    assert aircraft[0]["callsign"] == "ACA123"
    assert aircraft[0]["longitude"] == 13.4
    assert aircraft[0]["velocity"] == 250.0
    assert aircraft[0]["snapshot_time"].tzinfo is not None


@responses.activate
def test_no_aircraft(country: dict) -> None:
    responses.get(OPENSKY_URL, json={"time": 1767272400, "states": None})

    assert get_aircraft(country) == []


@responses.activate
def test_opensky_error(country: dict) -> None:
    responses.get(OPENSKY_URL, status=500)

    with pytest.raises(requests.HTTPError):
        get_aircraft(country)
