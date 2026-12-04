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
login_manager.login_view = "login"
login_manager.login_message = "Please log in to see that page."
login_manager.login_message_category = "info"
login_manager.init_app(app)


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


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/projects")
@login_required
def project_list():
    return render_template("projects.html", projects=list_projects(current_user))


@app.route("/projects/<int:project_id>")
@login_required
def project_detail(project_id):
    project = get_project_or_404(project_id)
    return render_template("project_detail.html", project=project)


@app.route("/projects/new", methods=["GET", "POST"])
@login_required
def project_new():
    form = ProjectForm()

    if form.validate_on_submit():
        project = add_project(current_user, form.name.data, form.description.data)
        flash(f'Project "{project.name}" was created.', "success")
        return redirect(url_for("project_detail", project_id=project.id))

    return render_template(
        "project_form.html",
        form=form,
        heading="New project",
        cancel_url=url_for("project_list"),
    )


@app.route("/projects/<int:project_id>/tasks/new", methods=["GET", "POST"])
@login_required
def task_new(project_id):
    project = get_project_or_404(project_id)
    form = NewTaskForm()

    if form.validate_on_submit():
        task = add_task(
            project,
            form.title.data,
            form.status.data,
            form.priority.data,
            form.due.data,
        )
        flash(f'Task "{task.title}" was added.', "success")
        return redirect(url_for("project_detail", project_id=project.id))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="New task",
        cancel_url=url_for("project_detail", project_id=project.id),
    )


@app.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def project_edit(project_id):
    project = get_project_or_404(project_id)
    form = ProjectForm(obj=project)
    form.submit.label.text = "Save changes"

    if form.validate_on_submit():
        update_project(project, form.name.data, form.description.data)
        flash(f'Project "{project.name}" was updated.', "success")
        return redirect(url_for("project_detail", project_id=project.id))

    return render_template(
        "project_form.html",
        form=form,
        heading="Edit project",
        cancel_url=url_for("project_detail", project_id=project.id),
    )


@app.route("/projects/<int:project_id>/tasks/<int:task_id>/edit", methods=["GET", "POST"], )
@login_required
def task_edit(project_id, task_id):
    project = get_project_or_404(project_id)
    task = get_task_or_404(project, task_id)
    form = TaskForm(data=task_form_data(task))
    form.submit.label.text = "Save changes"

    if form.validate_on_submit():
        update_task(
            task,
            form.title.data,
            form.status.data,
            form.priority.data,
            form.due.data,
        )
        flash(f'Task "{task.title}" was updated.', "success")
        return redirect(url_for("project_detail", project_id=project.id))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="Edit task",
        cancel_url=url_for("project_detail", project_id=project.id),
    )


@app.route("/projects/<int:project_id>/delete", methods=["GET", "POST"])
@login_required
def project_delete(project_id):
    project = get_project_or_404(project_id)

    if request.method == "POST":
        name = project.name  # grab it now, while the object still exists
        delete_project(project)
        flash(f'Project "{name}" was deleted.', "success")
        return redirect(url_for("project_list"))

    return render_template(
        "confirm_delete.html",
        what=f'the project "{project.name}"',
        detail=f"This will also delete its {len(project.tasks)} task(s).",
        cancel_url=url_for("project_detail", project_id=project.id),
    )


@app.route("/projects/<int:project_id>/tasks/<int:task_id>/delete", methods=["GET", "POST"], )
@login_required
def task_delete(project_id, task_id):
    project = get_project_or_404(project_id)
    task = get_task_or_404(project, task_id)

    if request.method == "POST":
        title = task.title
        delete_task(project, task)
        flash(f'Task "{title}" was deleted.', "success")
        return redirect(url_for("project_detail", project_id=project.id))

    return render_template(
        "confirm_delete.html",
        what=f'the task "{task.title}"',
        detail="",
        cancel_url=url_for("project_detail", project_id=project.id),
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500


def get_project_or_404(project_id):
    """Find one of the *current user's* projects, or give a 404."""
    stmt = select(Project).where(
        Project.id == project_id,
        Project.user_id == current_user.id,
    )
    return db.first_or_404(stmt)


def get_task_or_404(project, task_id):
    """Find a task *inside this project*, or give a 404."""
    stmt = select(Task).where(Task.id == task_id, Task.project_id == project.id)
    return db.first_or_404(stmt)


def task_form_data(task):
    """Prepare a stored task so a TaskForm can pre-fill itself from it."""
    return {
        "title": task.title,
        "status": task.status,
        "priority": task.priority,
        "due": task.due_date,
    }


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("project_list"))

    form = RegistrationForm()

    if form.validate_on_submit():
        user = add_user(form.email.data, form.username.data, form.password.data)
        login_user(user)
        flash(f"Welcome to TaskTrail, {user.username}!", "success")
        return redirect(url_for("project_list"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("project_list"))

    form = LoginForm()

    if form.validate_on_submit():
        user = find_user_by_email(form.email.data)
        if user is not None and user.check_password(form.password.data):
            login_user(user)
            flash(f"Welcome back, {user.username}!", "success")
            next_url = safe_next_url(request.args.get("next"))
            return redirect(next_url or url_for("project_list"))
        flash("Incorrect email or password.", "danger")

    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))
