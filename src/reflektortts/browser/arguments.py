"""Reads the browser's command line: --endpoint FILE, where to write the port and token the core
reads the captions with (link.py). ReflektorTTS passes it when it opens the browser, so a browser
started by hand, without it, says how to open it instead of browsing without being read."""

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

OPEN_FROM_APP = (
    "Open the ReflektorTTS browser from ReflektorTTS: start ReflektorTTS, then choose Open ReflektorTTS "
    "browser in its Status tab or in the menu of its icon next to the clock."
)
"""What a browser started without ReflektorTTS's arguments tells the user."""


class ArgumentError(Exception):
    """The command line is not one ReflektorTTS starts the browser with; str() says what is wrong."""


@dataclass(frozen=True)
class BrowserArguments:
    endpoint: Path


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise ArgumentError(message)


def parse_arguments(arguments: Sequence[str]) -> BrowserArguments:
    """Raises ArgumentError if --endpoint is missing or an argument is unknown."""
    parser = _Parser(prog="reflektortts-browser", add_help=False)
    parser.add_argument("--endpoint", type=Path, required=True)
    return BrowserArguments(parser.parse_args(arguments).endpoint)
