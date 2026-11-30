"""A stand-in for the ReflektorTTS browser in the end-to-end test: serves the captions of one paused
video on 127.0.0.1 as the browser does (src/reflektortts/browser/link.py describes the requests),
at a port it writes with a token to the endpoint file, so ReflektorTTS reads them through the
browser profile.

The test runs it as a program named like the browser's (programs.start_fake_browser), since
ReflektorTTS finds the browser by that name. It uses only the standard library: it may run without
the project's packages. Arguments: --endpoint FILE, as ReflektorTTS starts the browser.
"""

import json
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

VIDEO = "e2e-video"
TRACK_KEY = f"{VIDEO}/1"
TRACK = {"key": TRACK_KEY, "language": "en", "generated": False, "translated_to": None}
LINES = ((0, 4000, "Hello from the end-to-end"), (4000, 600_000, "test of the browser."))
"""One sentence over two lines, which ReflektorTTS reads as one."""
SECONDS = 1.0
"""Where the paused video stays: inside the sentence."""


def answers() -> dict[str, Any]:
    """The browser's answers to the requests ReflektorTTS sends, by path and track key."""
    playback = {"video": VIDEO, "seconds": SECONDS, "age": 0.0, "paused": True, "ad": False, "track": TRACK}
    lines = [{"start_ms": start, "end_ms": end, "text": text, "words": [[start, text]]} for start, end, text in LINES]
    return {"/v1/playback": playback, TRACK_KEY: {"info": TRACK, "lines": lines}}


def serve(endpoint_file: Path) -> None:
    token = secrets.token_urlsafe(32)
    bodies = {key: json.dumps(answer).encode() for key, answer in answers().items()}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.headers.get("Authorization") != f"Bearer {token}":
                self.send_error(403)
                return
            address = urlsplit(self.path)
            key = parse_qs(address.query).get("key", [""])[0] if address.path == "/v1/track" else address.path
            body = bodies.get(key)
            if body is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002 - BaseHTTPRequestHandler.log_message's signature
            """Quiet: ReflektorTTS asks five times a second."""

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    endpoint_file.parent.mkdir(parents=True, exist_ok=True)
    partial = endpoint_file.with_suffix(".partial")
    partial.write_text(json.dumps({"port": server.server_address[1], "token": token}), encoding="utf-8")
    partial.replace(endpoint_file)
    server.serve_forever()


if __name__ == "__main__":
    serve(Path(sys.argv[sys.argv.index("--endpoint") + 1]))
