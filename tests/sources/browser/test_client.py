"""The browser source's client: answers it does not expect are errors that say what to do."""

import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path

import pytest

from reflektortts.sources.browser.client import BrowserClient
from reflektortts.sources.browser.errors import BrowserError, NotAnsweringError
from tests.sources.browser.fake_browser import FakeBrowser


def test_a_browser_answering_in_another_form_is_an_error(tmp_path: Path) -> None:
    browser = FakeBrowser(tmp_path)
    client = BrowserClient(browser.endpoint_file, lambda _request, _timeout: b'{"seconds": 1}')

    with pytest.raises(BrowserError, match="update both together"):
        client.playback()


def test_a_refused_request_is_an_error(tmp_path: Path) -> None:
    def refuse(request: urllib.request.Request, _timeout: float) -> bytes:
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", Message(), None)

    with pytest.raises(BrowserError, match="update both together"):
        BrowserClient(FakeBrowser(tmp_path).endpoint_file, refuse).playback()


def test_a_request_that_times_out_is_a_browser_not_answering(tmp_path: Path) -> None:
    def wait(_request: urllib.request.Request, _timeout: float) -> bytes:
        raise TimeoutError

    with pytest.raises(NotAnsweringError):
        BrowserClient(FakeBrowser(tmp_path).endpoint_file, wait).playback()
