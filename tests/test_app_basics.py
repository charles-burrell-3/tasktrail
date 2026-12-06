import pytest

from tasktrail import create_app


def test_testing_config_uses_a_throwaway_database(app):
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


def test_an_unknown_config_name_is_refused():
    with pytest.raises(ValueError):
        create_app("nonsense")


def test_a_crash_shows_the_500_page(app):
    app.config["PROPAGATE_EXCEPTIONS"] = False  # let the error handler run

    @app.route("/boom")
    def boom():
        raise RuntimeError("deliberate crash")

    response = app.test_client().get("/boom")

    assert response.status_code == 500
