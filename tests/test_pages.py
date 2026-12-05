import pytest


def test_the_home_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "TaskTrail" in response.get_data(as_text=True)


def test_the_login_page_has_a_form(client):
    response = client.get("/login")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'name="email"' in html
    assert 'name="password"' in html


def test_a_missing_page_gives_a_404(client):
    response = client.get("/no-such-page")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "path",
    [
        "/projects",
        "/projects/new",
        "/projects/1",
        "/projects/1/edit",
        "/projects/1/delete",
        "/projects/1/tasks/new",
        "/projects/1/tasks/1/edit",
        "/projects/1/tasks/1/delete",
    ],
)
def test_private_pages_send_visitors_to_the_login_page(client, path):
    response = client.get(path)

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
