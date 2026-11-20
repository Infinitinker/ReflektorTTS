"""Keeps what the page script (captions.js) sends about the video the page plays: each video's caption
track, as the player last downloaded it, and where the video is. Tracks are kept for each video, so
the video's track is still there after an ad, which brings a track of its own. The page script's
messages come on the window's thread; the caption server reads them on its own."""

import logging
import threading
import time
from collections.abc import Callable
from importlib import resources

from reflektortts.browser.link import Playback, TrackInfo
from reflektortts.browser.page_messages import PageMessageError, TimeMessage, TrackMessage, read_message
from reflektortts.browser.timed_text import CaptionLine, TimedTextError, read_track

SCRIPT = "captions.js"

HANDLER = "reflektortts"
"""The name the page script sends its messages under."""

KEPT_VIDEOS = 8
"""How many videos' tracks are kept, the latest ones: going back to one of them needs no new track."""

logger = logging.getLogger(__name__)


def page_script() -> str:
    """The script the browser adds to every page; it does its work only in YouTube's."""
    return resources.files("reflektortts.browser").joinpath(SCRIPT).read_text(encoding="utf-8")


class Captions:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        self._tracks: dict[str, tuple[TrackInfo, tuple[CaptionLine, ...]]] = {}
        """Each video's track, by the video's ID."""
        self._time: TimeMessage | None = None
        self._time_at = 0.0
        self._count = 0

    def receive(self, text: str) -> None:
        """Takes a message from the page script; one it does not send is logged and dropped."""
        try:
            message = read_message(text)
        except PageMessageError as error:
            logger.warning("Dropped a message from the page: %s", error)
            return
        if isinstance(message, TrackMessage):
            self._take_track(message)
        else:
            with self._lock:
                self._time, self._time_at = message, self._clock()

    def playback(self) -> Playback | None:
        """Where the video is, and its track; None until the page has said."""
        with self._lock:
            if self._time is None:
                return None
            time_, track = self._time, self._tracks.get(self._time.video or "")
            return Playback(
                video=time_.video,
                seconds=time_.seconds,
                age=self._clock() - self._time_at,
                paused=time_.paused,
                ad=time_.ad,
                track=None if track is None else track[0],
            )

    def track(self, key: str) -> tuple[TrackInfo, tuple[CaptionLine, ...]] | None:
        """The track key names, if it is still the one kept for its video."""
        with self._lock:
            return next((track for track in self._tracks.values() if track[0].key == key), None)

    def _take_track(self, message: TrackMessage) -> None:
        try:
            lines = tuple(read_track(message.body))
        except TimedTextError as error:
            logger.warning("Could not read a caption track in %s: %s", message.language, error)
            return
        with self._lock:
            self._count += 1
            info = TrackInfo(
                key=f"{message.video}/{self._count}",
                language=message.language,
                generated=message.generated,
                translated_to=message.translated_to,
            )
            self._tracks.pop(message.video, None)
            self._tracks[message.video] = (info, lines)
            while len(self._tracks) > KEPT_VIDEOS:
                del self._tracks[next(iter(self._tracks))]
        logger.info(
            "Caption track for %s in %s%s%s: %d lines",
            message.video,
            message.language,
            ", generated" if message.generated else "",
            f", translated to {message.translated_to}" if message.translated_to else "",
            len(lines),
        )
