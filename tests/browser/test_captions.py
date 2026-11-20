"""Keeping each video's caption track and where the video is, as the page script sends them."""

import json

import pytest

from reflektortts.browser.captions import HANDLER, KEPT_VIDEOS, Captions, page_script
from reflektortts.browser.link import TrackInfo


class Clock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now


def track(video: str, query: str = "lang=en", text: str = "Hello there.") -> str:
    body = {"events": [{"tStartMs": 1000, "dDurationMs": 2000, "segs": [{"utf8": text}]}]}
    url = f"https://www.youtube.com/api/timedtext?v={video}&{query}"
    return json.dumps({"type": "track", "url": url, "body": json.dumps(body)})


def time(video: str | None, seconds: float, *, paused: bool = False, ad: bool = False) -> str:
    return json.dumps({"type": "time", "video": video, "seconds": seconds, "paused": paused, "ad": ad})


def test_nothing_is_known_until_the_page_says_where_the_video_is() -> None:
    assert Captions().playback() is None


def test_the_playback_gives_the_videos_time_its_age_and_its_track() -> None:
    clock = Clock()
    captions = Captions(clock)
    captions.receive(track("abc", "lang=en&kind=asr&tlang=pl"))
    captions.receive(time("abc", 12.5))
    clock.now += 0.25

    playback = captions.playback()

    assert playback is not None
    assert (playback.video, playback.seconds, playback.age, playback.paused, playback.ad) == (
        "abc",
        12.5,
        0.25,
        False,
        False,
    )
    assert playback.track == TrackInfo(key="abc/1", language="en", generated=True, translated_to="pl")


def test_a_kept_track_is_served_whole_by_its_key() -> None:
    captions = Captions()
    captions.receive(track("abc"))

    served = captions.track("abc/1")

    assert served is not None
    assert [line.text for line in served[1]] == ["Hello there."]


def test_the_videos_track_is_still_there_after_an_ads_track() -> None:
    captions = Captions()
    captions.receive(track("abc"))
    captions.receive(track("ad"))
    captions.receive(time("abc", 30.0, ad=True))

    playback = captions.playback()

    assert playback is not None
    assert playback.ad
    assert playback.track is not None
    assert playback.track.key == "abc/1"


def test_a_new_track_for_a_video_takes_a_new_key_and_the_old_one_is_gone() -> None:
    captions = Captions()
    captions.receive(track("abc"))
    captions.receive(track("abc", "lang=pl"))

    assert captions.track("abc/1") is None
    assert captions.track("abc/2") is not None


def test_only_the_latest_videos_tracks_are_kept() -> None:
    captions = Captions()
    for index in range(KEPT_VIDEOS + 1):
        captions.receive(track(f"video{index}"))

    assert captions.track("video0/1") is None
    assert captions.track(f"video{KEPT_VIDEOS}/{KEPT_VIDEOS + 1}") is not None


def test_a_track_that_cannot_be_read_is_dropped(caplog: pytest.LogCaptureFixture) -> None:
    captions = Captions()
    captions.receive(
        json.dumps({"type": "track", "url": "https://www.youtube.com/api/timedtext?v=a&lang=en", "body": "x"})
    )

    assert captions.track("a/1") is None
    assert "Could not read a caption track" in caplog.text


def test_a_message_the_page_script_never_sends_is_dropped(caplog: pytest.LogCaptureFixture) -> None:
    Captions().receive('{"type": "script"}')

    assert "Dropped a message from the page" in caplog.text


def test_the_page_script_sends_under_the_handlers_name() -> None:
    assert f'"{HANDLER}"' in page_script()
