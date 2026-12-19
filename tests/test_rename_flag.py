# -*- coding: utf-8 -*-
# Issue #196: -rename and -norename override RENAME_FILES for one run
import sys
from types import SimpleNamespace

import pytest

from ittup.common.command import CommandLine
from ittup.core import config_settings
from ittup.core.media_manager import VideoManager as video_manager
from ittup.core.media_manager.VideoManager import VideoManager


def parse(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["ittup", *args])
    return CommandLine().args


@pytest.mark.parametrize("args, expected", [
    ((), None),
    (("-rename",), True),
    (("--rename",), True),
    (("-norename",), False),
    (("--norename",), False),
])
def test_rename_flags(monkeypatch, args, expected):
    assert parse(monkeypatch, "-u", "/tmp/movie.mkv", *args).rename is expected


def test_rename_and_norename_together_are_refused(monkeypatch, capsys):
    with pytest.raises(SystemExit):
        parse(monkeypatch, "-u", "/tmp/movie.mkv", "-rename", "-norename")
    assert "not allowed with argument" in capsys.readouterr().err


@pytest.mark.parametrize("command", [("-f", "/tmp/folder"), ("-scan", "/tmp/folder"), ("-watcher",)])
def test_the_flag_works_with_every_upload_command(monkeypatch, command):
    assert parse(monkeypatch, *command, "-rename").rename is True
    assert parse(monkeypatch, *command, "-norename").rename is False


def manager(**cli) -> VideoManager:
    return VideoManager(contents=[], cli=SimpleNamespace(**cli))


@pytest.mark.parametrize("flag, config, expected", [
    # No flag: RENAME_FILES decides, as before
    (None, False, False),
    (None, True, True),
    # -rename
    (True, False, True),
    (True, True, True),
    # -norename
    (False, True, False),
    (False, False, False),
])
def test_the_flag_overrides_rename_files(monkeypatch, flag, config, expected):
    monkeypatch.setattr(config_settings.user_preferences, "RENAME_FILES", config)
    assert manager(rename=flag).rename_on() is expected


def test_a_cli_without_the_flag_uses_rename_files(monkeypatch):
    # The Namespace of the watcher, the reseed.. or of the tests may not have the attribute
    monkeypatch.setattr(config_settings.user_preferences, "RENAME_FILES", True)
    assert manager().rename_on() is True


@pytest.fixture
def frames(monkeypatch):
    """
    VideoFrame and the executor without ffmpeg: returns the files whose screenshots were started
    """
    started = []
    monkeypatch.setattr(config_settings.user_preferences, "CACHE_SCR", False)
    monkeypatch.setattr(video_manager, "VideoFrame", lambda file_name, num_screenshots: SimpleNamespace(
        create=lambda: started.append(file_name)))
    monkeypatch.setattr(video_manager.Video, "screenshots_number", staticmethod(lambda: 4))
    return started


@pytest.mark.parametrize("flag, config", [(True, False), (None, True)])
def test_with_the_rename_on_the_screenshots_wait_for_the_new_name(monkeypatch, frames, flag, config):
    monkeypatch.setattr(config_settings.user_preferences, "RENAME_FILES", config)
    bot = manager(rename=flag)
    bot.screenshots_executor = SimpleNamespace(submit=lambda create: create())
    assert bot.extract_screenshots(SimpleNamespace(file_name="/tmp/movie.mkv")) is None
    assert frames == []


def test_with_norename_the_screenshots_start_at_once(monkeypatch, frames):
    monkeypatch.setattr(config_settings.user_preferences, "RENAME_FILES", True)
    bot = manager(rename=False)
    bot.screenshots_executor = SimpleNamespace(submit=lambda create: create())
    bot.extract_screenshots(SimpleNamespace(file_name="/tmp/movie.mkv"))
    assert frames == ["/tmp/movie.mkv"]
