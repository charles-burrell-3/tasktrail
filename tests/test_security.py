import pytest

from tasktrail.security import safe_next_url


@pytest.mark.parametrize(
    "bad_target",
    [
        "",
        "projects",
        "/\\evil.example",
        "javascript:alert(1)",
        "/line\nbreak",
    ],
)
def test_unsafe_targets_are_refused(bad_target):
    assert safe_next_url(bad_target) is None

def test_a_normal_path_is_allowed():
    assert safe_next_url("/projects") == "/projects"


def test_a_query_string_is_kept():
    assert safe_next_url("/projects?page=2") == "/projects?page=2"


def test_a_missing_target_gives_none():
    assert safe_next_url(None) is None


def test_another_website_is_refused():
    assert safe_next_url("https://evil.example/steal") is None


def test_a_protocol_relative_address_is_refused():
    assert safe_next_url("//evil.example") is None
