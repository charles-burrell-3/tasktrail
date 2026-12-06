from tasktrail.store import find_user_by_email


def test_finding_a_user_by_email(user):
    assert find_user_by_email("ada@example.com").username == "ada"


def test_finding_an_unknown_email_gives_none(app):
    assert find_user_by_email("nobody@example.com") is None


def test_the_seed_command_loads_sample_data(app):
    runner = app.test_cli_runner()

    result = runner.invoke(args=["seed"])

    assert result.exit_code == 0
    assert "Sample data reloaded" in result.output
    assert find_user_by_email("ada@example.com") is not None
