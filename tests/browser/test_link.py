"""The endpoint file and the answers the browser's caption server gives, read back as they were written."""

from pathlib import Path

import pytest

from reflektortts.browser.link import (
    Endpoint,
    LinkError,
    Playback,
    TrackInfo,
    decode_playback,
    decode_track,
    encode_playback,
    encode_track,
    read_endpoint,
    write_endpoint,
)
from reflektortts.browser.timed_text import CaptionLine, Word

ENDPOINT = Endpoint(port=50123, token="test")  # noqa: S106 - the test's, not a secret
INFO = TrackInfo(key="abc/1", language="en", generated=True, translated_to=None)


def test_an_endpoint_is_read_back_as_written(tmp_path: Path) -> None:
    path = tmp_path / "folder" / "endpoint.json"

    write_endpoint(ENDPOINT, path)

    assert read_endpoint(path) == ENDPOINT
    assert [file.name for file in path.parent.iterdir()] == ["endpoint.json"]


@pytest.mark.parametrize(
    "text", ["", "[]", '{"port": "1", "token": "t"}', '{"port": true, "token": "t"}', '{"port": 1}']
)
def test_a_file_that_names_no_endpoint_is_refused(tmp_path: Path, text: str) -> None:
    path = tmp_path / "endpoint.json"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(LinkError):
        read_endpoint(path)


@pytest.mark.parametrize("track", [None, INFO])
def test_a_playback_is_read_back_as_written(track: TrackInfo | None) -> None:
    playback = Playback(video="abc", seconds=12.5, age=0.1, paused=False, ad=True, track=track)

    assert decode_playback(encode_playback(playback)) == playback


def test_a_track_is_read_back_as_written() -> None:
    lines = (
        CaptionLine(0, 4000, "Hello there", (Word(0, "Hello"), Word(300, " there"))),
        CaptionLine(4000, 6000, "Bye.", (Word(4000, "Bye."),)),
    )

    assert decode_track(encode_track(INFO, lines)) == (INFO, lines)


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        '{"video": "abc"}',
        '{"video": "abc", "seconds": "1", "age": 0, "paused": false, "ad": false, "track": null}',
        '{"video": "abc", "seconds": 1, "age": 0, "paused": 0, "ad": false, "track": null}',
        '{"video": "abc", "seconds": 1, "age": 0, "paused": false, "ad": false, "track": {"key": "k"}}',
    ],
)
def test_a_playback_in_another_form_is_refused(text: str) -> None:
    with pytest.raises(LinkError):
        decode_playback(text)


@pytest.mark.parametrize(
    "lines",
    [
        "null",
        '[{"start_ms": 0, "end_ms": 1, "text": "a"}]',
        '[{"start_ms": 0, "end_ms": 1, "text": "a", "words": [[0]]}]',
        '[{"start_ms": 0.5, "end_ms": 1, "text": "a", "words": []}]',
    ],
)
def test_a_track_in_another_form_is_refused(lines: str) -> None:
    info = '{"key": "k", "language": "en", "generated": false, "translated_to": null}'

    with pytest.raises(LinkError):
        decode_track(f'{{"info": {info}, "lines": {lines}}}')
