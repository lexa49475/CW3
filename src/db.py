"""Подключение к PostgreSQL, таблицы и сохранение данных."""

import psycopg2

from src.config import DB_CONFIG

SCHEMA = """
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    bbox_min_lat DOUBLE PRECISION NOT NULL,
    bbox_max_lat DOUBLE PRECISION NOT NULL,
    bbox_min_lon DOUBLE PRECISION NOT NULL,
    bbox_max_lon DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS aircraft (
    id SERIAL PRIMARY KEY,
    icao24 TEXT NOT NULL,
    callsign TEXT,
    origin_country TEXT,
    country_id INTEGER NOT NULL REFERENCES countries(id) ON DELETE CASCADE,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    baro_altitude DOUBLE PRECISION,
    geo_altitude DOUBLE PRECISION,
    velocity DOUBLE PRECISION,
    true_track DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,
    on_ground BOOLEAN,
    squawk TEXT,
    spi BOOLEAN,
    position_source INTEGER,
    snapshot_time TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (icao24, country_id, snapshot_time)
);
"""


def get_connection():
    """Открывает соединение с базой данных."""
    return psycopg2.connect(**DB_CONFIG)


def create_tables(connection) -> None:
    """Создаёт таблицы, если их ещё нет."""
    with connection, connection.cursor() as cursor:
        cursor.execute(SCHEMA)


def save_country(connection, country: dict) -> int:
    """Сохраняет страну и возвращает её id."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO countries (
                name, display_name, latitude, longitude,
                bbox_min_lat, bbox_max_lat, bbox_min_lon, bbox_max_lon
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE SET
                display_name = EXCLUDED.display_name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                bbox_min_lat = EXCLUDED.bbox_min_lat,
                bbox_max_lat = EXCLUDED.bbox_max_lat,
                bbox_min_lon = EXCLUDED.bbox_min_lon,
                bbox_max_lon = EXCLUDED.bbox_max_lon
            RETURNING id
            """,
            (
                country["name"],
                country["display_name"],
                country["latitude"],
                country["longitude"],
                country["bbox"][0],
                country["bbox"][1],
                country["bbox"][2],
                country["bbox"][3],
            ),
        )
        return cursor.fetchone()[0]


def save_aircraft(connection, country_id: int, aircraft: list) -> None:
    """Сохраняет самолёты страны."""
    with connection.cursor() as cursor:
        for item in aircraft:
            cursor.execute(
                """
                INSERT INTO aircraft (
                    icao24, callsign, origin_country, country_id,
                    longitude, latitude, baro_altitude, geo_altitude,
                    velocity, true_track, vertical_rate, on_ground,
                    squawk, spi, position_source, snapshot_time
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (icao24, country_id, snapshot_time) DO NOTHING
                """,
                (
                    item["icao24"],
                    item["callsign"],
                    item["origin_country"],
                    country_id,
                    item["longitude"],
                    item["latitude"],
                    item["baro_altitude"],
                    item["geo_altitude"],
                    item["velocity"],
                    item["true_track"],
                    item["vertical_rate"],
                    item["on_ground"],
                    item["squawk"],
                    item["spi"],
                    item["position_source"],
                    item["snapshot_time"],
                ),
            )
