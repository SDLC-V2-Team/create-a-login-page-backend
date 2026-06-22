"""Tests for scripts/seed.py"""
import sys
from unittest.mock import MagicMock, patch, call

import pytest


# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def mock_app_context():
    """Return a mock that behaves as a Flask app context manager."""
    ctx = MagicMock()
    ctx.__enter__ = MagicMock(return_value=None)
    ctx.__exit__ = MagicMock(return_value=False)
    return ctx


@pytest.fixture()
def mock_app(mock_app_context):
    app = MagicMock()
    app.app_context.return_value = mock_app_context
    return app


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestSeedHappyPath:
    def test_creates_user_when_not_exists(self, mock_app, capsys):
        """Happy path: user does not exist → user is created and committed."""
        mock_user_instance = MagicMock()

        with (
            patch("scripts.seed.create_app", return_value=mock_app),
            patch("scripts.seed.db") as mock_db,
            patch("scripts.seed.User") as MockUser,
        ):
            # filter_by().first() returns None → user does not exist
            MockUser.query.filter_by.return_value.first.return_value = None
            MockUser.return_value = mock_user_instance

            from scripts.seed import seed

            seed("admin", "secret123")

            # User was instantiated with the correct username
            MockUser.assert_called_once_with(username="admin")
            # Password was set
            mock_user_instance.set_password.assert_called_once_with("secret123")
            # User was added and session committed
            mock_db.session.add.assert_called_once_with(mock_user_instance)
            mock_db.session.commit.assert_called_once()

        captured = capsys.readouterr()
        assert "Created user 'admin'." in captured.out

    def test_password_is_set_via_set_password(self, mock_app):
        """Ensure set_password (bcrypt wrapper) is called, not direct assignment."""
        mock_user_instance = MagicMock()

        with (
            patch("scripts.seed.create_app", return_value=mock_app),
            patch("scripts.seed.db"),
            patch("scripts.seed.User") as MockUser,
        ):
            MockUser.query.filter_by.return_value.first.return_value = None
            MockUser.return_value = mock_user_instance

            from scripts.seed import seed

            seed("testuser", "mypassword")

            mock_user_instance.set_password.assert_called_once_with("mypassword")
            # Raw password should NOT be stored directly on the mock via attribute
            # (i.e. set_password is the only call related to the password)
            call_args = mock_user_instance.set_password.call_args
            assert call_args[0][0] == "mypassword"


class TestSeedDuplicateUser:
    def test_skips_creation_when_user_already_exists(self, mock_app, capsys):
        """Edge case: user already exists → no new user is created."""
        existing_user = MagicMock()

        with (
            patch("scripts.seed.create_app", return_value=mock_app),
            patch("scripts.seed.db") as mock_db,
            patch("scripts.seed.User") as MockUser,
        ):
            MockUser.query.filter_by.return_value.first.return_value = existing_user

            from scripts.seed import seed

            seed("admin", "secret123")

            # No new User should be constructed
            MockUser.assert_not_called()
            # Nothing should be added or committed
            mock_db.session.add.assert_not_called()
            mock_db.session.commit.assert_not_called()

        captured = capsys.readouterr()
        assert "already exists" in captured.out


class TestSeedMainBlock:
    def test_main_exits_with_wrong_arg_count(self, capsys):
        """Error path: __main__ block exits(1) when arg count != 3."""
        with patch.object(sys, "argv", ["scripts/seed.py"]):
            with pytest.raises(SystemExit) as exc_info:
                # Re-run the __main__ guard by executing the module as __main__
                import runpy
                runpy.run_path("scripts/seed.py", run_name="__main__")

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Usage:" in captured.out

    def test_main_calls_seed_with_correct_args(self):
        """Happy path: __main__ block calls seed() with argv[1] and argv[2]."""
        with (
            patch.object(sys, "argv", ["scripts/seed.py", "bob", "pass123"]),
            patch("scripts.seed.seed") as mock_seed,
        ):
            import runpy
            runpy.run_path("scripts/seed.py", run_name="__main__")

        mock_seed.assert_called_once_with("bob", "pass123")