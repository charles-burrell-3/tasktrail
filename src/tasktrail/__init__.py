from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from .forms import NewTaskForm, ProjectForm
from .sample_data import PROJECTS
from .store import add_project, add_task

app = Flask(__name__)
app.config["APP_NAME"] = "TaskTrail"
app.config["SECRET_KEY"] = "dev-only-not-a-real-secret"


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

    return render_template("task_form.html", form=form, project=project)

@app.route("/projects/new", methods=["GET", "POST"])
def project_new():
    form = ProjectForm()

    if form.validate_on_submit():
        project = add_project(form.name.data, form.description.data)
        flash(f'Project "{project["name"]}" was created.', "success")
        return redirect(url_for("project_detail", project_id=project["id"]))

    return render_template("project_form.html", form=form)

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