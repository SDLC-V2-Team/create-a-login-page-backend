"""Tests for app/routes.py – auth blueprint (REQ-001)."""
import pytest
from unittest.mock import MagicMock, patch

from flask import Flask, session


# ---------------------------------------------------------------------------
# App / blueprint fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def app():
    """Create a minimal Flask application that registers auth_bp."""
    flask_app = Flask(__name__, template_folder="templates")
    flask_app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False,
    )

    # Register blueprint — import here so patching happens before first use
    from app.routes import auth_bp
    flask_app.register_blueprint(auth_bp)

    # Provide stub templates so render_template doesn't raise
    import os
    os.makedirs("templates", exist_ok=True)
    for tpl in ("login.html", "dashboard.html"):
        path = os.path.join("templates", tpl)
        if not os.path.exists(path):
            with open(path, "w") as fh:
                fh.write(f"<html>{tpl}</html>")

    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_user(user_id=1, username="alice", password_ok=True):
    user = MagicMock()
    user.id = user_id
    user.username = username
    user.check_password.return_value = password_ok
    return user


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestIndexRedirect:
    """edge_case_index_redirect – GET / should redirect to /login."""

    def test_root_redirects_to_login(self, client):
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


class TestLoginPage:
    """happy_path_login – successful credential validation stores session."""

    def test_get_login_renders_form(self, client):
        response = client.get("/login")
        assert response.status_code == 200
        # Template was rendered (stub content present)
        assert b"login.html" in response.data

    @patch("app.routes.User")
    def test_post_valid_credentials_redirects_to_dashboard(self, mock_user_cls, client):
        user = _make_user()
        mock_user_cls.query.filter_by.return_value.first.return_value = user

        with patch("app.routes.LoginForm") as mock_form_cls:
            form_instance = MagicMock()
            form_instance.validate_on_submit.return_value = True
            form_instance.username.data = "alice"
            form_instance.password.data = "secret"
            mock_form_cls.return_value = form_instance

            response = client.post("/login", data={}, follow_redirects=False)

        assert response.status_code == 302
        assert "/dashboard" in response.headers["Location"]

    @patch("app.routes.User")
    def test_post_invalid_credentials_stays_on_login(self, mock_user_cls, client):
        """error_path_invalid_credentials – bad password keeps user on login."""
        user = _make_user(password_ok=False)
        mock_user_cls.query.filter_by.return_value.first.return_value = user

        with patch("app.routes.LoginForm") as mock_form_cls:
            form_instance = MagicMock()
            form_instance.validate_on_submit.return_value = True
            form_instance.username.data = "alice"
            form_instance.password.data = "wrong"
            mock_form_cls.return_value = form_instance

            response = client.post("/login", follow_redirects=False)

        # Should re-render the login template, not redirect
        assert response.status_code == 200
        assert b"login.html" in response.data


class TestDashboard:
    """happy_path_dashboard & edge_case_dashboard_unauthenticated."""

    @patch("app.routes.User")
    def test_authenticated_user_sees_dashboard(self, mock_user_cls, client):
        user = _make_user()
        mock_user_cls.query.get.return_value = user

        with client.session_transaction() as sess:
            sess["user_id"] = 1

        response = client.get("/dashboard")
        assert response.status_code == 200
        assert b"dashboard.html" in response.data

    def test_unauthenticated_user_redirected_to_login(self, client):
        """edge_case_dashboard_unauthenticated – no session → redirect."""
        response = client.get("/dashboard", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


class TestLogout:
    """happy_path_logout – clears session and redirects to login."""

    def test_logout_clears_session_and_redirects(self, client):
        with client.session_transaction() as sess:
            sess["user_id"] = 1

        response = client.post("/logout", follow_redirects=False)

        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

        # Verify session was cleared
        with client.session_transaction() as sess:
            assert "user_id" not in sess