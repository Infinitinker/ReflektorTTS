"""The browser's command line: the endpoint file ReflektorTTS starts it with, or why it cannot start."""

import re
from pathlib import Path

import pytest

from reflektortts.browser.arguments import USAGE, ArgumentError, BrowserArguments, parse_arguments


def test_the_endpoint_file_is_where_reflektortts_says() -> None:
    assert parse_arguments(["--endpoint", "folder/browser-endpoint.json"]) == BrowserArguments(
        Path("folder/browser-endpoint.json")
    )


@pytest.mark.parametrize(
    ("arguments", "why"),
    [
        ([], "No endpoint file given, so ReflektorTTS could not read the captions."),
        (["--endpoint"], "Nothing given after --endpoint."),
        (["--endpoint", "a.json", "--endpoint", "b.json"], "--endpoint is given twice."),
        (["--endpoint", "a.json", "--other"], 'Unknown argument "--other".'),
    ],
)
def test_a_wrong_command_line_says_why_and_how_to_start_the_browser(arguments: list[str], why: str) -> None:
    with pytest.raises(ArgumentError, match=f"^{re.escape(f'{why} {USAGE}')}$"):
        parse_arguments(arguments)
