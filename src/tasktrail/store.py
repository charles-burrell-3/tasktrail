from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload
from .models import Project, Task, User, db, Tag
from .models import Project, Task, db


def _save():
    """Commit the session. If it fails, undo everything and re-raise."""
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise


def list_projects(user):
    """The user's own projects, oldest first, with their tasks loaded."""
    stmt = (
        select(Project)
        .where(Project.user_id == user.id)
        .options(selectinload(Project.tasks))
        .order_by(Project.id)
    )
    return db.session.scalars(stmt).all()


def add_project(user, name, description):
    project = Project(name=name, description=description, user_id=user.id)
    db.session.add(project)
    _save()
    return project


def update_project(project, name, description):
    project.name = name
    project.description = description
    _save()

def get_or_create_tag(user, name):
    """Find one of this user's tags by name, or make it. The caller commits."""
    stmt = select(Tag).where(Tag.user_id == user.id, Tag.name == name)
    tag = db.session.scalar(stmt)
    if tag is None:
        tag = Tag(name=name, user_id=user.id)
        db.session.add(tag)
    return tag


def add_tag_to_task(task, name):
    """Attach a tag to a task. The tag always belongs to the task's owner."""
    tag = get_or_create_tag(task.project.user, name)
    if tag not in task.tags:
        task.tags.append(tag)
    _save()

def delete_project(project):
    db.session.delete(project)  # the cascade deletes its tasks too
    _save()


def add_task(project, title, status, priority, due):
    task = Task(title=title, status=status, priority=priority, due_date=due)
    project.tasks.append(task)
    _save()
    return task


def update_task(task, title, status, priority, due):
    task.title = title
    task.priority = priority
    task.due_date = due

    # Keep completed_at in step with the status.
    if status == "done" and task.status != "done":
        task.completed_at = func.now()
    elif status != "done":
        task.completed_at = None
    task.status = status

    _save()


def delete_task(project, task):
    project.tasks.remove(task)  # "delete-orphan" deletes it from the database
    _save()

def find_user_by_email(email):
    return db.session.scalar(select(User).where(User.email == email))


def add_user(email, username, password):
    user = User(email=email, username=username)
    user.set_password(password)
    db.session.add(user)
    _save()
    return user