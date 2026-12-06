from datetime import date, timedelta

import pytest
from sqlalchemy import func, select

from tasktrail.models import Project, Task, db


def count(model):
    return db.session.scalar(select(func.count()).select_from(model))


def id_from(response):
    """Read the id from a redirect such as '/projects/3'."""
    return int(response.headers["Location"].rstrip("/").rsplit("/", 1)[-1])


def test_a_project_can_be_created_read_updated_and_deleted(logged_in_client):
    client = logged_in_client

    # Create
    response = client.post(
        "/projects/new",
        data={"name": "Garden", "description": "Spring jobs"},
    )
    assert response.status_code == 302
    project_id = id_from(response)
    assert count(Project) == 1

    # Read
    page = client.get(f"/projects/{project_id}")
    assert page.status_code == 200
    assert "Garden" in page.get_data(as_text=True)

    # Update
    response = client.post(
        f"/projects/{project_id}/edit",
        data={"name": "Vegetable garden", "description": "Spring jobs"},
    )
    assert response.status_code == 302
    page = client.get(f"/projects/{project_id}")
    assert "Vegetable garden" in page.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.get(Project, project_id).name == "Vegetable garden"

    # Delete: GET shows a confirmation, POST does it
    assert client.get(f"/projects/{project_id}/delete").status_code == 200
    assert count(Project) == 1  # asking for confirmation deleted nothing

    response = client.post(f"/projects/{project_id}/delete")
    assert response.status_code == 302
    assert count(Project) == 0
    assert client.get(f"/projects/{project_id}").status_code == 404


def test_a_project_needs_a_name(logged_in_client):
    response = logged_in_client.post(
        "/projects/new", data={"name": "", "description": "No name"}
    )

    assert response.status_code == 200  # the form again
    assert count(Project) == 0


def test_the_project_list_shows_your_projects(logged_in_client, project):
    response = logged_in_client.get("/projects")

    assert "Learn Flask" in response.get_data(as_text=True)


def test_deleting_a_project_deletes_its_tasks(logged_in_client, project, task):
    assert count(Task) == 1

    logged_in_client.post(f"/projects/{project.id}/delete")

    assert count(Project) == 0
    assert count(Task) == 0  # the tasks went with it
def test_a_task_can_be_created_updated_and_deleted(logged_in_client, project):
    client = logged_in_client
    due = (date.today() + timedelta(days=30)).isoformat()

    # Create
    response = client.post(
        f"/projects/{project.id}/tasks/new",
        data={"title": "Dig beds", "status": "todo", "priority": "1", "due": due},
    )
    assert response.status_code == 302
    assert "Dig beds" in client.get(f"/projects/{project.id}").get_data(as_text=True)
    assert count(Task) == 1
    task_id = db.session.scalar(select(Task.id))

    # Update: mark it done
    response = client.post(
        f"/projects/{project.id}/tasks/{task_id}/edit",
        data={"title": "Dig beds", "status": "done", "priority": "1", "due": due},
    )
    assert response.status_code == 302
    db.session.expire_all()
    updated = db.session.get(Task, task_id)
    assert updated.status == "done"
    assert updated.completed_at is not None  # finishing a task stamps the time

    # Delete
    response = client.post(f"/projects/{project.id}/tasks/{task_id}/delete")
    assert response.status_code == 302
    assert count(Task) == 0


@pytest.mark.parametrize(
    "bad_data",
    [
        {"title": ""},
        {"priority": "7"},
        {"status": "finished"},
        {"due": "2000-01-01"},
    ],
    ids=["no title", "priority out of range", "unknown status", "due date in the past"],
)

def test_bad_task_data_is_refused(logged_in_client, project, bad_data):
    data = {"title": "A task", "status": "todo", "priority": "2", "due": ""}
    data.update(bad_data)

    response = logged_in_client.post(f"/projects/{project.id}/tasks/new", data=data)

    assert response.status_code == 200  # the form again
    assert count(Task) == 0
