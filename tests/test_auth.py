"""Unit tests for authentication helpers and the login flow."""
import pytest

from app import create_app
from app.config import Config
from app.extensions import db
from app.models import User
from app.security import hash_password, verify_password


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        user = User(username="alice")
        user.set_password("s3cret")
        db.session.add(user)
        db.session.commit()
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_hash_and_verify():
    h = hash_password("hunter2")
    assert verify_password("hunter2", h)
    assert not verify_password("wrong", h)


def test_login_page_renders(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"Sign in" in resp.data


def test_login_success(client):
    resp = client.post(
        "/login",
        data={"username": "alice", "password": "s3cret"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Welcome, alice" in resp.data


def test_login_failure(client):
    resp = client.post(
        "/login",
        data={"username": "alice", "password": "bad"},
        follow_redirects=True,
    )
    assert b"Invalid username or password." in resp.data
