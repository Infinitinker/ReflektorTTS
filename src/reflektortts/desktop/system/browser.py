"""Starts the ReflektorTTS browser, a program of its own next to the desktop app's: in a release, next
to reflektortts.exe; run from source, the launcher pip installs next to the venv's Python. It is
started by that program, never as python -m reflektortts.browser, since ReflektorTTS recognizes it
by its executable's name. It is told where to write its port and token, --endpoint, where the core
reads them; started without it, it only says to open it from ReflektorTTS. A browser that runs
already comes to the front instead."""

import subprocess
import sys
from pathlib import Path

PROGRAM = "reflektortts-browser.exe" if sys.platform == "win32" else "reflektortts-browser"


class BrowserMissingError(Exception):
    """The browser's program is not where it should be; the message says what to do, for the user."""


def browser_program() -> Path:
    """Where the browser's program is, whether or not it is there."""
    return Path(sys.executable).parent / PROGRAM


def open_browser(program: Path, endpoint_file: Path) -> None:
    """Starts the browser, which writes its port and token to endpoint_file. Raises
    BrowserMissingError if the program is missing, OSError if it cannot be started."""
    if not program.is_file():
        if getattr(sys, "frozen", False):
            raise BrowserMissingError(
                f"The ReflektorTTS browser cannot be opened: {PROGRAM} is missing from ReflektorTTS’s folder. "
                "Install or unpack ReflektorTTS again."
            )
        raise BrowserMissingError(
            f"The ReflektorTTS browser cannot be opened: {PROGRAM} is missing next to Python. "
            "Install ReflektorTTS again with pip install -e ."
        )
    subprocess.Popen([str(program), "--endpoint", str(endpoint_file)])  # noqa: S603 - ReflektorTTS's own browser
