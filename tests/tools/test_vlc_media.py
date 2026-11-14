"""The VLC test media's cases laid out for a check in a real VLC: one folder per case, with the video
and its subtitle file where VLC looks for it, and never into a folder that holds anything else."""

from pathlib import Path

import pytest
from vlc_media import MEDIA, VIDEO, cases, lay_out_all


def test_every_case_gets_a_folder_with_the_video_and_its_subtitles(tmp_path: Path) -> None:
    folder = tmp_path / "cases"

    lay_out_all(folder)

    assert sorted(path.name for path in folder.iterdir()) == sorted(case.name for case in cases())
    for case in cases():
        assert (folder / case.name / VIDEO.name).read_bytes() == VIDEO.read_bytes()
        assert (folder / case.name / case.placed_as).read_bytes() == (MEDIA / case.subtitles).read_bytes()
    assert (folder / "srt-subs-folder" / "subs" / "test-video.srt").is_file()
    assert (folder / "srt-en-tag" / "test-video.en.srt").is_file()


def test_a_folder_that_holds_files_is_left_alone(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("mine", encoding="utf-8")

    with pytest.raises(SystemExit, match="is not empty"):
        lay_out_all(tmp_path)

    assert [path.name for path in tmp_path.iterdir()] == ["notes.txt"]
