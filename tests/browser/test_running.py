"""Finding a browser that runs already, and asking it to come to the front."""

import socket
from pathlib import Path

from reflektortts.browser.captions import Captions
from reflektortts.browser.link import Endpoint, write_endpoint
from reflektortts.browser.running import show_running
from reflektortts.browser.server import CaptionServer


def test_a_running_browser_is_asked_to_come_to_the_front(tmp_path: Path) -> None:
    shown: list[bool] = []
    server = CaptionServer(Captions(), on_show=lambda: shown.append(True))
    write_endpoint(server.start(), tmp_path / "endpoint.json")
    try:
        assert show_running(tmp_path / "endpoint.json")
    finally:
        server.stop()

    assert shown == [True]


def test_without_an_endpoint_file_no_browser_runs(tmp_path: Path) -> None:
    assert not show_running(tmp_path / "endpoint.json")


def test_a_file_left_by_a_browser_that_was_killed_names_none_that_runs(tmp_path: Path) -> None:
    with socket.socket() as unused:
        unused.bind(("127.0.0.1", 0))
        port = unused.getsockname()[1]
    write_endpoint(Endpoint(port=port, token="gone"), tmp_path / "endpoint.json")  # noqa: S106 - not a secret

    assert not show_running(tmp_path / "endpoint.json")
