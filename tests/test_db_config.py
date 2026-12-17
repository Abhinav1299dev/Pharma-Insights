"""Tests for the PostgreSQL connection settings in db_config.py."""
from sqlalchemy.engine import make_url

import db_config


def test_url_uses_the_configured_settings(monkeypatch):
    monkeypatch.setattr(db_config, "DB_USER", "analyst")
    monkeypatch.setattr(db_config, "DB_PASSWORD", "secret")
    monkeypatch.setattr(db_config, "DB_HOST", "db.local")
    monkeypatch.setattr(db_config, "DB_PORT", "6543")
    monkeypatch.setattr(db_config, "DB_NAME", "warehouse")

    url = db_config.get_db_url()

    assert url.drivername == "postgresql+psycopg2"
    assert (url.username, url.password, url.host, url.port, url.database) == (
        "analyst", "secret", "db.local", 6543, "warehouse",
    )


def test_special_characters_in_password_survive_a_round_trip(monkeypatch):
    password = "p@ss:w/rd#1"
    monkeypatch.setattr(db_config, "DB_PASSWORD", password)

    rendered = db_config.get_db_url().render_as_string(hide_password=False)
    parsed = make_url(rendered)

    assert parsed.password == password
    assert parsed.host == db_config.DB_HOST
    assert parsed.database == db_config.DB_NAME
