"""The command line options: only the desktop app can start hidden, the folders are named FOLDER in the help,
and the usage line names the program that runs."""

import sys
from pathlib import Path

import pytest

from reflektortts.arguments import parse_arguments, program_name


def test_the_desktop_app_can_start_hidden() -> None:
    assert parse_arguments("reflektortts-desktop", ["--hidden"], desktop=True).hidden
    assert not parse_arguments("reflektortts-desktop", [], desktop=True).hidden


def test_the_console_command_has_no_hidden_option() -> None:
    with pytest.raises(SystemExit):
        parse_arguments("reflektortts", ["--hidden"])


def test_the_help_calls_the_folders_folder(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        parse_arguments("reflektortts", ["--help"])

    help_text = capsys.readouterr().out
    assert "--profiles FOLDER" in help_text
    assert "--overlay FOLDER" in help_text


def test_the_usage_line_names_the_release_exe(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "reflektortts.exe"))

    assert program_name("reflektortts-desktop") == "reflektortts.exe"


def test_run_from_source_the_usage_line_names_the_command() -> None:
    assert program_name("reflektortts-desktop") == "reflektortts-desktop"
