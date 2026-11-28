from flask import Flask, redirect, url_for, jsonify, request, abort, render_template, flash
from .forms import NewTaskForm, ProjectForm
from tasktrail.sample_data import PROJECTS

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
    submitted = None

    if form.validate_on_submit():
        submitted = {
            "title": form.title.data,
            "status": form.status.data,
            "priority": form.priority.data,
            "due": form.due.data,
        }
        print("Received a new task for", project["name"], ":", submitted)
    elif request.method == "POST":
        print("Form not accepted:", form.errors)

    return render_template(
        "task_form.html", form=form, project=project, submitted=submitted
    )

@app.route("/projects/new", methods=["GET", "POST"])
def project_new():
    form = ProjectForm()
    submitted = None

    if form.validate_on_submit():
        submitted = {
            "name": form.name.data,
            "description": form.description.data,
        }
        print("Received a new project:", submitted)
    elif request.method == "POST":
        print("Form not accepted:", form.errors)

    return render_template("project_form.html", form=form, submitted=submitted)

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