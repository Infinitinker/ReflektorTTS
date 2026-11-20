"""Following the captions the page script sends, and writing them to the log."""

import json
import logging

import pytest

from reflektortts.browser.captions import HANDLER, Captions, page_script

TRACK = {
    "type": "track",
    "url": "https://www.youtube.com/api/timedtext?v=abc&lang=en",
    "body": json.dumps({"events": [{"tStartMs": 1000, "dDurationMs": 2000, "segs": [{"utf8": "Hello there."}]}]}),
}


def time(seconds: float) -> str:
    return json.dumps({"type": "time", "seconds": seconds, "paused": False})


def test_each_line_is_logged_once_as_the_video_reaches_it(caplog: pytest.LogCaptureFixture) -> None:
    captions = Captions()
    caplog.set_level(logging.INFO)

    captions.receive(json.dumps(TRACK))
    for seconds in (0.5, 1.0, 1.5, 2.0, 3.5):
        captions.receive(time(seconds))

    assert [record.message for record in caplog.records if "Hello there." in record.message] == [
        "  1.00-3.00 s: Hello there.@1.00",
        "1.00 s: Hello there.",
    ]


def test_a_message_the_page_script_never_sends_is_dropped(caplog: pytest.LogCaptureFixture) -> None:
    Captions().receive('{"type": "script"}')

    assert "Dropped a message from the page" in caplog.text


def test_the_page_script_sends_under_the_handlers_name() -> None:
    assert f'"{HANDLER}"' in page_script()
