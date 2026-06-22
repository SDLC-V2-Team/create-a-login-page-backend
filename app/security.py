"""Password hashing utilities (ADR-003: bcrypt).

bcrypt automatically generates a per-password salt which is embedded in the
resulting hash string.
"""
import bcrypt


def hash_password(plaintext: str) -> str:
    """Return a bcrypt hash (with embedded salt) for the given password."""
    hashed = bcrypt.hashpw(plaintext.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plaintext: str, password_hash: str) -> bool:
    """Constant-time check that the plaintext matches the stored hash."""
    try:
        return bcrypt.checkpw(
            plaintext.encode("utf-8"), password_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False
