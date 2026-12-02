from datetime import date

from flask_migrate import Migrate
import click
from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_wtf.csrf import CSRFProtect

from .forms import NewTaskForm, ProjectForm, TaskForm
from .models import db
from .sample_data import PROJECTS
from .store import (add_project,
                    add_task,
                    delete_project,
                    delete_task,
                    find_task,
                    update_project,
                    update_task, )
from .seed import seed

app = Flask(__name__)
app.config["APP_NAME"] = "TaskTrail"
app.config["SECRET_KEY"] = "dev-only-not-a-real-secret"
csrf = CSRFProtect(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasktrail.db"
app.config["SQLALCHEMY_ECHO"] = True
db.init_app(app)
migrate = Migrate(app, db, render_as_batch=True)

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
def project_list():
    return render_template("projects.html", projects=PROJECTS)


@app.route("/projects/<int:project_id>")
def project_detail(project_id):
    project = get_project_or_404(project_id)
    return render_template("project_detail.html", project=project)


@app.route("/projects/new", methods=["GET", "POST"])
def project_new():
    form = ProjectForm()

    if form.validate_on_submit():
        project = add_project(form.name.data, form.description.data)
        flash(f'Project "{project["name"]}" was created.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template(
        "project_form.html",
        form=form,
        heading="New project",
        cancel_url=url_for("project_list"),
    )


@app.route("/projects/<int:project_id>/tasks/new", methods=["GET", "POST"])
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
        flash(f'Task "{task["title"]}" was added.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="New task",
        cancel_url=url_for("project_detail", project_id=project["id"]),
    )


@app.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
def project_edit(project_id):
    project = get_project_or_404(project_id)
    form = ProjectForm(data=project)
    form.submit.label.text = "Save changes"

    if form.validate_on_submit():
        update_project(project, form.name.data, form.description.data)
        flash(f'Project "{project["name"]}" was updated.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template(
        "project_form.html",
        form=form,
        heading="Edit project",
        cancel_url=url_for("project_detail", project_id=project["id"]),
    )


@app.route("/projects/<int:project_id>/tasks/<int:task_id>/edit", methods=["GET", "POST"], )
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
        flash(f'Task "{task["title"]}" was updated.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="Edit task",
        cancel_url=url_for("project_detail", project_id=project["id"]),
    )


@app.route("/projects/<int:project_id>/delete", methods=["GET", "POST"])
def project_delete(project_id):
    project = get_project_or_404(project_id)

    if request.method == "POST":
        delete_project(project)
        flash(f'Project "{project["name"]}" was deleted.', "success")
        return redirect(url_for("project_list"))

    return render_template(
        "confirm_delete.html",
        what=f'the project "{project["name"]}"',
        detail=f"This will also delete its {len(project['tasks'])} task(s).",
        cancel_url=url_for("project_detail", project_id=project["id"]),
    )


@app.route("/projects/<int:project_id>/tasks/<int:task_id>/delete", methods=["GET", "POST"], )
def task_delete(project_id, task_id):
    project = get_project_or_404(project_id)
    task = get_task_or_404(project, task_id)

    if request.method == "POST":
        delete_task(project, task)
        flash(f'Task "{task["title"]}" was deleted.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template(
        "confirm_delete.html",
        what=f'the task "{task["title"]}"',
        detail="",
        cancel_url=url_for("project_detail", project_id=project["id"]),
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500


def get_project_or_404(project_id):
    for project in PROJECTS:
        if project["id"] == project_id:
            return project
    abort(404)


def get_task_or_404(project, task_id):
    task = find_task(project, task_id)
    if task is None:
        abort(404)
    return task


def task_form_data(task):
    """Prepare a stored task so a TaskForm can pre-fill itself from it."""
    data = dict(task)
    data["due"] = date.fromisoformat(task["due"]) if task["due"] else None
    return data
