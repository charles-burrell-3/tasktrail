import pytest

from tasktrail.models import Project, db

# Every route that takes a project or a task, as a (method, path template) pair.
PRIVATE_ROUTES = [
    ("get", "/projects/{project_id}"),
    ("get", "/projects/{project_id}/edit"),
    ("post", "/projects/{project_id}/edit"),
    ("get", "/projects/{project_id}/delete"),
    ("post", "/projects/{project_id}/delete"),
    ("get", "/projects/{project_id}/tasks/new"),
    ("post", "/projects/{project_id}/tasks/new"),
    ("get", "/projects/{project_id}/tasks/{task_id}/edit"),
    ("post", "/projects/{project_id}/tasks/{task_id}/edit"),
    ("get", "/projects/{project_id}/tasks/{task_id}/delete"),
    ("post", "/projects/{project_id}/tasks/{task_id}/delete"),
]

FORM_DATA = {
    "name": "Hijacked",
    "description": "Changed by someone else",
    "title": "Hijacked",
    "status": "done",
    "priority": "1",
}


@pytest.mark.parametrize("method, template", PRIVATE_ROUTES)
def test_another_user_gets_a_404_for_every_route(
        other_client, project, task, method, template
):
    path = template.format(project_id=project.id, task_id=task.id)

    response = getattr(other_client, method)(path, data=FORM_DATA)

    assert response.status_code == 404


def test_another_user_cannot_change_or_delete_your_project(
        other_client, project, task
):
    other_client.post(f"/projects/{project.id}/edit", data=FORM_DATA)
    other_client.post(f"/projects/{project.id}/delete")

    db.session.expire_all()
    still_there = db.session.get(Project, project.id)
    assert still_there is not None
    assert still_there.name == "Learn Flask"
    assert len(still_there.tasks) == 1


def test_the_project_list_only_shows_your_own_projects(other_client, project):
    response = other_client.get("/projects")

    assert response.status_code == 200
    assert "Learn Flask" not in response.get_data(as_text=True)


def test_a_task_is_only_reachable_through_its_own_project(
        logged_in_client, user, task
):
    from tasktrail.store import add_project

    other_project = add_project(user, "Second project", "")

    response = logged_in_client.get(
        f"/projects/{other_project.id}/tasks/{task.id}/edit"
    )

    assert response.status_code == 404  # right user, wrong project
