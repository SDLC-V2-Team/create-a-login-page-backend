import pytest
import bcrypt

from app.security import hash_password, verify_password


def test_hash_password_returns_valid_bcrypt_hash():
    """hash_password should return a valid bcrypt hash string."""
    plaintext = "SecurePassword123!"
    result = hash_password(plaintext)

    assert isinstance(result, str)
    # bcrypt hashes start with '$2b$' (or '$2a$')
    assert result.startswith("$2")
    # Verify the hash is valid by re-checking with bcrypt directly
    assert bcrypt.checkpw(plaintext.encode("utf-8"), result.encode("utf-8"))


def test_hash_password_generates_unique_salts():
    """Two calls with the same password must produce different hashes (unique salts)."""
    plaintext = "SamePassword"
    hash1 = hash_password(plaintext)
    hash2 = hash_password(plaintext)

    assert hash1 != hash2


def test_verify_password_correct_password_returns_true():
    """verify_password should return True when the plaintext matches the hash."""
    plaintext = "CorrectHorseBatteryStaple"
    stored_hash = hash_password(plaintext)

    assert verify_password(plaintext, stored_hash) is True


def test_verify_password_wrong_password_returns_false():
    """verify_password should return False when the plaintext does not match."""
    plaintext = "CorrectPassword"
    wrong_password = "WrongPassword"
    stored_hash = hash_password(plaintext)

    assert verify_password(wrong_password, stored_hash) is False


def test_verify_password_with_empty_string():
    """hash_password and verify_password should handle empty strings gracefully."""
    plaintext = ""
    stored_hash = hash_password(plaintext)

    assert verify_password(plaintext, stored_hash) is True
    assert verify_password("notempty", stored_hash) is False


def test_verify_password_invalid_hash_returns_false():
    """verify_password should return False (not raise) when given a malformed hash."""
    plaintext = "SomePassword"

    # Completely invalid hash string
    assert verify_password(plaintext, "not_a_valid_hash") is False
    # None-like corrupt value coerced to string edge: pass a random garbage string
    assert verify_password(plaintext, "$2b$invalid$garbage") is False