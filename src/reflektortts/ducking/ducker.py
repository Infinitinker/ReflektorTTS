"""Lowers the app's sound while the narrator speaks, lektor style, and brings it back afterwards."""

import logging
import math
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

from reflektortts.apps.detector import ProcessInfo
from reflektortts.ducking.records import DuckRecords
from reflektortts.ducking.volume import AppVolume, OpenAppVolume

logger = logging.getLogger(__name__)

DEFAULT_LOWERED_VOLUME = 0.3
"""The app's volume while speaking, as a fraction of its own volume."""


@dataclass(frozen=True)
class Timing:
    fade_down: float = 0.15
    hold: float = 0.5
    """How long speech must stay silent before the app comes back, so it does not pump between lines."""
    fade_up: float = 0.4
    step: float = 0.01


DEFAULT_TIMING = Timing()


@dataclass
class _Lowered:
    app: ProcessInfo
    volume: AppVolume
    original: float
    current: float


type _Action = Callable[[_Lowered | None], _Lowered | None]


class Ducker:
    """Fades the watched app down when speech starts and back up once it has been silent for a moment.

    All volume changes happen on a thread of its own. While an app is lowered, its original volume
    is kept in records, so a later run can put it back if this one stops before restoring it.
    """

    def __init__(
        self,
        open_volume: OpenAppVolume,
        records: DuckRecords,
        *,
        enabled: bool = True,
        lowered_volume: float = DEFAULT_LOWERED_VOLUME,
        timing: Timing = DEFAULT_TIMING,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._open_volume = open_volume
        self._records = records
        self._enabled = enabled
        self._lowered_volume = lowered_volume
        self._timing = timing
        self._clock = clock
        self._sleep = sleep
        self._changed = threading.Condition()
        self._app: ProcessInfo | None = None
        self._restore_leftover = False
        self._put_back_left = False
        self._speaking = False
        self._silent_since = -math.inf
        self._stretch = 0
        """Counts stretches of speech, so an app with no sound is looked up once per stretch, not in a loop."""
        self._tried_stretch = 0
        self._closed = False
        self._thread = threading.Thread(target=self._run, name="ducker", daemon=True)
        self._thread.start()

    def watch(self, app: ProcessInfo | None, still_running: bool = False) -> None:  # noqa: FBT001, FBT002 - called as watch_sound(app, still_running)
        """Sets the app to lower; None when no app is read. still_running tells, with None, that the
        app left still runs (reading stopped, or its profile was disabled), so a lowered app gets its
        volume back now; one that exited keeps its record, for when it starts again."""
        with self._changed:
            self._app = app
            self._restore_leftover = app is not None
            self._put_back_left = still_running
            self._changed.notify()

    def speaking(self, *, active: bool) -> None:
        with self._changed:
            if active and not self._speaking:
                self._stretch += 1
            if not active and self._speaking:
                self._silent_since = self._clock()
            self._speaking = active
            self._changed.notify()

    def configure(self, *, enabled: bool, lowered_volume: float) -> None:
        with self._changed:
            self._enabled = enabled
            self._lowered_volume = lowered_volume
            self._changed.notify()

    def close(self) -> None:
        """Puts a lowered app's volume back at once and stops the thread."""
        with self._changed:
            self._closed = True
            self._changed.notify()
        self._thread.join()

    def _run(self) -> None:
        lowered: _Lowered | None = None
        while True:
            with self._changed:
                action: _Action | None = None
                while not self._closed:
                    action, timeout = self._decide(lowered)
                    if action is not None:
                        break
                    self._changed.wait(timeout)
            if action is None:
                break
            try:
                lowered = action(lowered)
            except Exception as error:  # noqa: BLE001 - another program's volume; the core goes on
                # The app may have stopped playing or exited; its record lets a later run restore it.
                logger.warning("Could not change the app's volume: %s", error)
                lowered = None
        if lowered is not None:
            try:
                self._set(lowered, lowered.original)
                self._records.remove(lowered.app.name)
            except Exception as error:  # noqa: BLE001 - another program's volume; the core goes on
                logger.warning("Could not restore the volume of %s: %s", lowered.app.name, error)

    def _decide(self, lowered: _Lowered | None) -> tuple[_Action | None, float | None]:  # noqa: PLR0911 - one for each decision
        """The next volume change, or None and how long to wait for one. Called with the lock held."""
        app = self._app
        if lowered is not None and (app is None or app.pid != lowered.app.pid):
            return (self._put_back if self._put_back_left else self._forget), None
        if app is None:
            return None, None
        if lowered is None and self._restore_leftover:
            self._restore_leftover = False
            return lambda _: self._restore(app), None

        silent_for = self._clock() - self._silent_since
        holding = not self._speaking and silent_for < self._timing.hold
        if not (self._enabled and (self._speaking or holding)):
            return (self._release, None) if lowered is not None else (None, None)
        if lowered is None:
            if self._tried_stretch == self._stretch:
                return None, None
            self._tried_stretch = self._stretch
            lowered_volume = self._lowered_volume
            return lambda _: self._lower(app, lowered_volume), None
        target = lowered.original * self._lowered_volume
        if not math.isclose(lowered.current, target, abs_tol=1e-6):
            return lambda current: self._fade_to(current, target), None
        return None, self._timing.hold - silent_for if holding else None

    def _lower(self, app: ProcessInfo, lowered_volume: float) -> _Lowered | None:
        volume = self._open_volume(app.pid)
        if volume is None:
            logger.info("%s plays no sound to lower right now", app.name)
            return None
        current = volume.get()
        # A record means an earlier run left the app lowered: the current volume is not its own.
        original = self._records.get(app.name)
        if original is None:
            original = current
        self._records.put(app.name, original)
        return self._fade_to(_Lowered(app, volume, original, current), original * lowered_volume)

    def _fade_to(self, lowered: _Lowered | None, target: float) -> _Lowered | None:
        assert lowered is not None
        seconds = self._timing.fade_down if target < lowered.current else self._timing.fade_up
        self._fade(lowered, target, seconds, interrupted=lambda: False)
        return lowered

    def _release(self, lowered: _Lowered | None) -> _Lowered | None:
        assert lowered is not None
        # Speech starting again stops the fade; the app is then lowered again from where it got to.
        if not self._fade(lowered, lowered.original, self._timing.fade_up, lambda: self._enabled and self._speaking):
            return lowered
        self._records.remove(lowered.app.name)
        return None

    def _put_back(self, lowered: _Lowered | None) -> None:
        assert lowered is not None
        self._set(lowered, lowered.original)
        self._records.remove(lowered.app.name)
        logger.info("Put the volume of %s back, as it is no longer read", lowered.app.name)

    def _forget(self, lowered: _Lowered | None) -> None:
        assert lowered is not None
        logger.info("%s exited while lowered; its volume is restored when it starts again", lowered.app.name)

    def _restore(self, app: ProcessInfo) -> None:
        original = self._records.get(app.name)
        if original is None:
            return
        volume = self._open_volume(app.pid)
        if volume is None:
            return  # Restored when the app is first lowered.
        volume.set(original)
        self._records.remove(app.name)
        logger.info("Restored the volume of %s, left lowered by an earlier run", app.name)

    def _fade(self, lowered: _Lowered, target: float, seconds: float, interrupted: Callable[[], bool]) -> bool:
        """Moves the volume to target in small steps; returns False if interrupted."""
        start = lowered.current
        steps = max(1, round(seconds / self._timing.step)) if self._timing.step > 0 else 1
        for index in range(1, steps + 1):
            if interrupted():
                return False
            self._set(lowered, target if index == steps else start + (target - start) * index / steps)
            if index < steps:
                self._sleep(self._timing.step)
        return True

    def _set(self, lowered: _Lowered, level: float) -> None:
        lowered.volume.set(level)
        lowered.current = level
