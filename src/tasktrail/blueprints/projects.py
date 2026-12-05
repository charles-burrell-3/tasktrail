from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..forms import ProjectForm
from ..models import Project, db
from ..store import add_project, delete_project, list_projects, update_project

bp = Blueprint("projects", __name__, url_prefix="/projects")


def get_project_or_404(project_id):
    """Find one of the *current user's* projects, or give a 404."""
    stmt = select(Project).where(
        Project.id == project_id,
        Project.user_id == current_user.id,
    )
    return db.first_or_404(stmt)


@bp.route("")
@login_required
def index():
    return render_template("projects.html", projects=list_projects(current_user))


@bp.route("/<int:project_id>")
@login_required
def detail(project_id):
    project = get_project_or_404(project_id)
    return render_template("project_detail.html", project=project)


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    form = ProjectForm()

    if form.validate_on_submit():
        project = add_project(current_user, form.name.data, form.description.data)
        flash(f'Project "{project.name}" was created.', "success")
        return redirect(url_for("projects.detail", project_id=project.id))

    return render_template(
        "project_form.html",
        form=form,
        heading="New project",
        cancel_url=url_for("projects.index"),
    )


@bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def edit(project_id):
    project = get_project_or_404(project_id)
    form = ProjectForm(obj=project)
    form.submit.label.text = "Save changes"

    if form.validate_on_submit():
        update_project(project, form.name.data, form.description.data)
        flash(f'Project "{project.name}" was updated.', "success")
        return redirect(url_for("projects.detail", project_id=project.id))

    return render_template(
        "project_form.html",
        form=form,
        heading="Edit project",
        cancel_url=url_for("projects.detail", project_id=project.id),
    )


@bp.route("/<int:project_id>/delete", methods=["GET", "POST"])
@login_required
def delete(project_id):
    project = get_project_or_404(project_id)

    if request.method == "POST":
        name = project.name  # grab it now, while the object still exists
        delete_project(project)
        flash(f'Project "{name}" was deleted.', "success")
        return redirect(url_for("projects.index"))

    return render_template(
        "confirm_delete.html",
        what=f'the project "{project.name}"',
        detail=f"This will also delete its {len(project.tasks)} task(s).",
        cancel_url=url_for("projects.detail", project_id=project.id),
    )
