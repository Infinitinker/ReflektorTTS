"""YouTube's caption tracks in their JSON form (json3): each line with its time, and for tracks that
speech recognition generated, each word with its own."""

import json
from collections.abc import Sequence
from dataclasses import dataclass


class TimedTextError(ValueError):
    """A track that is not in the JSON form YouTube's player reads."""


@dataclass(frozen=True)
class Word:
    start_ms: int
    text: str


@dataclass(frozen=True)
class CaptionLine:
    start_ms: int
    end_ms: int
    text: str
    words: tuple[Word, ...]
    """The line's pieces with their start times: one for a line someone wrote, one for each word in
    a generated one."""


def read_track(body: str) -> list[CaptionLine]:
    """The lines of a track, in the order it lists them; raises TimedTextError for another form."""
    try:
        track = json.loads(body)
    except json.JSONDecodeError as error:
        raise TimedTextError(f"Not JSON: {body[:80]!r}") from error
    events = track.get("events") if isinstance(track, dict) else None
    if not isinstance(events, list):
        raise TimedTextError("No events: not a json3 track.")
    lines = []
    for event in events:
        line = _line(event)
        if line is not None:
            lines.append(line)
    return lines


def _line(event: object) -> CaptionLine | None:
    """The line an event shows, or None for one that shows no text, such as a window's setup or
    the line break a generated track adds between lines."""
    if not isinstance(event, dict) or not isinstance(event.get("segs"), list):
        return None
    start = _number(event.get("tStartMs"))
    pieces = [piece for piece in event["segs"] if isinstance(piece, dict) and isinstance(piece.get("utf8"), str)]
    words = tuple(
        Word(start + _number(piece.get("tOffsetMs")), text) for piece in pieces if (text := piece["utf8"].strip())
    )
    if not words:
        return None
    # The pieces carry their own spaces, and a written line its own line breaks.
    text = " ".join("".join(piece["utf8"] for piece in pieces).split())
    return CaptionLine(start, start + _number(event.get("dDurationMs")), text, words)


def _number(value: object) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def line_at(lines: Sequence[CaptionLine], ms: int) -> CaptionLine | None:
    """The line shown at ms into the video: of those showing then, the one that started last."""
    showing = [line for line in lines if line.start_ms <= ms < line.end_ms]
    return max(showing, key=lambda line: line.start_ms, default=None)
