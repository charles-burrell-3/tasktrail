from sqlalchemy import func, select

from tasktrail.models import User, db
from tasktrail.store import add_user


def count_users():
    return db.session.scalar(select(func.count()).select_from(User))


def test_the_database_starts_empty(app):
    assert count_users() == 0


def test_a_user_can_be_added(app):
    add_user("tester@example.com", "tester", "a-long-test-password")

    assert count_users() == 1


def test_the_database_is_empty_again(app):
    assert count_users() == 0
