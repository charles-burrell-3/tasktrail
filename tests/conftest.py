import pytest

from tasktrail import create_app
from tasktrail.models import db
from tasktrail.store import add_user


@pytest.fixture
def app():
    """A fresh TaskTrail app with an empty, in-memory database."""
    app = create_app("testing")

    # A safety check: tests must never touch real data.
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    """A pretend browser that talks to the app."""
    return app.test_client()


TEST_PASSWORD = "a-long-test-password"


@pytest.fixture
def user(app):
    """A user who already has an account."""
    return add_user("ada@example.com", "ada", TEST_PASSWORD)


@pytest.fixture
def logged_in_client(client, user):
    """A client that has already logged in as `user`."""
    response = client.post(
        "/login",
        data={"email": "ada@example.com", "password": TEST_PASSWORD},
    )
    assert response.status_code == 302  # a redirect means the login worked
    return client
