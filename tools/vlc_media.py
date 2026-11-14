"""Makes the test video of the VLC profile, and lays out its cases for a check in a real VLC.

tests/media/vlc/ holds a short video and one subtitle file per format the VLC source knows, all
written for ReflektorTTS. cases.json there lists the cases: which subtitle file sits where, under
which name, next to the video, and whether its lines are read. The tests lay the cases out the same
way, against a fake VLC (tests/profiles/test_vlc_media_player_media.py).

Make the video again, with FFmpeg, from generated sources only (a test pattern with a frame
counter and a tone), from the repository root:
    python tools/vlc_media.py video [--ffmpeg PATH]
The same FFmpeg version makes the same bytes; docs/development.md names the version that made the
committed one. FFmpeg is needed only for this, never to run the tests.

Lay the cases out into a folder, one subfolder per case, to open each in VLC:
    python tools/vlc_media.py cases FOLDER
The folder must be empty or not exist yet; it is not part of the repository.
"""

import argparse
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

MEDIA = Path(__file__).resolve().parent.parent / "tests" / "media" / "vlc"
VIDEO = MEDIA / "test-video.mp4"
CASES = MEDIA / "cases.json"
SECONDS = 24
"""The video's length: every subtitle file's cues end before it."""
FFMPEG_ARGUMENTS = [
    # A test pattern with a frame counter, which needs no font, and a quiet tone.
    *("-f", "lavfi", "-i", f"testsrc2=size=320x180:rate=10:duration={SECONDS}"),
    *("-f", "lavfi", "-i", f"sine=frequency=440:sample_rate=22050:duration={SECONDS}"),
    *("-filter:a", "volume=0.2"),
    # Small and fixed: one encoding thread, so the frames come out the same on every machine, and
    # a key frame every second, so seeking in VLC is quick.
    *("-c:v", "libx264", "-preset", "slow", "-crf", "34", "-pix_fmt", "yuv420p", "-g", "10", "-threads", "1"),
    *("-c:a", "aac", "-b:a", "32k", "-ac", "1"),
    # No dates, encoder versions or other metadata that would change the bytes between runs.
    *("-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact"),
    *("-movflags", "+faststart"),
]


@dataclass(frozen=True)
class Case:
    """One way the subtitles sit next to the video, as in cases.json."""

    name: str
    """The case's folder."""
    subtitles: str
    """The subtitle file in tests/media/vlc/."""
    placed_as: str
    """Where it goes in the case's folder, relative to it, as VLC looks for it."""
    read: bool
    """Whether its lines are read; if not, the Status tab says its format cannot be read."""


def cases() -> list[Case]:
    return [Case(**case) for case in json.loads(CASES.read_text(encoding="utf-8"))]


def lay_out(case: Case, folder: Path) -> Path:
    """Copies the video and the case's subtitle file into folder as VLC finds them; returns the video."""
    folder.mkdir(parents=True, exist_ok=True)
    video = folder / VIDEO.name
    shutil.copyfile(VIDEO, video)
    subtitles = folder / case.placed_as
    subtitles.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(MEDIA / case.subtitles, subtitles)
    return video


def make_video(ffmpeg: str) -> None:
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", *FFMPEG_ARGUMENTS, str(VIDEO)], check=True)
    print(f"Wrote {VIDEO} ({VIDEO.stat().st_size} bytes)")


def lay_out_all(folder: Path) -> None:
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty: name a new or empty folder.")
    for case in cases():
        lay_out(case, folder / case.name)
        expected = "read aloud" if case.read else "not read: the Status tab says its format cannot be read"
        print(f"{case.name}: {case.placed_as}, {expected}")


def main() -> None:
    parser = argparse.ArgumentParser(description="The VLC profile's test video and cases.")
    commands = parser.add_subparsers(dest="command", required=True)
    video = commands.add_parser("video", help="make tests/media/vlc/test-video.mp4 again with FFmpeg")
    video.add_argument("--ffmpeg", default="ffmpeg", help="the FFmpeg program (default: ffmpeg on PATH)")
    layout = commands.add_parser("cases", help="lay out each case into a subfolder of FOLDER, to open in VLC")
    layout.add_argument("folder", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "video":
        make_video(arguments.ffmpeg)
    else:
        lay_out_all(arguments.folder)


if __name__ == "__main__":
    main()
