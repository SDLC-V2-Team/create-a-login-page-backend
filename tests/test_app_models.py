"""Tests for app/models.py — User model with bcrypt password helpers."""
import pytest
from unittest.mock import patch, MagicMock


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def user(monkeypatch):
    """Return a User instance without a real DB connection."""
    # Patch db.Model so SQLAlchemy metadata is not required
    mock_model = type("Model", (), {})

    with patch("app.extensions.db") as mock_db:
        mock_db.Model = mock_model
        mock_db.Column = MagicMock(return_value=None)
        mock_db.Integer = MagicMock()
        mock_db.String = MagicMock(return_value=MagicMock())
        mock_db.DateTime = MagicMock()

        # Re-import after patching
        import importlib
        import app.models as models_module

        # Build a plain User-like object to avoid full SQLAlchemy setup
        class _User:
            username = "testuser"
            password_hash = None

            set_password = models_module.User.set_password
            check_password = models_module.User.check_password

        return _User()


# ---------------------------------------------------------------------------
# Alternatively, use a simpler approach: import User directly and test
# the methods by calling them with a lightweight stub object.
# ---------------------------------------------------------------------------

def _make_stub():
    """Create a minimal stub that mimics User without SQLAlchemy."""
    import app.models as m

    class Stub:
        username = "alice"
        password_hash = None

        set_password = m.User.set_password
        check_password = m.User.check_password

    return Stub()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestUserSetPassword:
    def test_set_password_stores_hash(self):
        """set_password must store a non-empty hash, not the plaintext."""
        with patch("app.models.hash_password", return_value="$2b$hashed") as mock_hash:
            stub = _make_stub()
            stub.set_password(stub, "mysecret")
            mock_hash.assert_called_once_with("mysecret")
            assert stub.password_hash == "$2b$hashed"

    def test_set_password_hash_is_not_plaintext(self):
        """password_hash must differ from the original plaintext."""
        with patch("app.models.hash_password", return_value="$2b$somehash"):
            stub = _make_stub()
            stub.set_password(stub, "plaintext123")
            assert stub.password_hash != "plaintext123"


class TestUserCheckPassword:
    def test_check_password_returns_true_for_correct_password(self):
        """check_password returns True when plaintext matches the stored hash."""
        with patch("app.models.hash_password", return_value="$2b$correct"):
            stub = _make_stub()
            stub.set_password(stub, "correct_pass")

        with patch("app.models.verify_password", return_value=True) as mock_verify:
            result = stub.check_password(stub, "correct_pass")
            mock_verify.assert_called_once_with("correct_pass", "$2b$correct")
            assert result is True

    def test_check_password_returns_false_for_wrong_password(self):
        """check_password returns False when plaintext does not match."""
        with patch("app.models.hash_password", return_value="$2b$correct"):
            stub = _make_stub()
            stub.set_password(stub, "correct_pass")

        with patch("app.models.verify_password", return_value=False) as mock_verify:
            result = stub.check_password(stub, "wrong_pass")
            mock_verify.assert_called_once_with("wrong_pass", "$2b$correct")
            assert result is False

    def test_check_password_empty_string(self):
        """check_password handles an empty string plaintext gracefully."""
        with patch("app.models.hash_password", return_value="$2b$emptyhash"):
            stub = _make_stub()
            stub.set_password(stub, "")

        with patch("app.models.verify_password", return_value=False):
            result = stub.check_password(stub, "")
            assert result is False


class TestUserAttributes:
    def test_user_model_has_expected_columns(self):
        """User class exposes the expected column attributes."""
        import app.models as m
        assert hasattr(m.User, "id")
        assert hasattr(m.User, "username")
        assert hasattr(m.User, "password_hash")
        assert hasattr(m.User, "created_at")
        assert hasattr(m.User, "set_password")
        assert hasattr(m.User, "check_password")