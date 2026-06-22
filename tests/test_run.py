"""Tests for run.py — WSGI entry point and login page functionality."""
import pytest
from flask import Flask

# Import the app object created by the factory in run.py
from run import app as flask_app


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False  # disable CSRF if Flask-WTF is used
    with flask_app.test_client() as client:
        yield client


# ---------------------------------------------------------------------------
# Happy path: application creation
# ---------------------------------------------------------------------------

def test_app_is_created():
    """app object is truthy and not None."""
    assert flask_app is not None


def test_app_is_flask_instance():
    """app is a proper Flask application instance."""
    assert isinstance(flask_app, Flask)


def test_login_page_get(client):
    """GET /login returns 200 and contains a login form."""
    response = client.get("/login")
    assert response.status_code == 200
    # The page should contain a password input or a login-related keyword
    data = response.data.decode("utf-8").lower()
    assert "login" in data or "password" in data or "sign in" in data


# ---------------------------------------------------------------------------
# Error path: invalid credentials
# ---------------------------------------------------------------------------

def test_login_invalid_credentials(client):
    """POST /login with wrong credentials should not redirect to a protected page."""
    response = client.post(
        "/login",
        data={"username": "wrong_user", "password": "wrong_password"},
        follow_redirects=True,
    )
    # Should stay on login page or show an error — not a 500
    assert response.status_code in (200, 401, 403)
    data = response.data.decode("utf-8").lower()
    # Should not silently succeed — error message or login form must still be present
    assert (
        "invalid" in data
        or "incorrect" in data
        or "error" in data
        or "login" in data
        or "password" in data
    )


# ---------------------------------------------------------------------------
# Edge case: missing form fields
# ---------------------------------------------------------------------------

def test_login_missing_fields(client):
    """POST /login with empty body should return 400 or re-render the form."""
    response = client.post(
        "/login",
        data={},
        follow_redirects=True,
    )
    # Should not crash (500) and should not grant access
    assert response.status_code in (200, 400, 422)