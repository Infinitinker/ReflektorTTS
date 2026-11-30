"""How the browser source in the core asks the ReflektorTTS browser for the captions of the video it
plays: the browser serves them on 127.0.0.1, at a port and with a token it writes to the file
ReflektorTTS passes it, endpoint_path() in the data folder, and both sides read and write the answers
here. It imports no wx, so the core can use it.

GET /v1/playback answers where the video is (Playback), often; GET /v1/track?key=... the caption
track it names, once for each new track. POST /v1/show brings the browser's window to the front: a
browser started while another runs asks it to, and quits. Each request carries "Authorization:
Bearer <token>"."""

import json
from dataclasses import dataclass
from pathlib import Path

from reflektortts.browser.timed_text import CaptionLine, Word
from reflektortts.user_dirs import data_dir

ENDPOINT_FILE = "browser-endpoint.json"
PLAYBACK_PATH = "/v1/playback"
TRACK_PATH = "/v1/track"
SHOW_PATH = "/v1/show"


class LinkError(ValueError):
    """What one side sent is not what the other expects."""


@dataclass(frozen=True)
class Endpoint:
    port: int
    token: str


@dataclass(frozen=True)
class TrackInfo:
    key: str
    """Names this track: a new track, even for the same video, has a new key."""
    language: str
    generated: bool
    translated_to: str | None


@dataclass(frozen=True)
class Playback:
    video: str | None
    """The ID of the video the page shows, if any."""
    seconds: float
    """Where the video was when the page last said, age seconds ago."""
    age: float
    paused: bool
    ad: bool
    track: TrackInfo | None
    """The video's caption track, if the player has downloaded one."""


def endpoint_path() -> Path:
    """Where the core reads the browser's port and token, and the desktop app tells the browser to write
    them."""
    return data_dir() / ENDPOINT_FILE


def write_endpoint(endpoint: Endpoint, path: Path) -> None:
    """Writes the file whole or not at all, so the core never reads half of it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps({"port": endpoint.port, "token": endpoint.token}), encoding="utf-8")
    partial.replace(path)


def read_endpoint(path: Path) -> Endpoint:
    """Raises OSError if the file cannot be read, LinkError if it is not an endpoint."""
    data = _object(path.read_text(encoding="utf-8"))
    port, token = data.get("port"), data.get("token")
    if not isinstance(port, int) or isinstance(port, bool) or not isinstance(token, str):
        raise LinkError(f"{path} names no port and token.")
    return Endpoint(port, token)


def encode_playback(playback: Playback | None) -> str:
    """The playback as JSON; null until the page has said where the video is."""
    if playback is None:
        return "null"
    track = playback.track
    return json.dumps(
        {
            "video": playback.video,
            "seconds": playback.seconds,
            "age": playback.age,
            "paused": playback.paused,
            "ad": playback.ad,
            "track": None if track is None else _track_info(track),
        }
    )


def decode_playback(text: str) -> Playback | None:
    if text.strip() == "null":
        return None
    data = _object(text)
    track = data.get("track")
    try:
        return Playback(
            video=_optional_str(data["video"]),
            seconds=_number(data["seconds"]),
            age=_number(data["age"]),
            paused=_bool(data["paused"]),
            ad=_bool(data["ad"]),
            track=None if track is None else _read_track_info(track),
        )
    except KeyError as error:
        raise LinkError(f"The playback has no {error}.") from error


def encode_track(info: TrackInfo, lines: tuple[CaptionLine, ...]) -> str:
    return json.dumps(
        {
            "info": _track_info(info),
            "lines": [
                {
                    "start_ms": line.start_ms,
                    "end_ms": line.end_ms,
                    "text": line.text,
                    "words": [[word.start_ms, word.text] for word in line.words],
                }
                for line in lines
            ],
        }
    )


def decode_track(text: str) -> tuple[TrackInfo, tuple[CaptionLine, ...]]:
    data = _object(text)
    lines = data.get("lines")
    if not isinstance(lines, list):
        raise LinkError("The track has no lines.")
    return _read_track_info(data.get("info")), tuple(_read_line(line) for line in lines)


def _track_info(info: TrackInfo) -> dict[str, object]:
    return {
        "key": info.key,
        "language": info.language,
        "generated": info.generated,
        "translated_to": info.translated_to,
    }


def _read_track_info(data: object) -> TrackInfo:
    if not isinstance(data, dict):
        raise LinkError("A track's info is not an object.")
    try:
        return TrackInfo(
            key=_str(data["key"]),
            language=_str(data["language"]),
            generated=_bool(data["generated"]),
            translated_to=_optional_str(data["translated_to"]),
        )
    except KeyError as error:
        raise LinkError(f"A track's info has no {error}.") from error


def _read_line(data: object) -> CaptionLine:
    if not isinstance(data, dict) or not isinstance(data.get("words"), list):
        raise LinkError("A caption line is not an object with words.")
    words = []
    for word in data["words"]:
        if not isinstance(word, list) or len(word) != 2:  # noqa: PLR2004 - a word is its time and text
            raise LinkError("A word is not its time and text.")
        words.append(Word(_int(word[0]), _str(word[1])))
    return CaptionLine(_int(data.get("start_ms")), _int(data.get("end_ms")), _str(data.get("text")), tuple(words))


def _object(text: str) -> dict[str, object]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise LinkError(f"Not JSON: {error}") from error
    if not isinstance(data, dict):
        raise LinkError("Not a JSON object.")
    return data


def _str(value: object) -> str:
    if not isinstance(value, str):
        raise LinkError(f"{value!r} is not a string.")
    return value


def _optional_str(value: object) -> str | None:
    return None if value is None else _str(value)


def _bool(value: object) -> bool:
    if not isinstance(value, bool):
        raise LinkError(f"{value!r} is not true or false.")
    return value


def _int(value: object) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise LinkError(f"{value!r} is not a whole number.")
    return value


def _number(value: object) -> float:
    if not isinstance(value, int | float) or isinstance(value, bool):
        raise LinkError(f"{value!r} is not a number.")
    return float(value)
