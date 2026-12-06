"""Тесты DBManager."""

from src.db import save_aircraft, save_country
from src.manager import DBManager


def test_countries_and_aeroplanes_count(
    db_connection, country: dict, aircraft: dict
) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(
            db_connection,
            country_id,
            [
                aircraft,
                dict(aircraft, icao24="def456"),
                dict(aircraft, icao24="ghi789"),
            ],
        )
        save_country(
            db_connection,
            dict(country, name="France", display_name="France"),
        )

    manager = DBManager(connection=db_connection)
    rows = manager.get_countries_and_aeroplanes_count()
    result = {row["name"]: row["aeroplanes_count"] for row in rows}

    assert result == {"France": 0, "Germany": 3}


def test_get_all_aeroplanes(
    db_connection, country: dict, aircraft: dict
) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(db_connection, country_id, [aircraft])

    manager = DBManager(connection=db_connection)
    rows = manager.get_all_aeroplanes()

    assert len(rows) == 1
    assert rows[0]["callsign"] == "ACA123"
    assert rows[0]["country"] == "Germany"


def test_get_avg_speed(db_connection, country: dict, aircraft: dict) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(
            db_connection,
            country_id,
            [
                dict(aircraft, icao24="one", velocity=100.0),
                dict(aircraft, icao24="two", velocity=200.0),
                dict(aircraft, icao24="three", velocity=300.0),
                dict(aircraft, icao24="four", velocity=50.0, on_ground=True),
            ],
        )

    manager = DBManager(connection=db_connection)

    assert manager.get_avg_speed() == 200.0


def test_get_aeroplanes_with_higher_speed(
    db_connection, country: dict, aircraft: dict
) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(
            db_connection,
            country_id,
            [
                dict(aircraft, icao24="one", callsign="LOW", velocity=100.0),
                dict(aircraft, icao24="two", callsign="HIGH", velocity=300.0),
            ],
        )

    manager = DBManager(connection=db_connection)
    rows = manager.get_aeroplanes_with_higher_speed()

    assert len(rows) == 1
    assert rows[0]["callsign"] == "HIGH"


def test_get_aeroplanes_with_keyword(
    db_connection, country: dict, aircraft: dict
) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(
            db_connection,
            country_id,
            [
                dict(aircraft, icao24="one", callsign="ACA123"),
                dict(aircraft, icao24="two", callsign="DLH456"),
            ],
        )

    manager = DBManager(connection=db_connection)

    assert len(manager.get_aeroplanes_with_keyword("aca")) == 1
    assert manager.get_aeroplanes_with_keyword("") == []
