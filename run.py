"""Application entry point.

Creates the Flask application via the factory and exposes it for the WSGI
server (gunicorn) and for local development.
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Local development server only. In production gunicorn serves `app`.
    app.run(host="0.0.0.0", port=8000, debug=app.config["DEBUG"])
