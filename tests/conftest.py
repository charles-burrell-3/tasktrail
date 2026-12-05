import pytest

from tasktrail import create_app
from tasktrail.models import db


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