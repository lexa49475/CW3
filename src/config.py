"""Настройки проекта."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Страны, по которым собираем самолёты. Критерий ТЗ — минимум 10 стран.
COUNTRIES: tuple[str, ...] = (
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
)

DEFAULT_REQUEST_TIMEOUT = 30


class ConfigError(ValueError):
    """Ошибка в настройках подключения или окружения."""


def _required(env: Mapping[str, str], name: str) -> str:
    """Возвращает обязательное значение переменной окружения."""
    value = env.get(name, "").strip()
    if not value:
        raise ConfigError(f"Не задана переменная окружения {name}")
    return value


@dataclass(frozen=True)
class Settings:
    """Параметры подключения к PostgreSQL и внешним API."""

    db_name: str
    db_user: str
    db_password: str = ""
    db_host: str = "localhost"
    db_port: int = 5432
    opensky_client_id: str | None = None
    opensky_client_secret: str | None = None
    request_timeout: int = DEFAULT_REQUEST_TIMEOUT

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Собирает настройки из окружения и файла .env."""
        if env is None:
            load_dotenv(BASE_DIR / ".env")
            env = os.environ

        port_raw = env.get("POSTGRES_PORT", "5432").strip() or "5432"
        try:
            port = int(port_raw)
        except ValueError as exc:
            raise ConfigError(f"POSTGRES_PORT должен быть числом, получено: {port_raw}") from exc
        if not 1 <= port <= 65535:
            raise ConfigError(f"POSTGRES_PORT вне диапазона 1..65535: {port}")

        client_id = env.get("OPENSKY_CLIENT_ID", "").strip() or None
        client_secret = env.get("OPENSKY_CLIENT_SECRET", "").strip() or None
        if bool(client_id) != bool(client_secret):
            raise ConfigError("OPENSKY_CLIENT_ID и OPENSKY_CLIENT_SECRET нужно задать вместе")

        return cls(
            db_name=_required(env, "POSTGRES_DB"),
            db_user=_required(env, "POSTGRES_USER"),
            db_password=env.get("POSTGRES_PASSWORD", ""),
            db_host=env.get("POSTGRES_HOST", "localhost").strip() or "localhost",
            db_port=port,
            opensky_client_id=client_id,
            opensky_client_secret=client_secret,
            request_timeout=int(env.get("REQUEST_TIMEOUT", DEFAULT_REQUEST_TIMEOUT)),
        )

    @property
    def db_kwargs(self) -> dict[str, str | int]:
        """Параметры для psycopg2.connect."""
        return {
            "dbname": self.db_name,
            "user": self.db_user,
            "password": self.db_password,
            "host": self.db_host,
            "port": self.db_port,
        }
