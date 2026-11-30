"""The terminal the desktop app was started from, used only by a process without output of its own."""

import sys

from reflektortts.desktop.system.console import printing_to_parent_terminal


def test_a_process_with_output_of_its_own_keeps_it() -> None:
    stdout, stderr = sys.stdout, sys.stderr

    with printing_to_parent_terminal():
        assert sys.stdout is stdout
        assert sys.stderr is stderr

    assert sys.stdout is stdout
    assert sys.stderr is stderr
