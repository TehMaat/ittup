# -*- coding: utf-8 -*-
from types import SimpleNamespace

import pytest

from ittup.core.media_manager.ContentManager import ContentManager


def search_ids(file_name: str, display_name: str) -> SimpleNamespace:
    manager = SimpleNamespace(file_name=file_name, display_name=display_name)
    ContentManager.search_ids(manager)
    return manager


@pytest.mark.parametrize("name, field, value", [
    ("The Matrix (1999) {tmdb-603}.mkv", "tmdb_id", "603"),
    ("The Matrix (1999) {imdb-tt0133093}.mkv", "imdb_id", "0133093"),
    ("The Matrix (1999) [tmdbid-603].mkv", "tmdb_id", "603"),
    ("The Matrix (1999) [tmdbid=603].mkv", "tmdb_id", "603"),
    ("The Matrix (1999) (tmdb-603).mkv", "tmdb_id", "603"),
    ("The.Matrix.1999.tmdb-603.1080p.mkv", "tmdb_id", "603"),
    ("The Matrix (1999) [imdbid-tt0133093].mkv", "imdb_id", "0133093"),
    ("The.Matrix.1999.tt0133093.1080p.mkv", "imdb_id", "0133093"),
    ("Show (2020) {tvdb-12345} S01.mkv", "tvdb_id", "12345"),
])
def test_ids_in_the_name(name, field, value):
    assert getattr(search_ids(name, name), field) == value


def test_no_id_in_the_name():
    manager = search_ids("/upload/The Matrix (1999) 1080p.mkv", "The Matrix 1999 1080p")
    assert (manager.tmdb_id, manager.imdb_id, manager.tvdb_id) == (0, 0, 0)
    assert manager.display_name == "The Matrix 1999 1080p"


def test_the_id_is_removed_from_the_display_name():
    assert search_ids("The Matrix (1999) [tmdbid-603].mkv", "The Matrix 1999 tmdbid 603 1080p").display_name == \
        "The Matrix 1999 1080p"
    assert search_ids("The Matrix (1999) {tmdb-603}.mkv", "The Matrix 1999 {tmdb 603} 1080p").display_name == \
        "The Matrix 1999 1080p"
    assert search_ids("The.Matrix.1999.tt0133093.mkv", "The Matrix 1999 tt0133093 1080p").display_name == \
        "The Matrix 1999 1080p"


def upload_ids(tmp_path, names: list[str], force=None, **ids) -> list[tuple]:
    """ The TMDB, IMDB and TVDB IDs of the files uploaded with -u and the IDs of the command """
    for name in names:
        (tmp_path / name).write_bytes(b"x")
    path = tmp_path / names[0] if len(names) == 1 else tmp_path
    manager = ContentManager(path=str(path), mode="man", cli=SimpleNamespace(force=force, **ids))
    return [tuple(int(value or 0) for value in (media.tmdb_id, media.imdb_id, media.tvdb_id))
            for media in manager.process()]


@pytest.fixture
def warnings(monkeypatch) -> list[str]:
    from ittup.core.media_manager import ContentManager as module
    messages = []
    monkeypatch.setattr(module.custom_console, "bot_warning_log", messages.append)
    return messages


def test_the_id_of_the_command_is_the_id_of_the_upload(tmp_path, warnings):
    assert upload_ids(tmp_path, ["Show.S01E08.1080p.mkv"], tmdb_id="254630") == [(254630, 0, 0)]
    assert warnings == []


def test_the_id_of_the_command_replaces_the_ones_in_the_name(tmp_path):
    # The IMDB ID of the name may be of another title: it is not mixed with the TMDB ID of the command
    name = "The Matrix (1999) {imdb-tt0133093} {tmdb-603}.mkv"
    assert upload_ids(tmp_path, [name]) == [(603, 133093, 0)]
    assert upload_ids(tmp_path, [name], tmdb_id="604") == [(604, 0, 0)]


def test_the_id_of_the_command_is_used_for_every_episode(tmp_path, warnings):
    names = ["Show.S01E01.1080p.mkv", "Show.S01E02.1080p.mkv"]
    assert upload_ids(tmp_path, names, tvdb_id="450094") == [(0, 0, 450094)] * 2
    assert len(warnings) == 1 and "every file" in warnings[0]


def test_a_game_ignores_the_id_of_the_command(tmp_path, warnings):
    assert upload_ids(tmp_path, ["Some.Game.mkv"], force="game", tmdb_id="603") == [(0, 0, 0)]
    assert len(warnings) == 1 and "ignored" in warnings[0]


@pytest.mark.parametrize("ids, url, source", [
    ({"imdb_id": 133093, "tvdb_id": 0}, "/find/tt0133093", "imdb_id"),
    ({"imdb_id": 0, "tvdb_id": 450094}, "/find/450094", "tvdb_id"),
])
def test_the_tmdb_id_of_an_imdb_or_tvdb_id(monkeypatch, ids, url, source):
    from ittup.common.external_services.theMovieDB.core.api import DbOnline
    db = DbOnline.__new__(DbOnline)
    db.category = "tv"
    requests = []

    def request(endpoint):
        requests.append(endpoint)
        return [{"movie_results": [{"id": 1}], "tv_results": [{"id": 254630}]}]

    monkeypatch.setattr(db, "request", request)
    monkeypatch.setattr(db, "original_language", lambda video_id, category: "en")
    monkeypatch.setattr(db, "add_external_ids", lambda video_id: None)
    monkeypatch.setattr(db, "trailer", lambda video_id: "")
    monkeypatch.setattr(db, "print_results", lambda results: None)
    assert db.results_in_string(tmdb_id=0, **ids).video_id == 254630
    assert requests[0]["url"].endswith(url)
    assert requests[0]["params"] == {"external_source": source}
