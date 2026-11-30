"""The terminal the desktop app was started from, while it reads its options: a release's
reflektortts.exe, like pythonw, has no console of its own, so --help and option errors would print
nowhere. Started from a terminal, it prints to that one; double-clicked or started at sign-in, it has
none to print to and opens none. Elsewhere than on Windows this does nothing."""

import ctypes
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

ATTACH_PARENT_PROCESS = 0xFFFFFFFF
"""AttachConsole's process ID for the console of the process that started this one."""


@contextmanager
def printing_to_parent_terminal() -> Iterator[None]:
    """Inside, what a process without output of its own prints goes to the terminal that started it,
    if any. After, the terminal is let go, so a Ctrl+C typed there no longer reaches the app."""
    if sys.platform != "win32" or sys.stdout is not None:
        yield
        return
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.AttachConsole.argtypes = [ctypes.c_uint32]
    if not kernel32.AttachConsole(ATTACH_PARENT_PROCESS):
        yield
        return
    stdout, stderr = sys.stdout, sys.stderr
    try:
        with Path("CONOUT$").open("w", encoding="utf-8") as terminal:
            sys.stdout = sys.stderr = terminal
            try:
                yield
            finally:
                sys.stdout, sys.stderr = stdout, stderr
    finally:
        kernel32.FreeConsole()
