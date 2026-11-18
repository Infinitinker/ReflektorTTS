"""Finds running apps, and other programs with a profile, by their executable's name and, where
the profile lists builds, its SHA-256."""

import logging
import sys
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath

import psutil

from reflektortts.apps.executable import ExecutableError, executable_sha256
from reflektortts.profiles.model import Executable, Profile

logger = logging.getLogger(__name__)

CUT_NAME_BYTES = 15
"""Linux keeps at most this many bytes of a process's name (its comm). psutil gives the full name
only when the program's path, the command line's first argument, starts with it, which a script run
through its #! line does not: its first argument is the interpreter."""


@dataclass(frozen=True)
class ProcessInfo:
    pid: int
    name: str


@dataclass(frozen=True)
class RunningApp:
    profile: Profile
    process: ProcessInfo
    build: str | None = None
    """The executable's SHA-256, if the profile lists builds and it could be read."""
    supported: bool = True
    """False for a build the profile does not list: it is neither read nor given the overlay."""


def running_processes() -> list[ProcessInfo]:
    processes = []
    for process in psutil.process_iter(["pid", "name"]):
        name = process.info["name"]
        if not name:
            continue
        if sys.platform == "linux" and len(_name_bytes(name)) == CUT_NAME_BYTES:
            name = full_name(name, _command_line(process))
        processes.append(ProcessInfo(pid=process.info["pid"], name=name))
    return processes


def full_name(name: str, command_line: Sequence[str]) -> str:
    """The name of a process whose name Linux may have cut to CUT_NAME_BYTES: the file name of the
    program or of the script it runs, the command line's first two arguments, that starts with it;
    else the name as it is."""
    cut = _name_bytes(name)
    if len(cut) != CUT_NAME_BYTES:
        return name
    for argument in command_line[:2]:
        candidate = PurePosixPath(argument).name
        if _name_bytes(candidate).startswith(cut):
            return candidate
    return name


def _name_bytes(name: str) -> bytes:
    """A name's bytes as Linux keeps them: psutil decodes them as UTF-8, keeping a letter Linux cut
    in half as an escape."""
    return name.encode("utf-8", "surrogateescape")


def _command_line(process: psutil.Process) -> list[str]:
    """The process's command line, or none if it cannot be read: another user's, or one that ended."""
    try:
        return process.cmdline()
    except psutil.Error:
        return []


class Builds:
    """Identifies builds, hashing each process's executable once: a big executable takes a moment
    to hash, and the detector looks every few seconds."""

    def __init__(self, sha256: Callable[[int], str] = executable_sha256) -> None:
        self._sha256 = sha256
        self._known: dict[ProcessInfo, str | None] = {}

    def of(self, process: ProcessInfo) -> str | None:
        """The SHA-256 of the process's executable, or None if it cannot be read."""
        if process not in self._known:
            try:
                self._known[process] = self._sha256(process.pid)
            except ExecutableError as error:
                logger.warning("Cannot identify %s: %s", process.name, error)
                self._known[process] = None
        return self._known[process]


def find_running_apps(
    profiles: Sequence[Profile],
    list_processes: Callable[[], Iterable[ProcessInfo]] = running_processes,
    builds: Builds | None = None,
) -> list[RunningApp]:
    """Returns every running process that a profile's executables name, in process order; a
    build no profile lists is returned as not supported.

    Several profiles can name one executable when they list different builds of it (e.g. a
    retail and a Steam build); the build decides. Names are compared case-insensitively, since
    Windows ignores case in file names.
    """
    builds = builds or Builds()
    by_name: dict[str, list[tuple[Profile, Executable]]] = {}
    for profile in profiles:
        for executable in profile.match.executables:
            by_name.setdefault(executable.name.lower(), []).append((profile, executable))
    apps = []
    for process in list_processes():
        candidates = by_name.get(process.name.lower())
        if not candidates:
            continue
        any_build = next((profile for profile, executable in candidates if not executable.sha256), None)
        if any_build is not None:
            apps.append(RunningApp(any_build, process))
            continue
        build = builds.of(process)
        listing = next((profile for profile, executable in candidates if build in executable.sha256), None)
        if listing is not None:
            apps.append(RunningApp(listing, process, build))
        else:
            apps.append(RunningApp(candidates[0][0], process, build, supported=False))
    return apps
