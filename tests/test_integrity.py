# -*- coding: utf-8 -*-
import json

import pytest

from ittup.common.integrity import MediaIntegrity, UnsupportedFFprobe

DURATION = 1000.0
RPU_ERROR = "[hevc @ 0x55d0c0a1b2c0] RPU validation failed: 0 <= el_bit_depth_minus8 = 32 <= 8"
HEVC_ERROR = "[hevc @ 0x55d0c0a1b2c0] Invalid NAL unit size (1234 > 567)."
PGS_ERROR = "[pgssub @ 0x5556de621c40] Invalid palette id 0"


def packets_and_frames(*times: float) -> str:
    """ The csv of ffprobe: a packet and its frame at each time """
    return "".join(f"packet,{time},{time}\nframe,{time}\n" for time in times)


# #128: VC-1 in MKV, MPEG-4 with B-frames in AVI: after the seek the frames have no timestamp, the packets have the dts
NO_FRAME_TIMESTAMPS = """packet,N/A,99.916667
packet,99.958333,99.958333
packet,100.000000,100.000000
frame,N/A
packet,N/A,499.916667
packet,499.958333,499.958333
packet,500.000000,500.000000
frame,N/A
packet,N/A,899.916667
packet,899.958333,899.958333
packet,900.000000,900.000000
frame,N/A
"""


def fake_ffprobe(monkeypatch, frames_stderr: str = "", last_frame: float = 900.0, returncode: int = 0,
                 stdout: str | None = None):
    """
    ffprobe that reads the duration and decodes frames up to last_frame (or prints stdout); records the arguments
    of the frames call
    """
    calls = []

    def ffprobe(arguments):
        if "-read_intervals" in arguments:
            calls.append(arguments[arguments.index("-read_intervals") + 1])
            calls.append(arguments[arguments.index("-show_entries") + 1])
            output = packets_and_frames(100.0, 500.0, last_frame) if stdout is None else stdout
            return returncode, output, frames_stderr
        return 0, json.dumps({"format": {"duration": str(DURATION)}}), ""

    monkeypatch.setattr(MediaIntegrity, "ffprobe", staticmethod(ffprobe))
    monkeypatch.setattr(MediaIntegrity, "ffprobe_version", staticmethod(lambda: ("ffprobe version 8.1.3", (8, 1))))
    return calls


def test_default_range_samples_10_50_90(monkeypatch):
    calls = fake_ffprobe(monkeypatch)
    assert MediaIntegrity.check_file("video.mkv") == (None, None)
    assert calls == ["100.00%+#3,500.00%+#3,900.00%+#3", "packet=pts_time,dts_time:frame=best_effort_timestamp_time"]


def test_custom_range(monkeypatch):
    calls = fake_ffprobe(monkeypatch, last_frame=800.0)
    assert MediaIntegrity.check_file("video.mkv", start=20, end=80) == (None, None)
    assert calls[0] == "200.00%+#3,500.00%+#3,800.00%+#3"


def test_truncated_before_the_end_of_the_range(monkeypatch):
    fake_ffprobe(monkeypatch, last_frame=600.0)
    error, _ = MediaIntegrity.check_file("video.mkv")
    assert error.startswith("truncated")


def test_frames_without_timestamps_are_not_truncated(monkeypatch):
    # #128: the packets read at 90% say the end of the file is there
    fake_ffprobe(monkeypatch, stdout=NO_FRAME_TIMESTAMPS)
    assert MediaIntegrity.check_file("video.mkv") == (None, None)


def test_truncated_by_the_packets_timestamps(monkeypatch):
    fake_ffprobe(monkeypatch, stdout=NO_FRAME_TIMESTAMPS.replace("899.", "599.").replace("900.", "600."))
    assert MediaIntegrity.check_file("video.mkv") == ("truncated: no frames after 600s of 1000s", None)


def test_frames_without_any_timestamp_are_fine(monkeypatch):
    fake_ffprobe(monkeypatch, stdout="packet,N/A,N/A\nframe,N/A\n" * 3)
    assert MediaIntegrity.check_file("video.mkv") == (None, None)


def test_packets_without_frames(monkeypatch):
    fake_ffprobe(monkeypatch, stdout="packet,100.0,100.0\npacket,500.0,500.0\npacket,900.0,900.0\n")
    assert MediaIntegrity.check_file("video.mkv") == ("no video frame decoded", None)


def test_frame_times_skips_other_sections():
    stdout = "packet,1.0,0.958\nframe,N/A\nside_data,\nframe,2.5\n\n"
    assert MediaIntegrity.frame_times(stdout) == (2, [1.0, 0.958, 2.5])


def test_subtitle_decoder_errors_are_ignored(monkeypatch):
    # #192: a PGS display set without its palette, the video decodes fine
    fake_ffprobe(monkeypatch, frames_stderr=PGS_ERROR)
    assert MediaIntegrity.check_file("video.mkv") == (None, None)


@pytest.mark.parametrize("line", ["[dvdsub @ 0x55d0c0a1b2c0] Invalid palette", "[dvbsub @ 0x7f12ab] Invalid clut id"])
def test_other_subtitle_decoders_are_ignored(monkeypatch, line):
    fake_ffprobe(monkeypatch, frames_stderr=f"{PGS_ERROR}\n{line}")
    assert MediaIntegrity.check_file("video.mkv") == (None, None)


@pytest.mark.parametrize("error", [HEVC_ERROR, "[matroska,webm @ 0x55d0c0a1b2c0] File ended prematurely"])
def test_video_errors_fail_with_subtitle_errors(monkeypatch, error):
    fake_ffprobe(monkeypatch, frames_stderr=f"{PGS_ERROR}\n{error}")
    assert MediaIntegrity.check_file("video.mkv") == (error.split("] ")[1], None)


def test_subtitle_and_dolby_vision_errors_ignored(monkeypatch):
    fake_ffprobe(monkeypatch, frames_stderr=f"{PGS_ERROR}\n{RPU_ERROR}")
    assert MediaIntegrity.check_file("video.mkv", ignore_dolby_vision=True) == (
        None, "RPU validation failed: 0 <= el_bit_depth_minus8 = 32 <= 8")


@pytest.mark.parametrize("ignore", [False, True])
def test_other_errors_always_fail(monkeypatch, ignore):
    fake_ffprobe(monkeypatch, frames_stderr=f"{RPU_ERROR}\n{HEVC_ERROR}")
    error, ignored = MediaIntegrity.check_file("video.mkv", ignore_dolby_vision=ignore)
    assert error == (HEVC_ERROR.split("] ")[1] if ignore else RPU_ERROR.split("] ")[1])
    assert ignored is None


def test_dolby_vision_error_fails_by_default(monkeypatch):
    fake_ffprobe(monkeypatch, frames_stderr=RPU_ERROR)
    assert MediaIntegrity.check_file("video.mkv") == ("RPU validation failed: 0 <= el_bit_depth_minus8 = 32 <= 8",
                                                      None)


def test_dolby_vision_error_ignored(monkeypatch):
    fake_ffprobe(monkeypatch, frames_stderr=RPU_ERROR)
    assert MediaIntegrity.check_file("video.mkv", ignore_dolby_vision=True) == (
        None, "RPU validation failed: 0 <= el_bit_depth_minus8 = 32 <= 8")


def test_check_splits_errors_and_ignored(monkeypatch, tmp_path):
    fake_ffprobe(monkeypatch, frames_stderr=RPU_ERROR)
    video = tmp_path / "video.mkv"
    video.write_bytes(b"")
    errors, ignored = MediaIntegrity.check(str(video), ignore_dolby_vision=True)
    assert errors == {}
    assert list(ignored) == [str(video)]


def fake_ffprobe_version(monkeypatch, line: str):
    class Result:
        stdout = f"{line} Copyright (c) 2007-2026 the FFmpeg developers\nbuilt with gcc 15\n"

    monkeypatch.setattr("ittup.common.integrity.subprocess.run", lambda *args, **kwargs: Result())
    MediaIntegrity.ffprobe_version.cache_clear()


@pytest.mark.parametrize("line, version", [
    ("ffprobe version 4.4.2-0ubuntu0.22.04.1", (4, 4)),
    ("ffprobe version 5.1.9-0+deb12u1", (5, 1)),
    ("ffprobe version n6.1.1", (6, 1)),
    ("ffprobe version N-112345-g0123abcd", None),
])
def test_ffprobe_version(monkeypatch, line, version):
    fake_ffprobe_version(monkeypatch, line)
    assert MediaIntegrity.ffprobe_version() == (line, version)


def test_ffprobe_4_4_is_unsupported(monkeypatch, tmp_path):
    fake_ffprobe_version(monkeypatch, "ffprobe version 4.4.2-0ubuntu0.22.04.1")
    with pytest.raises(UnsupportedFFprobe, match="4.4.2"):
        MediaIntegrity.check(str(tmp_path / "video.mkv"))
