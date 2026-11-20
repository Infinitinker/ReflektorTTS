"""Follows the captions of the video the page plays, from what the page script (captions.js) sends:
for now it writes them to the log, line by line as the video reaches them, to show what reading
them aloud would get."""

import logging
from importlib import resources

from reflektortts.browser.page_messages import PageMessageError, TimeMessage, TrackMessage, read_message
from reflektortts.browser.timed_text import CaptionLine, TimedTextError, line_at, read_track

SCRIPT = "captions.js"

HANDLER = "reflektortts"
"""The name the page script sends its messages under."""

SAMPLE_LINES = 8
"""How many of a new track's first lines the log shows with their words' times."""

logger = logging.getLogger(__name__)


def page_script() -> str:
    """The script the browser adds to every page; it does its work only in YouTube's."""
    return resources.files("reflektortts.browser").joinpath(SCRIPT).read_text(encoding="utf-8")


class Captions:
    def __init__(self) -> None:
        self._lines: list[CaptionLine] = []
        self._shown: CaptionLine | None = None
        self._paused: bool | None = None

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
            self._follow(message)

    def _take_track(self, message: TrackMessage) -> None:
        try:
            lines = read_track(message.body)
        except TimedTextError as error:
            logger.warning("Could not read a caption track in %s: %s", message.language, error)
            return
        self._lines, self._shown = lines, None
        logger.info(
            "Caption track in %s%s%s: %d lines, %d words",
            message.language,
            ", generated" if message.generated else "",
            f", translated to {message.translated_to}" if message.translated_to else "",
            len(lines),
            sum(len(line.words) for line in lines),
        )
        for line in lines[:SAMPLE_LINES]:
            words = " ".join(f"{word.text}@{word.start_ms / 1000:.2f}" for word in line.words)
            logger.info("  %.2f-%.2f s: %s", line.start_ms / 1000, line.end_ms / 1000, words)

    def _follow(self, time: TimeMessage) -> None:
        if time.paused != self._paused:
            self._paused = time.paused
            logger.info("%s at %.2f s", "Paused" if time.paused else "Playing", time.seconds)
        line = line_at(self._lines, round(time.seconds * 1000))
        if line is not None and line != self._shown:
            logger.info("%.2f s: %s", time.seconds, line.text)
        self._shown = line
