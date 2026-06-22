"""Shared Flask extension singletons.

Kept in a dedicated module to avoid circular imports between the app factory
and the models / routes.
"""
from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance bound to the app in create_app().
db = SQLAlchemy()
