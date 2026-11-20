"""The messages the browser's page script (captions.js) sends: a caption track the player downloaded,
or the video's time. A page could send anything under their name, so each is checked before use."""

import json
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

MAX_LENGTH = 8_000_000
"""The longest message read, in characters: the track of a video of several hours."""


class PageMessageError(ValueError):
    """A message that is not one the page script sends."""


@dataclass(frozen=True)
class TrackMessage:
    language: str
    """The track's language code, e.g. "en"."""
    generated: bool
    """Whether YouTube generated the track by speech recognition."""
    translated_to: str | None
    """The language YouTube translated the track into, if it did."""
    body: str


@dataclass(frozen=True)
class TimeMessage:
    seconds: float
    paused: bool


def read_message(text: str) -> TrackMessage | TimeMessage:
    """The message text holds; raises PageMessageError if it is none the page script sends."""
    if len(text) > MAX_LENGTH:
        raise PageMessageError(f"A message of {len(text)} characters is too long.")
    try:
        message = json.loads(text)
    except json.JSONDecodeError as error:
        raise PageMessageError(f"Not JSON: {error}") from error
    if not isinstance(message, dict):
        raise PageMessageError("Not a JSON object.")
    match message.get("type"):
        case "track":
            return _track(message)
        case "time":
            return _time(message)
        case kind:
            raise PageMessageError(f"Unknown type {kind!r}.")


def _track(message: dict[str, object]) -> TrackMessage:
    url, body = message.get("url"), message.get("body")
    if not isinstance(url, str) or not isinstance(body, str):
        raise PageMessageError("A track needs its url and body as strings.")
    query = parse_qs(urlsplit(url).query)
    language = query.get("lang", [""])[0]
    if not language:
        raise PageMessageError("A track's address names no language.")
    return TrackMessage(
        language=language,
        generated=query.get("kind", [""])[0] == "asr",
        translated_to=query.get("tlang", [None])[0],
        body=body,
    )


def _time(message: dict[str, object]) -> TimeMessage:
    seconds, paused = message.get("seconds"), message.get("paused")
    # bool is an int in Python, so it is ruled out first.
    if isinstance(seconds, bool) or not isinstance(seconds, int | float) or not isinstance(paused, bool):
        raise PageMessageError("A time needs its seconds as a number and paused as true or false.")
    if not 0 <= seconds < float("inf"):
        raise PageMessageError(f"A time of {seconds} seconds is not a video's.")
    return TimeMessage(seconds=float(seconds), paused=paused)
