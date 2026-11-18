"""What the address bar opens for what the user types."""

from reflektortts.web_viewer.address import address_for


def test_an_address_without_a_scheme_opens_over_https() -> None:
    assert address_for("youtube.com/watch?v=abc") == "https://youtube.com/watch?v=abc"


def test_an_address_with_a_scheme_opens_as_typed() -> None:
    assert address_for("http://localhost:8080/") == "http://localhost:8080/"


def test_spaces_around_an_address_are_ignored() -> None:
    assert address_for("  example.com ") == "https://example.com"


def test_blank_text_opens_nothing() -> None:
    assert address_for("   ") is None
