"""Общие фикстуры для тестов."""

from datetime import datetime, timezone

import psycopg2
import pytest
from psycopg2 import sql

from src.config import DB_CONFIG
from src.db import create_tables


@pytest.fixture(scope="session")
def test_db_config():
    """Создаёт отдельную базу для тестов."""
    config = dict(DB_CONFIG)
    config["dbname"] = "airspace_test"

    admin_config = dict(DB_CONFIG)
    admin_config["dbname"] = "postgres"
    admin = psycopg2.connect(**admin_config)
    admin.autocommit = True

    with admin.cursor() as cursor:
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", ("airspace_test",)
        )
        if cursor.fetchone() is None:
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier("airspace_test"))
            )

    admin.close()
    return config


@pytest.fixture
def db_connection(test_db_config):
    """Открывает тестовую базу и очищает таблицы."""
    connection = psycopg2.connect(**test_db_config)
    create_tables(connection)

    with connection, connection.cursor() as cursor:
        cursor.execute("TRUNCATE aircraft, countries RESTART IDENTITY CASCADE")

    yield connection
    connection.close()


@pytest.fixture
def country() -> dict:
    """Тестовая страна."""
    return {
        "name": "Germany",
        "display_name": "Germany",
        "latitude": 51.0,
        "longitude": 10.0,
        "bbox": [47.27, 55.05, 5.87, 15.04],
    }


@pytest.fixture
def aircraft() -> dict:
    """Тестовый самолёт."""
    return {
        "icao24": "abc123",
        "callsign": "ACA123",
        "origin_country": "Germany",
        "longitude": 13.4,
        "latitude": 52.5,
        "baro_altitude": 10000.0,
        "geo_altitude": 10200.0,
        "velocity": 250.0,
        "true_track": 90.0,
        "vertical_rate": 0.0,
        "on_ground": False,
        "squawk": "1234",
        "spi": False,
        "position_source": 0,
        "snapshot_time": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
    }
