import pytest

from tasktrail import create_app


def test_testing_config_uses_a_throwaway_database(app):
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


def test_an_unknown_config_name_is_refused():
    with pytest.raises(ValueError):
        create_app("nonsense")
