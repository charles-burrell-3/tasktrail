import click
from flask import Flask, render_template

from .blueprints import auth, main, projects, tasks
from .extensions import csrf, login_manager, migrate
from .models import db
from .seed import seed


def create_app():
    app = Flask(__name__)

    app.config["APP_NAME"] = "TaskTrail"
    app.config["SECRET_KEY"] = "dev-only-not-a-real-secret"
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasktrail.db"

    # Attach the extensions to *this* app
    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    csrf.init_app(app)
    login_manager.init_app(app)

    # Plug in the blueprints
    app.register_blueprint(main.bp)
    app.register_blueprint(projects.bp)
    app.register_blueprint(tasks.bp)
    app.register_blueprint(auth.bp)

    register_cli(app)
    register_error_handlers(app)

    return app


def register_cli(app):
    @app.cli.command("seed")
    def seed_command():
        """Reset the database and load the sample data."""
        seed()
        click.echo("Sample data reloaded.")


def register_error_handlers(app):
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("500.html"), 500