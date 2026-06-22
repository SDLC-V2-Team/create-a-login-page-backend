"""Tests for app/config.py — Config class."""
import importlib
import os
import sys

import pytest


def reload_config():
    """Force a fresh import of app.config so env-var changes take effect."""
    if "app.config" in sys.modules:
        del sys.modules["app.config"]
    if "app" in sys.modules:
        # Only remove if it was added solely by our import chain
        pass
    import app.config as cfg
    return cfg


class TestConfigDefaults:
    """Happy-path: default values when no environment variables are set."""

    def test_default_secret_key(self, monkeypatch):
        monkeypatch.delenv("SECRET_KEY", raising=False)
        cfg = reload_config()
        assert cfg.Config.SECRET_KEY == "change-me-in-production"

    def test_default_database_url(self, monkeypatch):
        monkeypatch.delenv("DATABASE_URL", raising=False)
        cfg = reload_config()
        assert cfg.Config.SQLALCHEMY_DATABASE_URI == (
            "postgresql://login_user:login_pass@localhost:5432/login_db"
        )

    def test_track_modifications_is_false(self, monkeypatch):
        cfg = reload_config()
        assert cfg.Config.SQLALCHEMY_TRACK_MODIFICATIONS is False


class TestConfigFromEnvironment:
    """Happy-path: values are correctly read from environment variables."""

    def test_secret_key_from_env(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", "super-secret-key-123")
        cfg = reload_config()
        assert cfg.Config.SECRET_KEY == "super-secret-key-123"

    def test_database_url_from_env(self, monkeypatch):
        custom_dsn = "postgresql://user:pass@db-host:5432/mydb"
        monkeypatch.setenv("DATABASE_URL", custom_dsn)
        cfg = reload_config()
        assert cfg.Config.SQLALCHEMY_DATABASE_URI == custom_dsn

    def test_debug_true_when_flask_debug_is_one(self, monkeypatch):
        monkeypatch.setenv("FLASK_DEBUG", "1")
        cfg = reload_config()
        assert cfg.Config.DEBUG is True


class TestConfigDebugFlag:
    """Edge-cases around the DEBUG flag conversion."""

    def test_debug_false_when_flask_debug_is_zero(self, monkeypatch):
        monkeypatch.setenv("FLASK_DEBUG", "0")
        cfg = reload_config()
        assert cfg.Config.DEBUG is False

    def test_debug_false_when_flask_debug_is_true_string(self, monkeypatch):
        # Only the literal string "1" should activate DEBUG
        monkeypatch.setenv("FLASK_DEBUG", "true")
        cfg = reload_config()
        assert cfg.Config.DEBUG is False

    def test_debug_false_when_flask_debug_not_set(self, monkeypatch):
        monkeypatch.delenv("FLASK_DEBUG", raising=False)
        cfg = reload_config()
        assert cfg.Config.DEBUG is False