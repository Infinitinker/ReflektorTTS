"""Starting the ReflektorTTS browser from the desktop app."""

import subprocess
import sys
from pathlib import Path

import pytest

from reflektortts.desktop.system.browser import PROGRAM, BrowserMissingError, browser_program, open_browser


def test_the_browser_is_next_to_the_python_or_program_that_runs_reflektortts() -> None:
    assert browser_program() == Path(sys.executable).parent / PROGRAM


def test_the_browser_is_told_where_to_write_its_endpoint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    program = tmp_path / PROGRAM
    program.touch()
    started: list[list[str]] = []
    monkeypatch.setattr(subprocess, "Popen", started.append)

    open_browser(program, tmp_path / "endpoint.json")

    assert started == [[str(program), "--endpoint", str(tmp_path / "endpoint.json")]]


def test_a_missing_browser_says_how_to_get_it_back(tmp_path: Path) -> None:
    with pytest.raises(BrowserMissingError, match=f"{PROGRAM} is missing next to Python"):
        open_browser(tmp_path / PROGRAM, tmp_path / "endpoint.json")
