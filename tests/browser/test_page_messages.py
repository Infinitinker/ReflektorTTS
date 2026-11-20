"""Reading the page script's messages, and refusing what it never sends."""

import json

import pytest

from reflektortts.browser.page_messages import PageMessageError, TimeMessage, TrackMessage, read_message

TRACK = "https://www.youtube.com/api/timedtext?v=abc&lang=en&fmt=json3"


def message(**fields: object) -> str:
    return json.dumps(fields)


def test_a_track_names_its_video_and_language() -> None:
    track = read_message(message(type="track", url=TRACK, body="{}"))

    assert track == TrackMessage(video="abc", language="en", generated=False, translated_to=None, body="{}")


def test_a_generated_and_translated_track_says_so() -> None:
    track = read_message(message(type="track", url=TRACK + "&kind=asr&tlang=pl", body="{}"))

    assert isinstance(track, TrackMessage)
    assert (track.generated, track.translated_to) == (True, "pl")


def test_a_time_gives_the_video_where_it_is_and_whether_it_is_paused_or_an_ad() -> None:
    time = read_message(message(type="time", video="abc", seconds=12.5, paused=True, ad=False))

    assert time == TimeMessage(video="abc", seconds=12.5, paused=True, ad=False)


def test_a_time_may_name_no_video() -> None:
    time = read_message(message(type="time", video=None, seconds=0, paused=True, ad=False))

    assert isinstance(time, TimeMessage)
    assert time.video is None


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        "[1, 2]",
        message(type="script", code="alert(1)"),
        message(type="track", url=TRACK),
        message(type="track", url="https://www.youtube.com/api/timedtext?v=abc", body="{}"),
        message(type="track", url="https://www.youtube.com/api/timedtext?lang=en", body="{}"),
        message(type="time", video="abc", seconds="12", paused=False, ad=False),
        message(type="time", video="abc", seconds=True, paused=False, ad=False),
        message(type="time", video="abc", seconds=-1, paused=False, ad=False),
        message(type="time", video="abc", seconds=1, paused="no", ad=False),
        message(type="time", video="abc", seconds=1, paused=False),
        message(type="time", video="", seconds=1, paused=False, ad=False),
        message(type="time", video=5, seconds=1, paused=False, ad=False),
        '{"type": "time", "video": "abc", "seconds": NaN, "paused": false, "ad": false}',
        '{"type": "time", "video": "abc", "seconds": Infinity, "paused": false, "ad": false}',
    ],
)
def test_what_the_page_script_never_sends_is_refused(text: str) -> None:
    with pytest.raises(PageMessageError):
        read_message(text)


def test_a_message_too_long_for_any_track_is_refused() -> None:
    with pytest.raises(PageMessageError, match="too long"):
        read_message(message(type="track", url=TRACK, body="x" * 8_000_000))
