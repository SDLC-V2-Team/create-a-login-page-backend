"""Tests for app/forms.py — LoginForm."""
import pytest
from flask import Flask
from app.forms import LoginForm


@pytest.fixture
def app():
    """Create a minimal Flask app with WTF CSRF disabled for testing."""
    application = Flask(__name__)
    application.config["SECRET_KEY"] = "test-secret-key"
    application.config["WTF_CSRF_ENABLED"] = False
    application.config["TESTING"] = True
    return application


@pytest.fixture
def app_context(app):
    """Push an application context so Flask-WTF forms can be instantiated."""
    with app.app_context():
        with app.test_request_context():
            yield


# ---------------------------------------------------------------------------
# Happy paths
# ---------------------------------------------------------------------------

def test_form_fields_exist(app_context):
    """LoginForm must expose username, password and submit fields."""
    form = LoginForm()
    assert hasattr(form, "username"), "LoginForm is missing 'username' field"
    assert hasattr(form, "password"), "LoginForm is missing 'password' field"
    assert hasattr(form, "submit"),   "LoginForm is missing 'submit' field"


def test_valid_credentials_pass_validation(app_context):
    """Form is valid when username and password are provided."""
    form = LoginForm(data={"username": "alice", "password": "s3cr3t"})
    assert form.validate(), f"Expected form to be valid, got errors: {form.errors}"


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_max_length_values_accepted(app_context):
    """Form accepts values at the maximum allowed length (255 chars)."""
    long_value = "a" * 255
    form = LoginForm(data={"username": long_value, "password": long_value})
    assert form.validate(), f"Expected form to be valid at max length, got errors: {form.errors}"


def test_min_length_single_character_accepted(app_context):
    """Form accepts single-character username and password (min=1)."""
    form = LoginForm(data={"username": "u", "password": "p"})
    assert form.validate(), f"Expected form to be valid with single chars, got errors: {form.errors}"


# ---------------------------------------------------------------------------
# Error paths
# ---------------------------------------------------------------------------

def test_empty_username_fails_validation(app_context):
    """Form is invalid when username is empty."""
    form = LoginForm(data={"username": "", "password": "s3cr3t"})
    assert not form.validate(), "Expected form to be invalid with empty username"
    assert "username" in form.errors, "Expected 'username' in form errors"


def test_empty_password_fails_validation(app_context):
    """Form is invalid when password is empty."""
    form = LoginForm(data={"username": "alice", "password": ""})
    assert not form.validate(), "Expected form to be invalid with empty password"
    assert "password" in form.errors, "Expected 'password' in form errors"