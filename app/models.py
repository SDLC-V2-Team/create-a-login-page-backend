"""Database models.

The User model stores usernames and bcrypt-hashed passwords (ADR-002, ADR-003).
Plaintext passwords are never persisted.
"""
from datetime import datetime

from app.extensions import db
from app.security import hash_password, verify_password


class User(db.Model):
    """Application user with securely hashed credentials."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def set_password(self, plaintext: str) -> None:
        """Hash and store the given plaintext password using bcrypt."""
        self.password_hash = hash_password(plaintext)

    def check_password(self, plaintext: str) -> bool:
        """Return True if the plaintext matches the stored bcrypt hash."""
        return verify_password(plaintext, self.password_hash)

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<User {self.username}>"
