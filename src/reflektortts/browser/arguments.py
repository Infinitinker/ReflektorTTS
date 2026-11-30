"""Reads the browser's command line: --endpoint <file>, where to write the port and token the core
reads the captions with (link.py). ReflektorTTS passes it when it opens the browser. A missing,
unknown or repeated argument raises ArgumentError, worded as the sidebar's (native/sidebar), ending
with how to start the browser."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

ENDPOINT = "--endpoint"
USAGE = f"Start it as: reflektortts-browser {ENDPOINT} <file>"


class ArgumentError(Exception):
    """The command line is not one the browser can start with; str() says why and how to start it."""

    def __init__(self, what: str) -> None:
        super().__init__(f"{what} {USAGE}")


@dataclass(frozen=True)
class BrowserArguments:
    endpoint: Path


def parse_arguments(arguments: Sequence[str]) -> BrowserArguments:
    endpoint: str | None = None
    remaining = iter(arguments)
    for name in remaining:
        if name != ENDPOINT:
            raise ArgumentError(f'Unknown argument "{name}".')
        if endpoint is not None:
            raise ArgumentError(f"{name} is given twice.")
        endpoint = next(remaining, None)
        if endpoint is None:
            raise ArgumentError(f"Nothing given after {name}.")
    if endpoint is None:
        raise ArgumentError("No endpoint file given, so ReflektorTTS could not read the captions.")
    return BrowserArguments(Path(endpoint))
