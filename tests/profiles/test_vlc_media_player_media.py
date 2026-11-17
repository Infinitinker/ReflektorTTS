"""The bundled VLC profile reading the project's test media (tests/media/vlc/) as a person would check
it in VLC: each case of cases.json laid out next to the video as VLC finds it, played by a fake VLC
at several moments, read by the VLC source through the profile's stages, in English."""

import json
import shutil
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from reflektortts.apps.detector import ProcessInfo, RunningApp
from reflektortts.core.reading import build_routes
from reflektortts.desktop.api.status import CoreStatus, hint
from reflektortts.events import ErrorEvent, LineEvent, Output
from reflektortts.languages import Languages
from reflektortts.pipeline.plugins import source_plugins, stage_plugins
from reflektortts.pipeline.runner import Runner
from reflektortts.profiles.catalog import BUNDLED_DIR
from reflektortts.profiles.loader import load_profile
from reflektortts.profiles.model import SourceSettings
from reflektortts.sources.vlc.source import VlcSource
from reflektortts.sources.vlc.web import VlcClient
from reflektortts.sources.vlc.web_settings import SettingsFile
from tests.sources.vlc.fake_vlc import FakeVlc, playlist
from tests.sources.vlc.fake_vlcrc import FRESH, with_lines

MEDIA = Path(__file__).parents[1] / "media" / "vlc"
VIDEO = MEDIA / "test-video.mp4"
LENGTH = 24
"""The video's length in seconds, as VLC reports it."""
PROFILE = load_profile(BUNDLED_DIR / "vlc-media-player-2001.json")
ENGLISH = Languages("en", "en")
"""Input and output language, as in the check in VLC: nothing is translated."""
MOMENTS = (2.0, 5.0, 8.0, 11.0, 15.0, 20.0)
"""When VLC is asked where it is: within each of the four cues with text, at 8 s within a cue
with no text, and at 20 s after the last cue."""
SPOKEN = {
    "test-video.srt": [
        "The lighthouse keeper counts three ships tonight.",
        "Is anyone out there?",
        "Keep the lamp lit. I will.",
        "Morning comes at last.",
    ],
    "test-video.vtt": [
        "Fog rolls over the harbor.",
        "Ropes and sails ready by noon.",
        "Pull harder, everyone!",
        "Land ho!",
    ],
    "test-video.ass": [
        "Steady, we turn north.",
        "The map is old, but the stars are not.",
        "Drop the anchor here.",
        "Hold fast to the rail!",
    ],
    "test-video.sbv": [
        "Gulls circle the mast.",
        "The tide turns at midnight.",
        "Raise the flag.",
        "No blank line came before this one.",
    ],
}
"""What is spoken from each readable file, in order: its markup, sound marks and dialogue dashes
gone, numbers and "&" spelled out."""
READY = with_lines(FRESH, "extraintf=http", "http-password=secret", "http-host=127.0.0.1")


def media_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = json.loads((MEDIA / "cases.json").read_text(encoding="utf-8"))
    return cases


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


class Collected:
    """A sink that keeps the lines delivered to it."""

    name = "collected"

    def __init__(self) -> None:
        self.lines: list[str] = []

    def deliver(self, event: LineEvent) -> None:
        self.lines.append(event.text)

    def close(self) -> None:
        pass


class Playback:
    """The case laid out in a folder, the fake VLC playing its video, and the profile's routes."""

    def __init__(self, case: dict[str, Any], folder: Path) -> None:
        video = folder / "media" / VIDEO.name
        subtitles = video.parent / case["placed_as"]
        subtitles.parent.mkdir(parents=True)
        shutil.copyfile(VIDEO, video)
        shutil.copyfile(MEDIA / case["subtitles"], subtitles)
        vlcrc = folder / "vlcrc"
        vlcrc.write_bytes(READY)
        self.vlc = FakeVlc()
        self.vlc.playlist = playlist((2, video.as_uri()))
        self.clock = Clock()
        self.spoken = Collected()
        self.errors: list[ErrorEvent] = []

        def create(settings: SourceSettings, app: RunningApp) -> VlcSource:
            return VlcSource(settings.name, settings.poll_interval, SettingsFile(vlcrc), self.connect, self.clock)

        vlc = replace(source_plugins()["vlc"], create=create)
        app = RunningApp(PROFILE, ProcessInfo(pid=1, name="vlc.exe"))
        routes = build_routes(
            app=app,
            sources={"vlc": vlc},
            stages=stage_plugins(),
            on_error=self.errors.append,
            languages=lambda: ENGLISH,
        )
        sinks = {Output.SPEECH: [self.spoken], Output.TEXT: []}
        self.runner = Runner(
            routes=routes, sinks=sinks, on_error=self.errors.append, clock=self.clock, languages=lambda: ENGLISH
        )

    def connect(self, port: int, password: bytes) -> VlcClient:
        return VlcClient(port, password, self.vlc)

    def play(self, moments: tuple[float, ...]) -> None:
        """VLC at each moment of the video in turn, read once at each."""
        for seconds in moments:
            self.clock.now += 1.0
            self.vlc.status |= {"time": int(seconds), "position": seconds / LENGTH, "length": LENGTH}
            self.runner.poll(self.clock.now)


def test_every_subtitle_file_has_a_case_and_its_expected_lines() -> None:
    files = {path.name for path in MEDIA.iterdir() if path.suffix not in {".json", ".md"} and path != VIDEO}
    cases = media_cases()
    assert {case["subtitles"] for case in cases} == files
    assert {case["subtitles"] for case in cases if case["read"]} == set(SPOKEN)


@pytest.mark.parametrize("case", [case for case in media_cases() if case["read"]], ids=lambda case: case["name"])
def test_a_readable_file_is_spoken_line_by_line(case: dict[str, Any], tmp_path: Path) -> None:
    playback = Playback(case, tmp_path)

    playback.play(MOMENTS)

    assert playback.spoken.lines == SPOKEN[case["subtitles"]]
    assert playback.errors == []


@pytest.mark.parametrize("case", [case for case in media_cases() if not case["read"]], ids=lambda case: case["name"])
def test_a_file_in_another_format_is_not_read_and_the_status_tab_says_so(case: dict[str, Any], tmp_path: Path) -> None:
    playback = Playback(case, tmp_path)

    playback.play(MOMENTS)

    message = f"{case['placed_as']} is in a format that cannot be read: convert it to test-video.srt."
    assert playback.spoken.lines == []
    assert playback.errors == [ErrorEvent("source.error", "subtitles", message)]
    status = CoreStatus(app=PROFILE.app.title, paused=False, profile=PROFILE.id, source_error=message)
    assert hint(status) == message
