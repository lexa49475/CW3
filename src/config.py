"""Настройки проекта."""

import os

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "dbname": os.getenv("POSTGRES_DB", "airspace"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", ""),
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
}

COUNTRIES = [
    "Germany",
    "France",
    "Spain",
    "Italy",
    "United Kingdom",
    "Poland",
    "Netherlands",
    "Austria",
    "Switzerland",
    "Belgium",
]

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENSKY_URL = "https://opensky-network.org/api/states/all"
USER_AGENT = "skypro-project-3"
