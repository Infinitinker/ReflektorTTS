"""The browser's caption server: it answers the core and a browser started again, with the token, and no web page."""

import json
import urllib.error
import urllib.request
from collections.abc import Iterator

import pytest

from reflektortts.browser.captions import Captions
from reflektortts.browser.link import Endpoint, decode_playback, decode_track
from reflektortts.browser.server import CaptionServer

TRACK = json.dumps(
    {
        "type": "track",
        "url": "https://www.youtube.com/api/timedtext?v=abc&lang=en",
        "body": json.dumps({"events": [{"tStartMs": 0, "dDurationMs": 1000, "segs": [{"utf8": "Hi."}]}]}),
    }
)

_local = urllib.request.build_opener(urllib.request.ProxyHandler({}))


@pytest.fixture
def served() -> Iterator[tuple[Captions, Endpoint]]:
    captions = Captions()
    server = CaptionServer(captions, on_show=lambda: None)
    endpoint = server.start()
    yield captions, endpoint
    server.stop()


def get(endpoint: Endpoint, path: str, headers: dict[str, str] | None = None) -> tuple[int, str]:
    sent = {"Authorization": f"Bearer {endpoint.token}"} if headers is None else headers
    request = urllib.request.Request(f"http://127.0.0.1:{endpoint.port}{path}", headers=sent)
    try:
        with _local.open(request, timeout=5) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def test_the_playback_is_null_until_the_page_says_where_the_video_is(served: tuple[Captions, Endpoint]) -> None:
    assert get(served[1], "/v1/playback") == (200, "null")


def test_the_playback_and_its_track_are_served(served: tuple[Captions, Endpoint]) -> None:
    captions, endpoint = served
    captions.receive(TRACK)
    captions.receive(json.dumps({"type": "time", "video": "abc", "seconds": 0.5, "paused": True, "ad": False}))

    _, body = get(endpoint, "/v1/playback")
    playback = decode_playback(body)
    assert playback is not None
    assert playback.track is not None
    status, body = get(endpoint, f"/v1/track?key={playback.track.key}")

    assert status == 200
    assert [line.text for line in decode_track(body)[1]] == ["Hi."]


def test_a_track_no_longer_kept_is_not_found(served: tuple[Captions, Endpoint]) -> None:
    assert get(served[1], "/v1/track?key=abc/9")[0] == 404


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Bearer wrong"},
        {"Authorization": "TOKEN", "Origin": "https://www.youtube.com"},
    ],
)
def test_a_request_without_the_token_or_from_a_page_is_refused(
    served: tuple[Captions, Endpoint], headers: dict[str, str]
) -> None:
    endpoint = served[1]
    if headers.get("Authorization") == "TOKEN":
        headers = {**headers, "Authorization": f"Bearer {endpoint.token}"}

    assert get(endpoint, "/v1/playback", headers)[0] == 403


def test_a_browser_started_again_brings_the_window_to_the_front() -> None:
    shown: list[bool] = []
    server = CaptionServer(Captions(), on_show=lambda: shown.append(True))
    endpoint = server.start()
    try:
        assert post(endpoint, "/v1/show", {"Authorization": f"Bearer {endpoint.token}"}) == 200
        assert post(endpoint, "/v1/show", {"Authorization": "Bearer wrong"}) == 403
    finally:
        server.stop()

    assert shown == [True]


def post(endpoint: Endpoint, path: str, headers: dict[str, str]) -> int:
    request = urllib.request.Request(f"http://127.0.0.1:{endpoint.port}{path}", method="POST", headers=headers)
    try:
        with _local.open(request, timeout=5) as response:
            return int(response.status)
    except urllib.error.HTTPError as error:
        return error.code
