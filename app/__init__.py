"""Application factory for the CRM.

Run the app with `python run.py`. Keeping the factory in this file makes the
project easy to test and extend (for example, with a separate test config).
"""

import secrets
from datetime import date

import pymysql
from flask import Flask, abort, render_template, request, session

from .config import Config
from .utils import register_template_helpers


def create_app(config_class=Config) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    register_template_helpers(app)

    # Blueprints keep dashboard and customer routes in separate files.
    from .routes.customers import bp as customers_bp
    from .routes.dashboard import bp as dashboard_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(customers_bp)

    @app.context_processor
    def inject_layout_data():
        """Values available to every template."""
        return {
            "today": date.today(),
            "current_endpoint": request.endpoint or "",
        }

    @app.template_global()
    def csrf_token() -> str:
        """Create (and reuse) a per-session CSRF token for HTML forms."""
        token = session.get("_csrf_token")
        if not token:
            token = secrets.token_urlsafe(32)
            session["_csrf_token"] = token
        return token

    @app.before_request
    def verify_csrf_token():
        """Reject POST requests that do not include the session's CSRF token."""
        if request.method != "POST":
            return
        expected = session.get("_csrf_token")
        submitted = request.form.get("_csrf_token", "")
        if not expected or not submitted or not secrets.compare_digest(expected, submitted):
            abort(
                400,
                description="Your form session expired. Refresh the page and submit the form again.",
            )

    @app.errorhandler(400)
    def bad_request(error):
        return (
            render_template(
                "error.html",
                code=400,
                title="That request could not be completed",
                message=getattr(error, "description", None)
                or "The form data was incomplete. Refresh the page and try again.",
                icon="alert",
            ),
            400,
        )

    @app.errorhandler(404)
    def page_not_found(error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Page not found",
                message="The page or customer you are looking for does not exist. It may have been removed.",
                icon="search",
            ),
            404,
        )

    @app.errorhandler(pymysql.err.OperationalError)
    def database_unavailable(error):
        app.logger.error("Database connection failed: %s", error)
        return (
            render_template(
                "error.html",
                code=503,
                title="Database unavailable",
                message=(
                    "The CRM could not connect to MySQL. Check that the MySQL service is running "
                    "and that the DB_* values in your .env file are correct."
                ),
                icon="alert",
            ),
            503,
        )

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.exception("Unhandled server error")
        return (
            render_template(
                "error.html",
                code=500,
                title="Something went wrong",
                message="An unexpected error occurred. Please try again or check the terminal for details.",
                icon="alert",
            ),
            500,
        )

    return app
