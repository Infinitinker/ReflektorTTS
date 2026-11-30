"""Serves the captions the browser keeps to the browser source in the core, on 127.0.0.1 at a port the
system picks, and lets a browser started later bring this one's window to the front (link.py
describes the requests). Only a request with the token is answered; one that carries an Origin, which
browsers add and ReflektorTTS never does, is refused, so the pages open in the browser itself cannot
use it."""

import hmac
import logging
import secrets
import threading
from collections.abc import Callable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from reflektortts.browser.captions import Captions
from reflektortts.browser.link import (
    PLAYBACK_PATH,
    SHOW_PATH,
    TRACK_PATH,
    Endpoint,
    encode_playback,
    encode_track,
)

HOST = "127.0.0.1"

logger = logging.getLogger(__name__)


class CaptionServer:
    def __init__(self, captions: Captions, on_show: Callable[[], None]) -> None:
        """on_show brings the window to the front; it is called on the server's own thread."""
        self._server = _Server(captions, secrets.token_urlsafe(32), on_show)
        self._thread = threading.Thread(target=self._server.serve_forever, name="caption-server", daemon=True)

    def start(self) -> Endpoint:
        """Starts serving; returns where, for the endpoint file."""
        self._thread.start()
        return Endpoint(port=self._server.server_address[1], token=self._server.token)

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


class _Server(ThreadingHTTPServer):
    def __init__(self, captions: Captions, token: str, on_show: Callable[[], None]) -> None:
        super().__init__((HOST, 0), _Handler)
        self.captions = captions
        self.token = token
        self.on_show = on_show


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def do_GET(self) -> None:
        if not self._allowed():
            return
        address = urlsplit(self.path)
        if address.path == PLAYBACK_PATH:
            self._answer(HTTPStatus.OK, encode_playback(self.server.captions.playback()))
        elif address.path == TRACK_PATH:
            track = self.server.captions.track(parse_qs(address.query).get("key", [""])[0])
            if track is None:
                self._answer(HTTPStatus.NOT_FOUND, '{"error": "No such track"}')
            else:
                self._answer(HTTPStatus.OK, encode_track(*track))
        else:
            self._answer(HTTPStatus.NOT_FOUND, '{"error": "No such path"}')

    def do_POST(self) -> None:
        if not self._allowed():
            return
        if urlsplit(self.path).path == SHOW_PATH:
            self.server.on_show()
            self._answer(HTTPStatus.OK, "{}")
        else:
            self._answer(HTTPStatus.NOT_FOUND, '{"error": "No such path"}')

    def _allowed(self) -> bool:
        """Whether the request has the token and comes from no web page; answers it if not."""
        given = self.headers.get("Authorization", "")
        if self.headers.get("Origin") is None and hmac.compare_digest(given, f"Bearer {self.server.token}"):
            return True
        self._answer(HTTPStatus.FORBIDDEN, '{"error": "Refused"}')
        return False

    def _answer(self, status: HTTPStatus, body: str) -> None:
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 - http.server's name
        logger.debug(format, *args)
