"""Reading YouTube's caption tracks: written lines, and generated ones word by word."""

import json

import pytest

from reflektortts.browser.timed_text import CaptionLine, TimedTextError, Word, line_at, read_track

WRITTEN = {
    "events": [
        {"tStartMs": 0, "dDurationMs": 7000, "segs": [{"utf8": "Translated by\nsomeone"}]},
        {"tStartMs": 27100, "dDurationMs": 2580, "segs": [{"utf8": "Good morning. How are you?"}]},
    ]
}

# A generated track, as YouTube lays it out: a window's setup, then lines that overlap as the
# window rolls, with a word per piece and a line break between lines.
GENERATED = {
    "events": [
        {"tStartMs": 0, "dDurationMs": 9000, "id": 1, "wpWinPosId": 1, "wsWinStyleId": 1},
        {
            "tStartMs": 0,
            "dDurationMs": 4000,
            "wWinId": 1,
            "segs": [{"utf8": "Imagine"}, {"utf8": " being", "tOffsetMs": 600}, {"utf8": " able", "tOffsetMs": 840}],
        },
        {"tStartMs": 1840, "dDurationMs": 2160, "wWinId": 1, "aAppend": 1, "segs": [{"utf8": "\n"}]},
        {
            "tStartMs": 1840,
            "dDurationMs": 6200,
            "wWinId": 1,
            "segs": [{"utf8": "to"}, {"utf8": " build", "tOffsetMs": 160}],
        },
    ]
}


def test_a_written_line_is_one_piece_with_its_line_breaks_as_spaces() -> None:
    lines = read_track(json.dumps(WRITTEN))

    assert lines[0] == CaptionLine(0, 7000, "Translated by someone", (Word(0, "Translated by\nsomeone"),))
    assert lines[1].text == "Good morning. How are you?"


def test_a_generated_line_has_each_word_with_its_time() -> None:
    lines = read_track(json.dumps(GENERATED))

    assert [line.text for line in lines] == ["Imagine being able", "to build"]
    assert lines[0].words == (Word(0, "Imagine"), Word(600, "being"), Word(840, "able"))
    assert lines[1].words == (Word(1840, "to"), Word(2000, "build"))


def test_the_line_shown_is_the_last_started_of_those_showing() -> None:
    lines = read_track(json.dumps(GENERATED))

    assert line_at(lines, 1000) == lines[0]
    assert line_at(lines, 2000) == lines[1]
    assert line_at(lines, 9000) is None


@pytest.mark.parametrize("body", ["<timedtext/>", "[]", '{"wireMagic": "pb3"}'])
def test_a_track_in_another_form_is_refused(body: str) -> None:
    with pytest.raises(TimedTextError):
        read_track(body)
