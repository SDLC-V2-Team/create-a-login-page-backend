"""Tests for app/extensions.py — shared SQLAlchemy singleton."""
import importlib

import pytest
from flask_sqlalchemy import SQLAlchemy


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_db():
    """Import and return the db object from app.extensions."""
    from app.extensions import db
    return db


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestDbSingleton:
    """Tests for the shared `db` SQLAlchemy instance."""

    def test_db_is_sqlalchemy_instance(self):
        """Happy path: db should be an instance of SQLAlchemy."""
        db = _get_db()
        assert isinstance(db, SQLAlchemy), (
            f"Expected db to be a SQLAlchemy instance, got {type(db)}"
        )

    def test_db_is_module_level_singleton(self):
        """Happy path: importing db twice should yield the exact same object."""
        from app.extensions import db as db1
        from app.extensions import db as db2
        assert db1 is db2, "db should be the same object across imports (singleton)"

    def test_db_same_object_after_reimport(self):
        """Edge case: reloading the module should still expose a SQLAlchemy db."""
        import app.extensions as ext_module
        reloaded = importlib.reload(ext_module)
        assert isinstance(reloaded.db, SQLAlchemy), (
            "After module reload, db should still be a SQLAlchemy instance"
        )

    def test_db_not_bound_to_engine_without_app(self):
        """Edge case: without a Flask app context, db.engine should not be accessible."""
        db = _get_db()
        # Accessing db.engine without an app context should raise RuntimeError
        with pytest.raises(RuntimeError):
            _ = db.engine

    def test_db_session_requires_app_context(self):
        """Error path: using db.session outside an app context should raise RuntimeError."""
        db = _get_db()
        with pytest.raises(RuntimeError):
            # Attempting to use the session without an app context must raise
            db.session.execute(db.text("SELECT 1"))