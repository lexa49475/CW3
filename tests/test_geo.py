"""Тесты клиента Nominatim."""

import pytest
import requests
import responses

from src.config import NOMINATIM_URL
from src.geo import get_country


@responses.activate
def test_get_country() -> None:
    responses.get(
        NOMINATIM_URL,
        json=[
            {
                "display_name": "Germany",
                "lat": "51.0",
                "lon": "10.0",
                "boundingbox": ["47.27", "55.05", "5.87", "15.04"],
            }
        ],
    )

    country = get_country("Germany")

    assert country["name"] == "Germany"
    assert country["latitude"] == 51.0
    assert country["longitude"] == 10.0
    assert country["bbox"] == [47.27, 55.05, 5.87, 15.04]


@responses.activate
def test_country_not_found() -> None:
    responses.get(NOMINATIM_URL, json=[])

    with pytest.raises(ValueError):
        get_country("Atlantis")


@responses.activate
def test_nominatim_error() -> None:
    responses.get(NOMINATIM_URL, status=500)

    with pytest.raises(requests.HTTPError):
        get_country("Germany")
