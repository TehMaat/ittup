# -*- coding: utf-8 -*-
"""
The corrupted file check with the real ffprobe, on small videos made with ffmpeg
"""
import shutil
import subprocess
from pathlib import Path

import pytest

from ittup.common.integrity import MediaIntegrity

pytestmark = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")),
                                reason="the corrupted file check needs ffmpeg and ffprobe")

SECONDS = 20
TESTSRC = ["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24", "-t", str(SECONDS)]


def ffmpeg(*arguments: str) -> None:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *arguments], check=True)


@pytest.fixture(scope="module")
def videos(tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("integrity")
    ffmpeg(*TESTSRC, "-c:v", "libx264", "-preset", "ultrafast", "-g", "24", "-pix_fmt", "yuv420p",
           str(folder / "h264.mkv"))
    # #128: after the seek the frames have no timestamp, like VC-1 in MKV
    ffmpeg(*TESTSRC, "-c:v", "mpeg4", "-bf", "2", "-g", "24", "-q:v", "5", str(folder / "bframes.avi"))
    data = (folder / "h264.mkv").read_bytes()
    (folder / "truncated.mkv").write_bytes(data[:len(data) * 6 // 10])
    return folder


def test_fine_video(videos):
    assert MediaIntegrity.check_file(str(videos / "h264.mkv")) == (None, None)


def test_frames_without_timestamps_are_not_truncated(videos):
    assert MediaIntegrity.check_file(str(videos / "bframes.avi")) == (None, None)


def test_truncated_video(videos):
    error, _ = MediaIntegrity.check_file(str(videos / "truncated.mkv"))
    assert error is not None
