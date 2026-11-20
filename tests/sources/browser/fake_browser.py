"""A fake ReflektorTTS browser for the browser source's tests: answers the client's requests as the
caption server would, without a server."""

import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from reflektortts.browser.link import (
    PLAYBACK_PATH,
    TRACK_PATH,
    Endpoint,
    Playback,
    TrackInfo,
    encode_playback,
    encode_track,
    write_endpoint,
)
from reflektortts.browser.timed_text import CaptionLine

TOKEN = "token"  # noqa: S105 - the fake's, not a secret


class FakeBrowser:
    def __init__(self, folder: Path) -> None:
        self.endpoint_file = folder / "browser-endpoint.json"
        write_endpoint(Endpoint(port=50000, token=TOKEN), self.endpoint_file)
        self.answering = True
        self.playback: Playback | None = None
        self.tracks: dict[str, tuple[TrackInfo, tuple[CaptionLine, ...]]] = {}
        self.asked: list[str] = []

    def play(self, info: TrackInfo | None, lines: tuple[CaptionLine, ...] = (), **fields: object) -> None:
        """Shows a video with the track, at the time and in the state fields give."""
        values: dict[str, object] = {"video": "abc", "seconds": 0.0, "age": 0.0, "paused": False, "ad": False}
        values.update(fields)
        self.playback = Playback(track=info, **values)  # type: ignore[arg-type]  # The test's own values.
        if info is not None:
            self.tracks[info.key] = (info, lines)

    def open_url(self, request: urllib.request.Request, _timeout: float) -> bytes:
        if not self.answering:
            raise urllib.error.URLError(ConnectionRefusedError())
        if request.get_header("Authorization") != f"Bearer {TOKEN}":
            raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", Message(), None)
        address = urlsplit(request.full_url)
        self.asked.append(address.path)
        if address.path == PLAYBACK_PATH:
            return b"null" if self.playback is None else encode_playback(self.playback).encode()
        track = self.tracks.get(parse_qs(address.query)["key"][0]) if address.path == TRACK_PATH else None
        if track is None:
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", Message(), None)
        return encode_track(*track).encode()
