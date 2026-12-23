# -*- coding: utf-8 -*-
import sys
from types import SimpleNamespace

import pytest

from ittup.common.command import CommandLine


def parse(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["ittup", *args])
    return CommandLine().args


@pytest.mark.parametrize("flag, percent", [("-fl25", 25), ("-fl50", 50), ("-fl75", 75), ("-fl100", 100),
                                           ("--freeleech50", 50)])
def test_freeleech_flags(monkeypatch, flag, percent):
    args = parse(monkeypatch, "-u", "/tmp/movie.mkv", flag)
    assert args.freeleech == percent
    assert args.upload == "/tmp/movie.mkv"


def test_no_freeleech(monkeypatch):
    assert parse(monkeypatch, "-f", "/tmp/folder").freeleech is None


def test_only_one_freeleech(monkeypatch):
    with pytest.raises(SystemExit):
        parse(monkeypatch, "-u", "/tmp/movie.mkv", "-fl25", "-fl50")


def test_freeleech_is_sent_to_the_tracker():
    from ittup.core.upload import UploadBot
    assert UploadBot.freeleech(SimpleNamespace(cli=SimpleNamespace(freeleech=75))) == 75
    assert UploadBot.freeleech(SimpleNamespace(cli=SimpleNamespace(freeleech=None))) == 0


def test_internal_flag(monkeypatch):
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv", "-int", "-fl100").internal is True
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv").internal is False


class FakeTracker:
    def __init__(self, data: dict, attributes: dict):
        self.data = data
        self.attributes = attributes
        self.fetched = []

    def fetch_id(self, torrent_id: int):
        self.fetched.append(torrent_id)
        return SimpleNamespace(json=lambda: {"data": {"id": str(torrent_id), "attributes": self.attributes}})


def check_flags(data: dict, attributes: dict, url="https://itatorrents.xyz/torrent/download/1234.abcdef"):
    from ittup.core.upload import UploadBot
    tracker = FakeTracker(data=data, attributes=attributes)
    bot = SimpleNamespace(tracker=tracker, tracker_name="ITT")
    warnings = []
    from ittup.core import upload
    original = upload.custom_console.bot_warning_log
    upload.custom_console.bot_warning_log = warnings.append
    try:
        UploadBot.check_flags(bot, download_url=url)
    finally:
        upload.custom_console.bot_warning_log = original
    return tracker.fetched, warnings


def test_flags_applied_by_the_tracker():
    fetched, warnings = check_flags({"internal": 1, "free": 100}, {"internal": 1, "freeleech": "100%"})
    assert fetched == [1234]
    assert warnings == []


def test_flags_ignored_by_the_tracker_are_reported():
    _, warnings = check_flags({"internal": 1, "free": 100}, {"internal": 0, "freeleech": "0%"})
    assert len(warnings) == 2
    assert warnings[0].startswith("-int:")
    assert warnings[1].startswith("-fl100:")


def test_no_flags_no_request():
    fetched, warnings = check_flags({"internal": 0, "free": 0}, {})
    assert fetched == [] and warnings == []


def test_internal_is_sent_for_every_category():
    from ittup.core.upload import UploadBot
    assert UploadBot.internal(SimpleNamespace(cli=SimpleNamespace(internal=True))) == 1
    assert UploadBot.internal(SimpleNamespace(cli=SimpleNamespace(internal=False))) == 0


def test_moderation_flag_is_an_upload_option(monkeypatch):
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv", "-mod").moderation is True
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv", "--moderation").moderation is True
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv").moderation is False


def test_moderation_flag_help(monkeypatch, capsys):
    with pytest.raises(SystemExit):
        parse(monkeypatch, "--help")
    help_text = capsys.readouterr().out
    upload_options = help_text[help_text.index("Upload Commands:"):help_text.index("Search Commands:")]
    assert "Ask the tracker to moderate the upload" in upload_options
    assert "In moderation" not in help_text


@pytest.mark.parametrize("flag, value, name, expected", [
    ("-tmdb", "254630", "tmdb_id", "254630"),
    ("-imdb", "tt0133093", "imdb_id", "0133093"),
    ("-imdb", "0133093", "imdb_id", "0133093"),
    ("-tvdb", "450094", "tvdb_id", "450094"),
])
@pytest.mark.parametrize("upload", ["-u", "-f"])
def test_the_id_of_the_upload(monkeypatch, upload, flag, value, name, expected):
    assert getattr(parse(monkeypatch, upload, "/tmp/show", flag, value), name) == expected


@pytest.mark.parametrize("flag, value", [("-tmdb", "tv/254630"), ("-tmdb", "0"), ("-tmdb", "tt0133093"),
                                         ("-imdb", "nm0133093"), ("-tvdb", "-5")])
def test_an_invalid_id_stops_before_the_upload(monkeypatch, capsys, flag, value):
    with pytest.raises(SystemExit):
        parse(monkeypatch, "-u", "/tmp/movie.mkv", f"{flag}={value}")
    assert "invalid ID" in capsys.readouterr().err


@pytest.mark.parametrize("mode", [("-scan", "/tmp/shows"), ("-watcher",)])
@pytest.mark.parametrize("flag", ["-tmdb", "-imdb", "-tvdb"])
def test_scan_and_watcher_refuse_the_ids(monkeypatch, capsys, mode, flag):
    with pytest.raises(SystemExit):
        parse(monkeypatch, *mode, flag, "603")
    assert "not allowed with -scan and -watcher" in capsys.readouterr().err


def test_the_ids_of_a_search_are_unchanged(monkeypatch):
    args = parse(monkeypatch, "-tmdb", "603", "-res", "1080p")
    assert (args.tmdb_id, args.resolution) == ("603", "1080p")
    assert parse(monkeypatch, "-imdb", "tt0133093").imdb_id == "tt0133093"
    assert parse(monkeypatch, "-tvdb", "450094").tvdb_id == 450094
