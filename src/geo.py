"""Клиент Nominatim: координаты и bounding box страны."""

import requests

from src.config import NOMINATIM_URL, USER_AGENT


def get_country(name: str) -> dict:
    """Возвращает координаты страны и её bounding box."""
    response = requests.get(
        NOMINATIM_URL,
        params={"q": name, "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )
    response.raise_for_status()

    data = response.json()
    if not data:
        raise ValueError(f"Страна не найдена: {name}")

    item = data[0]
    bbox = [float(value) for value in item["boundingbox"]]

    return {
        "name": name,
        "display_name": item["display_name"],
        "latitude": float(item["lat"]),
        "longitude": float(item["lon"]),
        "bbox": bbox,
    }
