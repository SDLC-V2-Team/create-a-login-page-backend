"""Developer helper to seed an initial user.

Usage:
    python -m scripts.seed <username> <password>
"""
import sys

from app import create_app
from app.extensions import db
from app.models import User


def seed(username: str, password: str) -> None:
    app = create_app()
    with app.app_context():
        if User.query.filter_by(username=username).first():
            print(f"User '{username}' already exists.")
            return
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print(f"Created user '{username}'.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python -m scripts.seed <username> <password>")
        sys.exit(1)
    seed(sys.argv[1], sys.argv[2])
