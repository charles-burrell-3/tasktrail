from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import select

from ..forms import NewTaskForm, TaskForm
from ..models import Task, db
from ..store import add_task, delete_task, update_task
from .projects import get_project_or_404

bp = Blueprint("tasks", __name__, url_prefix="/projects/<int:project_id>/tasks")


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


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new(project_id):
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
        return redirect(url_for("projects.detail", project_id=project.id))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="New task",
        cancel_url=url_for("projects.detail", project_id=project.id),
    )


@bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(project_id, task_id):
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
        return redirect(url_for("projects.detail", project_id=project.id))

    return render_template(
        "task_form.html",
        form=form,
        project=project,
        heading="Edit task",
        cancel_url=url_for("projects.detail", project_id=project.id),
    )


@bp.route("/<int:task_id>/delete", methods=["GET", "POST"])
@login_required
def delete(project_id, task_id):
    project = get_project_or_404(project_id)
    task = get_task_or_404(project, task_id)

    if request.method == "POST":
        title = task.title
        delete_task(project, task)
        flash(f'Task "{title}" was deleted.', "success")
        return redirect(url_for("projects.detail", project_id=project.id))

    return render_template(
        "confirm_delete.html",
        what=f'the task "{task.title}"',
        detail="",
        cancel_url=url_for("projects.detail", project_id=project.id),
    )
