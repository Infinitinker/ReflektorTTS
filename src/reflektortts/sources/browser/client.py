"""A client of the ReflektorTTS browser's caption server on 127.0.0.1: where the video is, and its
caption track. The port and token are read from the file the browser writes each time it starts."""

import http.client
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from urllib.parse import quote

from reflektortts.browser.link import (
    PLAYBACK_PATH,
    TRACK_PATH,
    LinkError,
    Playback,
    TrackInfo,
    decode_playback,
    decode_track,
    read_endpoint,
)
from reflektortts.browser.timed_text import CaptionLine
from reflektortts.sources.browser.errors import BrowserError, NotAnsweringError

TIMEOUT = 1.0
"""Seconds to wait for an answer; a whole track, the longest, takes a few milliseconds on 127.0.0.1."""

NOT_ANSWERING = "The ReflektorTTS browser is not answering: close it and start it again."
DIFFERENT = "The ReflektorTTS browser answered in a way this ReflektorTTS does not know: update both together."

OpenUrl = Callable[[urllib.request.Request, float], bytes]
"""Sends a request with a timeout in seconds and returns the body of the answer; raises as urllib does."""

_local = urllib.request.build_opener(urllib.request.ProxyHandler({}))
"""Never through a proxy: the system's proxy settings must not apply to 127.0.0.1."""


def open_local(request: urllib.request.Request, timeout: float) -> bytes:
    with _local.open(request, timeout=timeout) as response:
        body: bytes = response.read()
        return body


class BrowserClient:
    def __init__(self, endpoint_file: Path, open_url: OpenUrl = open_local) -> None:
        self._endpoint_file = endpoint_file
        self._open_url = open_url

    def playback(self) -> Playback | None:
        """Where the browser's video is; None until its page has said."""
        try:
            return decode_playback(self._get(PLAYBACK_PATH))
        except (LinkError, _GoneError) as error:
            raise BrowserError(DIFFERENT) from error

    def track(self, key: str) -> tuple[TrackInfo, tuple[CaptionLine, ...]] | None:
        """The track key names, or None if the browser no longer keeps it."""
        try:
            return decode_track(self._get(f"{TRACK_PATH}?key={quote(key)}"))
        except _GoneError:
            return None
        except LinkError as error:
            raise BrowserError(DIFFERENT) from error

    def _get(self, path: str) -> str:
        try:
            endpoint = read_endpoint(self._endpoint_file)
        except (OSError, LinkError) as error:
            # The browser writes the file when it starts and removes it when it closes.
            raise NotAnsweringError(NOT_ANSWERING) from error
        request = urllib.request.Request(
            f"http://127.0.0.1:{endpoint.port}{path}", headers={"Authorization": f"Bearer {endpoint.token}"}
        )
        try:
            body = self._open_url(request, TIMEOUT)
        except urllib.error.HTTPError as error:
            if error.code == http.client.NOT_FOUND:
                raise _GoneError from error
            raise BrowserError(DIFFERENT) from error
        except (OSError, http.client.HTTPException) as error:
            # URLError, refused connections and timeouts are OSErrors.
            raise NotAnsweringError(NOT_ANSWERING) from error
        try:
            return body.decode("utf-8")
        except UnicodeDecodeError as error:
            raise BrowserError(DIFFERENT) from error


class _GoneError(Exception):
    """The browser has no such track: it keeps only the latest videos' tracks."""
