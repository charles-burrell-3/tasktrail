import html

import pytest
from sqlalchemy import func, select

from conftest import TEST_PASSWORD
from tasktrail.models import User, db
from tasktrail.store import find_user_by_email


def page_text(response):
    """The response's HTML, with escaped characters turned back into plain text."""
    return html.unescape(response.get_data(as_text=True))


def count_users():
    return db.session.scalar(select(func.count()).select_from(User))


def register(client, **overrides):
    """Submit the registration form, with sensible defaults."""
    data = {
        "email": "new@example.com",
        "username": "newbie",
        "password": TEST_PASSWORD,
        "confirm": TEST_PASSWORD,
    }
    data.update(overrides)
    return client.post("/register", data=data)


def log_in(client, email="ada@example.com", password=TEST_PASSWORD, url="/login"):
    """Submit the login form."""
    return client.post(url, data={"email": email, "password": password})


def test_the_register_page_has_a_form(client):
    response = client.get("/register")
    text = page_text(response)

    assert response.status_code == 200
    assert 'name="email"' in text
    assert 'name="confirm"' in text


def test_registering_creates_an_account_and_logs_in(client):
    response = register(client)

    assert response.status_code == 302
    assert response.headers["Location"] == "/projects"
    assert count_users() == 1
    assert client.get("/projects").status_code == 200  # we're logged in


def test_registering_shows_a_welcome_message(client):
    response = register(client)
    follow_up = client.get(response.headers["Location"])

    assert "Welcome to TaskTrail, newbie!" in page_text(follow_up)


def test_the_password_is_stored_hashed(client):
    register(client)
    user = find_user_by_email("new@example.com")

    assert user.password_hash != TEST_PASSWORD
    assert TEST_PASSWORD not in user.password_hash
    assert user.check_password(TEST_PASSWORD)


@pytest.mark.parametrize(
    "bad_field",
    [
        {"email": "not-an-email"},
        {"email": ""},
        {"username": ""},
        {"password": "short", "confirm": "short"},
        {"confirm": "something-different"},
    ],
    ids=["bad email", "no email", "no username", "short password", "mismatch"],
)
def test_bad_registrations_are_refused(client, bad_field):
    response = register(client, **bad_field)

    assert response.status_code == 200  # the form is shown again, not a redirect
    assert count_users() == 0  # and nothing was created


def test_a_duplicate_email_is_refused(client, user):
    response = register(client, email="ada@example.com")

    assert response.status_code == 200
    assert "already exists" in page_text(response)
    assert count_users() == 1  # still only ada


def test_logging_in_with_the_right_password(client, user):
    response = log_in(client)

    assert response.status_code == 302
    assert response.headers["Location"] == "/projects"
    assert client.get("/projects").status_code == 200


def test_logging_in_shows_a_welcome_back_message(client, user):
    response = log_in(client)
    follow_up = client.get(response.headers["Location"])

    assert "Welcome back, ada!" in page_text(follow_up)


@pytest.mark.parametrize(
    "email, password",
    [
        ("ada@example.com", "the-wrong-password"),
        ("nobody@example.com", TEST_PASSWORD),
    ],
    ids=["wrong password", "unknown email"],
)
def test_a_failed_login_gives_the_same_message(client, user, email, password):
    response = log_in(client, email=email, password=password)

    assert response.status_code == 200
    assert "Incorrect email or password." in page_text(response)
    assert client.get("/projects").status_code == 302  # still logged out


def test_visiting_a_private_page_remembers_where_you_were_going(client):
    response = client.get("/projects")

    assert response.status_code == 302
    assert "next=%2Fprojects" in response.headers["Location"]


def test_login_returns_you_to_the_page_you_wanted(client, user):
    response = log_in(client, url="/login?next=/projects/new")

    assert response.headers["Location"] == "/projects/new"


@pytest.mark.parametrize(
    "bad_next",
    ["https://evil.example/steal", "//evil.example", "/\\evil.example"],
)
def test_login_never_redirects_to_another_website(client, user, bad_next):
    response = log_in(client, url=f"/login?next={bad_next}")

    assert response.status_code == 302
    assert response.headers["Location"] == "/projects"  # the safe default


def test_a_logged_in_user_is_sent_away_from_the_login_page(logged_in_client):
    response = logged_in_client.get("/login")

    assert response.status_code == 302
    assert response.headers["Location"] == "/projects"


def test_logging_out_ends_the_session(logged_in_client):
    response = logged_in_client.post("/logout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    assert logged_in_client.get("/projects").status_code == 302  # logged out again


def test_logout_refuses_a_plain_link(logged_in_client):
    response = logged_in_client.get("/logout")

    assert response.status_code == 405  # Method Not Allowed: logout must be a POST
    assert logged_in_client.get("/projects").status_code == 200  # and we're still in
