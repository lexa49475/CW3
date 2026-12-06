import pytest

from src.config import ConfigError, Settings


def make_env(**overrides: str) -> dict[str, str]:
    env = {
        "POSTGRES_DB": "airspace",
        "POSTGRES_USER": "postgres",
        "POSTGRES_PASSWORD": "secret",
        "POSTGRES_HOST": "localhost",
        "POSTGRES_PORT": "5432",
    }
    env.update(overrides)
    return env


def test_settings_from_env() -> None:
    settings = Settings.from_env(make_env())

    assert settings.db_name == "airspace"
    assert settings.db_user == "postgres"
    assert settings.db_password == "secret"
    assert settings.db_port == 5432
    assert settings.db_kwargs["dbname"] == "airspace"


def test_settings_defaults() -> None:
    settings = Settings.from_env({"POSTGRES_DB": "airspace", "POSTGRES_USER": "postgres"})

    assert settings.db_host == "localhost"
    assert settings.db_port == 5432
    assert settings.db_password == ""
    assert settings.opensky_client_id is None


def test_settings_opensky_credentials() -> None:
    settings = Settings.from_env(make_env(OPENSKY_CLIENT_ID="client", OPENSKY_CLIENT_SECRET="secret"))

    assert settings.opensky_client_id == "client"
    assert settings.opensky_client_secret == "secret"


def test_settings_opensky_credentials_must_be_pair() -> None:
    with pytest.raises(ConfigError, match="нужно задать вместе"):
        Settings.from_env(make_env(OPENSKY_CLIENT_ID="client"))


def test_settings_requires_database_name() -> None:
    with pytest.raises(ConfigError, match="POSTGRES_DB"):
        Settings.from_env({"POSTGRES_USER": "postgres"})


def test_settings_validates_port() -> None:
    with pytest.raises(ConfigError, match="должен быть числом"):
        Settings.from_env(make_env(POSTGRES_PORT="abc"))

    with pytest.raises(ConfigError, match="вне диапазона"):
        Settings.from_env(make_env(POSTGRES_PORT="70000"))
