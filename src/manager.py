"""Класс DBManager с отчётами по базе данных."""

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import DB_CONFIG


class DBManager:
    """Выполняет запросы к базе данных."""

    def __init__(self, connection=None):
        self.connection = connection or psycopg2.connect(**DB_CONFIG)

    def get_countries_and_aeroplanes_count(self) -> list:
        """Возвращает страны и количество самолётов в каждой."""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT c.name, COUNT(DISTINCT a.icao24) AS aeroplanes_count
                FROM countries c
                LEFT JOIN aircraft a ON a.country_id = c.id
                GROUP BY c.id, c.name
                ORDER BY c.name
                """
            )
            return cursor.fetchall()

    def get_all_aeroplanes(self) -> list:
        """Возвращает все самолёты с информацией о стране."""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT
                    a.icao24,
                    a.callsign,
                    a.origin_country,
                    c.name AS country,
                    a.longitude,
                    a.latitude,
                    a.baro_altitude,
                    a.geo_altitude,
                    a.velocity,
                    a.true_track,
                    a.vertical_rate,
                    a.on_ground,
                    a.squawk,
                    a.snapshot_time
                FROM aircraft a
                JOIN countries c ON c.id = a.country_id
                ORDER BY a.id
                """
            )
            return cursor.fetchall()

    def get_avg_speed(self):
        """Возвращает среднюю скорость самолётов в воздухе."""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT AVG(velocity) AS avg_speed
                FROM aircraft
                WHERE velocity IS NOT NULL AND on_ground = FALSE
                """
            )
            return cursor.fetchone()["avg_speed"]

    def get_aeroplanes_with_higher_speed(self) -> list:
        """Возвращает самолёты, летящие быстрее средней скорости."""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT
                    a.icao24,
                    a.callsign,
                    a.origin_country,
                    c.name AS country,
                    a.velocity,
                    a.baro_altitude,
                    a.on_ground
                FROM aircraft a
                JOIN countries c ON c.id = a.country_id
                WHERE a.velocity > (
                    SELECT AVG(velocity)
                    FROM aircraft
                    WHERE velocity IS NOT NULL AND on_ground = FALSE
                )
                ORDER BY a.velocity DESC
                """
            )
            return cursor.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list:
        """Возвращает самолёты, в позывном которых есть keyword."""
        if not keyword:
            return []

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT
                    a.icao24,
                    a.callsign,
                    a.origin_country,
                    c.name AS country,
                    a.velocity,
                    a.baro_altitude
                FROM aircraft a
                JOIN countries c ON c.id = a.country_id
                WHERE a.callsign ILIKE %s
                ORDER BY a.callsign
                """,
                (f"%{keyword}%",),
            )
            return cursor.fetchall()

    def close(self) -> None:
        """Закрывает соединение."""
        self.connection.close()
