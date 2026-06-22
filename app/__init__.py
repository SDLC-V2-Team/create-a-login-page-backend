"""Application factory for the server-side rendered login monolith (ADR-001).

Wires up configuration, the SQLAlchemy database (ADR-002, PostgreSQL) and the
authentication blueprint.
"""
from flask import Flask

from app.config import Config
from app.extensions import db


def create_app(config_class: type = Config) -> Flask:
    """Build and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialise extensions
    db.init_app(app)

    # Register blueprints
    from app.routes import auth_bp
    app.register_blueprint(auth_bp)

    # Ensure tables exist for first-run / dev convenience.
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=8000)