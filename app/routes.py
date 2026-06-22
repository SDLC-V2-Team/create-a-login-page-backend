"""HTTP routes for the login page (REQ-001).

Serves the server-side rendered login form (GET) and validates submitted
credentials against PostgreSQL (POST).
"""
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    session,
    url_for,
)

from app.forms import LoginForm
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def index():
    """Redirect root to the login page."""
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render the login form and handle credential validation."""
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            session["user_id"] = user.id
            flash("Logged in successfully.", "success")
            return redirect(url_for("auth.dashboard"))
        # Generic message to avoid leaking which field was wrong.
        flash("Invalid username or password.", "error")
    return render_template("login.html", form=form)


@auth_bp.route("/dashboard", methods=["GET"])
def dashboard():
    """Simple authenticated landing page."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))
    user = User.query.get(user_id)
    return render_template("dashboard.html", user=user)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Clear the session and return to the login page."""
    session.pop("user_id", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
