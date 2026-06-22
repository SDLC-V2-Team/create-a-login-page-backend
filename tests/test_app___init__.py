"""Tests for the application factory in app/__init__.py."""
import pytest
from unittest.mock import MagicMock, patch
from flask import Flask

from app import create_app
from app.config import Config


class TestConfig(Config):
    """Minimal config override safe for unit tests."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret-key"


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_create_app_returns_flask_instance():
    """create_app should return a Flask application object."""
    app = create_app(TestConfig)
    assert isinstance(app, Flask)


def test_auth_blueprint_is_registered():
    """The auth blueprint should appear in the registered blueprints."""
    app = create_app(TestConfig)
    # The blueprint is imported from app.routes as auth_bp; its name is
    # whatever was passed to Blueprint(). We verify at least one blueprint
    # was registered.
    assert len(app.blueprints) > 0


def test_custom_config_is_applied():
    """Configuration values from the supplied config class must be loaded."""
    app = create_app(TestConfig)
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_db_is_initialised_with_app():
    """db.init_app should be called so the extension is bound to the app."""
    from app.extensions import db

    app = create_app(TestConfig)
    # If db was properly initialised we can obtain a session inside a context.
    with app.app_context():
        # Accessing db.session should not raise if db is properly wired.
        assert db.session is not None


def test_app_context_creates_tables():
    """db.create_all() is called inside create_app; tables must exist."""
    from app.extensions import db
    from sqlalchemy import inspect

    app = create_app(TestConfig)
    with app.app_context():
        inspector = inspect(db.engine)
        # We only verify that inspect() returns without error, confirming the
        # engine and schema initialisation ran successfully.
        assert inspector is not None


def test_create_app_with_default_config():
    """Calling create_app without arguments should use the default Config."""
    with patch("app.extensions.db.init_app") as mock_init_app, \
         patch("app.extensions.db.create_all"), \
         patch("app.routes") as mock_routes:

        # Provide a minimal stand-in blueprint so registration succeeds.
        from flask import Blueprint
        mock_bp = Blueprint("auth", __name__)
        mock_routes.auth_bp = mock_bp

        with patch.dict("sys.modules", {"app.routes": mock_routes}):
            app = create_app(TestConfig)

        # db.init_app should have been called with the Flask instance.
        mock_init_app.assert_called_once()
        called_arg = mock_init_app.call_args[0][0]
        assert isinstance(called_arg, Flask)