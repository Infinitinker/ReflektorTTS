"""The browser source: the phrase being spoken at the video's time, and errors the user can act on."""

from pathlib import Path

import pytest

from reflektortts.browser.link import TrackInfo
from reflektortts.browser.timed_text import CaptionLine, Word
from reflektortts.languages import Languages
from reflektortts.sources.browser.client import BrowserClient
from reflektortts.sources.browser.errors import BrowserError, NotAnsweringError
from reflektortts.sources.browser.source import RETRY_AFTER, STARTUP_GRACE, TRACK_GRACE, BrowserSource
from tests.sources.browser.fake_browser import FakeBrowser

ENGLISH = Languages(input="en", output="pl")
INFO = TrackInfo(key="abc/1", language="en", generated=False, translated_to=None)
LINES = (
    CaptionLine(1000, 3000, "So I went to the shop", (Word(1000, "So I went to the shop"),)),
    CaptionLine(3000, 5000, "and bought bread.", (Word(3000, "and bought bread."),)),
)


class Clock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def browser(tmp_path: Path) -> FakeBrowser:
    return FakeBrowser(tmp_path)


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def source(browser: FakeBrowser, clock: Clock) -> BrowserSource:
    return BrowserSource("captions", 0.2, BrowserClient(browser.endpoint_file, browser.open_url), clock)


def test_the_whole_sentence_is_read_from_its_first_line(browser: FakeBrowser, source: BrowserSource) -> None:
    browser.play(INFO, LINES, seconds=1.5)

    assert source.read(ENGLISH) == "So I went to the shop and bought bread."


def test_a_playing_video_is_read_where_it_is_now(browser: FakeBrowser, source: BrowserSource) -> None:
    browser.play(INFO, LINES, seconds=0.5, age=0.6)

    assert source.read(ENGLISH) is not None
    browser.play(INFO, LINES, seconds=0.5, age=0.6, paused=True)
    assert source.read(ENGLISH) is None


def test_the_track_is_asked_for_once(browser: FakeBrowser, source: BrowserSource) -> None:
    browser.play(INFO, LINES, seconds=1.5)

    source.read(ENGLISH)
    source.read(ENGLISH)

    assert browser.asked.count("/v1/track") == 1


@pytest.mark.parametrize("fields", [{"ad": True}, {"video": None}])
def test_nothing_is_read_during_an_ad_or_away_from_a_video(
    browser: FakeBrowser, source: BrowserSource, fields: dict[str, object]
) -> None:
    browser.play(INFO, LINES, seconds=1.5, **fields)

    assert source.read(ENGLISH) is None


def test_nothing_is_read_before_the_page_says_where_the_video_is(source: BrowserSource) -> None:
    assert source.read(ENGLISH) is None


def test_captions_in_another_language_are_an_error(browser: FakeBrowser, source: BrowserSource) -> None:
    browser.play(TrackInfo(key="abc/1", language="de", generated=False, translated_to=None), LINES, seconds=1.5)

    with pytest.raises(BrowserError, match="captions are in German, not English: choose English captions"):
        source.read(ENGLISH)


def test_captions_youtube_translated_are_in_the_language_it_translated_to(
    browser: FakeBrowser, source: BrowserSource
) -> None:
    browser.play(TrackInfo(key="abc/1", language="de", generated=True, translated_to="en"), LINES, seconds=1.5)

    assert source.read(ENGLISH) is not None


def test_a_video_without_captions_is_an_error_after_a_moment(
    browser: FakeBrowser, source: BrowserSource, clock: Clock
) -> None:
    browser.play(None)

    assert source.read(ENGLISH) is None
    clock.now += TRACK_GRACE
    with pytest.raises(BrowserError, match="CC button"):
        source.read(ENGLISH)


def test_a_browser_that_does_not_answer_is_an_error_after_it_has_had_time_to_start(
    browser: FakeBrowser, source: BrowserSource, clock: Clock
) -> None:
    browser.answering = False

    assert source.read(ENGLISH) is None
    clock.now += STARTUP_GRACE + RETRY_AFTER
    with pytest.raises(NotAnsweringError):
        source.read(ENGLISH)
    browser.answering = True
    with pytest.raises(NotAnsweringError):
        source.read(ENGLISH)  # Not asked again yet.
    clock.now += RETRY_AFTER
    assert source.read(ENGLISH) is None


def test_a_closed_browser_is_one_that_does_not_answer(
    browser: FakeBrowser, source: BrowserSource, clock: Clock
) -> None:
    browser.endpoint_file.unlink()
    clock.now += STARTUP_GRACE

    with pytest.raises(NotAnsweringError):
        source.read(ENGLISH)


def test_a_track_the_browser_no_longer_keeps_is_not_read(browser: FakeBrowser, source: BrowserSource) -> None:
    browser.play(INFO, LINES, seconds=1.5)
    del browser.tracks[INFO.key]

    assert source.read(ENGLISH) is None
