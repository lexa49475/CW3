"""Тесты сохранения данных."""

from src.db import save_aircraft, save_country


def test_save_country(db_connection, country: dict) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)

    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT name, latitude FROM countries WHERE id = %s", (country_id,)
        )
        row = cursor.fetchone()

    assert row == ("Germany", 51.0)


def test_save_aircraft(db_connection, country: dict, aircraft: dict) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(db_connection, country_id, [aircraft])

    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM aircraft")
        count = cursor.fetchone()[0]

    assert count == 1


def test_aircraft_is_not_duplicated(
    db_connection, country: dict, aircraft: dict
) -> None:
    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(db_connection, country_id, [aircraft])
        save_aircraft(db_connection, country_id, [aircraft])

    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM aircraft")
        count = cursor.fetchone()[0]

    assert count == 1


def test_aircraft_with_new_time_is_saved(
    db_connection, country: dict, aircraft: dict
) -> None:
    new_aircraft = dict(aircraft)
    new_aircraft["snapshot_time"] = aircraft["snapshot_time"].replace(hour=13)

    with db_connection:
        country_id = save_country(db_connection, country)
        save_aircraft(db_connection, country_id, [aircraft, new_aircraft])

    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM aircraft")
        count = cursor.fetchone()[0]

    assert count == 2
