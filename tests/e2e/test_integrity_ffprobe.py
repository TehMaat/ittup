# -*- coding: utf-8 -*-
"""
The corrupted file check with the real ffprobe, on small videos made with ffmpeg
"""
import shutil
import struct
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


def pgs_segment(seconds: float, kind: int, data: bytes) -> bytes:
    return b"PG" + struct.pack(">IIBH", int(seconds * 90000), 0, kind, len(data)) + data


def pgs_display_set(seconds: float, palette: bool) -> bytes:
    """
    A PGS display set showing a 4x2 object with the palette 0; without palette the PDS that defines it is missing
    """
    composition = struct.pack(">HHBHBBBB", 640, 360, 0x10, 0, 0x80, 0, 0, 1) + struct.pack(">HBBHH", 0, 0, 0, 10, 300)
    window = struct.pack(">BBHHHH", 1, 0, 10, 300, 4, 2)
    palette_definition = bytes([0, 0, 0, 16, 128, 128, 0, 1, 235, 128, 128, 255])
    rle = (bytes([1, 1, 1, 1]) + b"\x00\x00") * 2
    picture = struct.pack(">HBB", 0, 0, 0xC0) + (len(rle) + 4).to_bytes(3, "big") + struct.pack(">HH", 4, 2) + rle
    return (pgs_segment(seconds, 0x16, composition) + pgs_segment(seconds, 0x17, window)
            + (pgs_segment(seconds, 0x14, palette_definition) if palette else b"")
            + pgs_segment(seconds, 0x15, picture) + pgs_segment(seconds, 0x80, b""))


@pytest.fixture(scope="module")
def videos(tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("integrity")
    ffmpeg(*TESTSRC, "-c:v", "libx264", "-preset", "ultrafast", "-g", "24", "-pix_fmt", "yuv420p",
           str(folder / "h264.mkv"))
    # #192: the first PGS display set uses a palette that isn't defined yet
    (folder / "subtitles.sup").write_bytes(pgs_display_set(1, palette=False) + pgs_display_set(10, palette=True))
    ffmpeg("-i", str(folder / "h264.mkv"), "-i", str(folder / "subtitles.sup"), "-map", "0", "-map", "1",
           "-c", "copy", str(folder / "pgs.mkv"))
    # #128: after the seek the frames have no timestamp, like VC-1 in MKV
    ffmpeg(*TESTSRC, "-c:v", "mpeg4", "-bf", "2", "-g", "24", "-q:v", "5", str(folder / "bframes.avi"))
    data = (folder / "h264.mkv").read_bytes()
    (folder / "truncated.mkv").write_bytes(data[:len(data) * 6 // 10])
    return folder


def test_fine_video(videos):
    assert MediaIntegrity.check_file(str(videos / "h264.mkv")) == (None, None)


def test_subtitle_decoder_error_is_not_corruption(videos):
    assert MediaIntegrity.check_file(str(videos / "pgs.mkv")) == (None, None)


def test_frames_without_timestamps_are_not_truncated(videos):
    assert MediaIntegrity.check_file(str(videos / "bframes.avi")) == (None, None)


def test_truncated_video(videos):
    error, _ = MediaIntegrity.check_file(str(videos / "truncated.mkv"))
    assert error is not None
