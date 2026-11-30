"""The browser's command line: the endpoint file ReflektorTTS starts it with, or a reason to refuse."""

from pathlib import Path

import pytest

from reflektortts.browser.arguments import ArgumentError, BrowserArguments, parse_arguments


def test_the_endpoint_file_is_where_reflektortts_says() -> None:
    assert parse_arguments(["--endpoint", "folder/browser-endpoint.json"]) == BrowserArguments(
        Path("folder/browser-endpoint.json")
    )


def test_a_browser_started_without_the_endpoint_file_is_refused() -> None:
    with pytest.raises(ArgumentError, match="--endpoint"):
        parse_arguments([])


def test_an_unknown_argument_is_refused() -> None:
    with pytest.raises(ArgumentError, match="unrecognized arguments: --other"):
        parse_arguments(["--endpoint", "file.json", "--other"])
