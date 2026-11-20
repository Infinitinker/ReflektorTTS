"""The volume of one application's sound, as in the system's volume mixer; one implementation per OS."""

import logging
import sys
from collections.abc import Callable
from typing import Protocol

import psutil

logger = logging.getLogger(__name__)


class AppVolume(Protocol):
    """A process's volume, from 0.0 to 1.0. Calls may raise if the process has stopped playing."""

    def get(self) -> float: ...

    def set(self, level: float) -> None: ...


type OpenAppVolume = Callable[[int], AppVolume | None]
"""Finds the sound of a process and of the processes it started, by its PID; None while they play none."""


class DuckingUnavailableError(Exception):
    """ReflektorTTS cannot lower an app's volume on this operating system yet."""


def system_app_volume() -> OpenAppVolume:
    if sys.platform == "win32":
        from reflektortts.ducking.windows import open_sessions_volume

        return lambda pid: open_sessions_volume(process_tree(pid))
    raise DuckingUnavailableError("Lowering an app’s sound is not available on this system yet.")


def process_tree(pid: int) -> set[int]:
    """The process and the processes it started, and theirs: an app may play its sound from a process
    of its own, as the ReflektorTTS browser does from its web view's."""
    pids = {pid}
    try:
        pids.update(child.pid for child in psutil.Process(pid).children(recursive=True))
    except psutil.Error as error:
        logger.debug("Cannot list the processes %d started: %s", pid, error)
    return pids
