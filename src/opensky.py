"""Клиент OpenSky: самолёты в воздушном пространстве страны."""

from datetime import datetime, timezone

import requests

from src.config import OPENSKY_URL, USER_AGENT


def get_aircraft(country: dict) -> list:
    """Возвращает список самолётов в bounding box страны."""
    bbox = country["bbox"]
    response = requests.get(
        OPENSKY_URL,
        params={
            "lamin": bbox[0],
            "lomin": bbox[2],
            "lamax": bbox[1],
            "lomax": bbox[3],
        },
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )
    response.raise_for_status()

    data = response.json()
    states = data.get("states") or []
    snapshot_time = datetime.fromtimestamp(data["time"], tz=timezone.utc)

    aircraft = []
    for state in states:
        if len(state) < 17 or state[5] is None or state[6] is None:
            continue

        aircraft.append(
            {
                "icao24": state[0],
                "callsign": (state[1] or "").strip(),
                "origin_country": state[2],
                "longitude": state[5],
                "latitude": state[6],
                "baro_altitude": state[7],
                "geo_altitude": state[13],
                "velocity": state[9],
                "true_track": state[10],
                "vertical_rate": state[11],
                "on_ground": state[8],
                "squawk": state[14],
                "spi": state[15],
                "position_source": state[16],
                "snapshot_time": snapshot_time,
            }
        )

    return aircraft
