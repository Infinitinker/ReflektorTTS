"""Per-app volume on Windows: the audio sessions of an app's processes, the sliders of the volume mixer (WASAPI)."""

import threading
from collections.abc import Collection
from typing import TYPE_CHECKING, Any, cast

import comtypes
from pycaw.pycaw import AudioUtilities

if TYPE_CHECKING:
    from collections.abc import Callable

_thread = threading.local()


def _init_com() -> None:
    """COM needs initializing once on each thread that uses it."""
    if not getattr(_thread, "com_ready", False):
        # Typed through a cast: comtypes 1.5 ships its types but leaves CoInitialize untyped, which
        # strict mypy refuses to call, while older versions have no types to check against.
        cast("Callable[[], object]", comtypes.CoInitialize)()
        _thread.com_ready = True


class SessionsVolume:
    """All audio sessions of an app's processes, set together; use it on the thread that opened it."""

    def __init__(self, volumes: list[Any]) -> None:
        self._volumes = volumes

    def get(self) -> float:
        return float(self._volumes[0].GetMasterVolume())

    def set(self, level: float) -> None:
        for volume in self._volumes:
            volume.SetMasterVolume(level, None)


def open_sessions_volume(pids: Collection[int]) -> SessionsVolume | None:
    """The audio sessions of the processes with these PIDs; None if they have none."""
    _init_com()
    volumes = [session.SimpleAudioVolume for session in AudioUtilities.GetAllSessions() if session.ProcessId in pids]
    return SessionsVolume(volumes) if volumes else None
