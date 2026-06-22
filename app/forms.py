"""WTForms definitions for the login flow.

Provides CSRF protection and server-side validation for the login form.
"""
from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Length


class LoginForm(FlaskForm):
    """Login form with username and password fields."""

    username = StringField(
        "Username", validators=[DataRequired(), Length(min=1, max=255)]
    )
    password = PasswordField(
        "Password", validators=[DataRequired(), Length(min=1, max=255)]
    )
    submit = SubmitField("Sign in")
