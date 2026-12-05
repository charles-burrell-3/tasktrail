import click
from flask import Flask, render_template, flash, redirect, url_for, request
from flask_migrate import Migrate
from flask_wtf import CSRFProtect
from sqlalchemy import select
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from .forms import NewTaskForm, ProjectForm, TaskForm
from .models import Project, Task, db, User
from .sample_data import PROJECTS
from .seed import seed
from .forms import LoginForm, NewTaskForm, ProjectForm, RegistrationForm, TaskForm
from .store import (
    add_project,
    add_task,
    delete_project,
    delete_task,
    list_projects,
    update_project,
    update_task, find_user_by_email, add_user,
)
from .security import safe_next_url
from .blueprints import main, tasks, projects, auth

app = Flask(__name__)
app.config["APP_NAME"] = "TaskTrail"
app.config["SECRET_KEY"] = "dev-only-not-a-real-secret"
csrf = CSRFProtect(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasktrail.db"
app.config["SQLALCHEMY_ECHO"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
db.init_app(app)
migrate = Migrate(app, db, render_as_batch=True)

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to see that page."
login_manager.login_message_category = "info"
login_manager.init_app(app)

app.register_blueprint(main.bp)
app.register_blueprint(projects.bp)
app.register_blueprint(tasks.bp)
app.register_blueprint(auth.bp)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.cli.command("seed")
def seed_command():
    """Reset the database and load the sample data."""
    seed()
    click.echo("Sample data reloaded.")


def main() -> None:
    print("Hello from tasktrail!")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500
