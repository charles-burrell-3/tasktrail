import os

import click
from flask import Flask, render_template

from .blueprints import auth, main, projects, tasks
from .config import configs
from .extensions import csrf, login_manager, migrate
from .models import db
from .seed import seed


def create_app(config_name=None):
    config_name = config_name or os.environ.get("TASKTRAIL_ENV", "development")
    if config_name not in configs:
        raise ValueError(
            f"Unknown config {config_name!r}. Choose one of: {', '.join(configs)}"
        )

    app = Flask(__name__)
    app.config.from_object(configs[config_name])

    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "SECRET_KEY is not set. Copy .env.example to .env and fill it in."
        )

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
