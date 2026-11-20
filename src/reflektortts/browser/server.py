"""Serves the captions the browser keeps to the browser source in the core, on 127.0.0.1 at a port the
system picks (link.py describes the requests). Only a request with the token is answered; one that
carries an Origin, which browsers add and the core never does, is refused, so the pages open in
the browser itself cannot read it."""

import hmac
import logging
import secrets
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from reflektortts.browser.captions import Captions
from reflektortts.browser.link import PLAYBACK_PATH, TRACK_PATH, Endpoint, encode_playback, encode_track

HOST = "127.0.0.1"

logger = logging.getLogger(__name__)


class CaptionServer:
    def __init__(self, captions: Captions) -> None:
        self._token = secrets.token_urlsafe(32)
        captions_, token = captions, self._token

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                given = self.headers.get("Authorization", "")
                if self.headers.get("Origin") is not None or not hmac.compare_digest(given, f"Bearer {token}"):
                    self._answer(HTTPStatus.FORBIDDEN, '{"error": "Refused"}')
                    return
                address = urlsplit(self.path)
                if address.path == PLAYBACK_PATH:
                    self._answer(HTTPStatus.OK, encode_playback(captions_.playback()))
                elif address.path == TRACK_PATH:
                    track = captions_.track(parse_qs(address.query).get("key", [""])[0])
                    if track is None:
                        self._answer(HTTPStatus.NOT_FOUND, '{"error": "No such track"}')
                    else:
                        self._answer(HTTPStatus.OK, encode_track(*track))
                else:
                    self._answer(HTTPStatus.NOT_FOUND, '{"error": "No such path"}')

            def _answer(self, status: HTTPStatus, body: str) -> None:
                data = body.encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002 - http.server's name
                logger.debug(format, *args)

        self._server = ThreadingHTTPServer((HOST, 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, name="caption-server", daemon=True)

    def start(self) -> Endpoint:
        """Starts serving; returns where, for the endpoint file."""
        self._thread.start()
        return Endpoint(port=self._server.server_address[1], token=self._token)

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
