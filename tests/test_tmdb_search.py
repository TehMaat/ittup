# -*- coding: utf-8 -*-
from types import SimpleNamespace

import pytest

from ittup.common.external_services.theMovieDB.core.api import DbOnline


@pytest.mark.parametrize("query, name, queries", [
    ("Days of Summer", "(500) Days of Summer (2009) 1080p BluRay x264.mkv", ["Days of Summer", "500 Days of Summer"]),
    ("Lo Chiamavano Jeeg Robot", "Lo Chiamavano Jeeg Robot (They Call Me Jeeg) (2015) 1080p.mkv",
     ["Lo Chiamavano Jeeg Robot", "Lo Chiamavano Jeeg Robot They Call Me Jeeg", "They Call Me Jeeg"]),
    ("The Matrix", "The.Matrix.1999.1080p.BluRay.x264.mkv", ["The Matrix"]),
    ("Mare Fuori", "Mare Fuori S04E01 1080p.mkv", ["Mare Fuori"]),
    ("SWAT", "S.W.A.T.2017.S01.1080p", ["SWAT", "S.W.A.T"]),
    # A fraction written with a dash or a dot
    ("Ranma", "Ranma.1-2.2024.S03E09.Ryoga.Come.Home.1080p.NF.WEB-DL.ENG.ITA.JAP.H264-TBK.mkv",
     ["Ranma", "Ranma 1-2", "Ranma 1/2"]),
    ("Ranma", "Ranma.1.2.S01E01.1080p.mkv", ["Ranma", "Ranma 1.2", "Ranma 1/2"]),
    # Not a fraction
    ("Movie", "Movie.2.0.2019.1080p.mkv", ["Movie", "Movie 2.0"]),
])
def test_title_queries(query, name, queries):
    assert DbOnline.title_queries(query, name) == queries


class Result(SimpleNamespace):
    def get_date(self):
        return self.date


def year_matches(category: str, file_year: int, tmdb_date: str, relaxed: bool) -> bool:
    media = SimpleNamespace(guess_filename=SimpleNamespace(guessit_year=file_year))
    db = SimpleNamespace(media=media, category=category, relaxed_year=relaxed)
    return DbOnline.year_matches(db, Result(date=tmdb_date))


def test_exact_year_first():
    assert year_matches("movie", 2023, "2023-12-20", relaxed=False)
    assert not year_matches("movie", 2024, "2023-12-20", relaxed=False)


def test_year_tolerance():
    # Movie released at the end of the year, in Italy the next one
    assert year_matches("movie", 2024, "2023-12-20", relaxed=True)
    assert not year_matches("movie", 2026, "2023-12-20", relaxed=True)
    # The year of a later season
    assert year_matches("tv", 2024, "2020-09-23", relaxed=True)
    assert not year_matches("tv", 2005, "2020-09-23", relaxed=True)


class Movie(SimpleNamespace):
    def get_date(self):
        return self.date

    def get_title(self):
        return self.title

    def get_original(self):
        return self.title


def db_online(query: str, name: str, year: int | None, tmdb: dict) -> DbOnline:
    db = DbOnline.__new__(DbOnline)
    db.media = SimpleNamespace(title=name, guess_filename=SimpleNamespace(guessit_year=year))
    db.query, db.category, db.no_title, db.relaxed_year = query, "movie", None, False
    db._search = lambda q, category: tmdb.get(q, [])
    db.alternative = lambda media_id, category: []
    db.translations = lambda media_id, category: []
    return db


def test_search_with_the_title_in_parentheses(monkeypatch):
    summer = Movie(id=19913, title="(500) Days of Summer", date="2009-07-17")
    db = db_online("Days of Summer", "(500) Days of Summer (2009) 1080p.mkv", 2009, {"500 Days of Summer": [summer]})
    result, _ = db.search_queries()
    assert result is summer
    assert db.query == "500 Days of Summer"


def test_search_with_a_year_tolerance():
    movie = Movie(id=1, title="Povere creature!", date="2023-12-08")
    other = Movie(id=2, title="Povere creature!", date="1990-01-01")
    db = db_online("Povere creature!", "Povere creature! 2024 1080p.mkv", 2024, {"Povere creature!": [other, movie]})
    result, _ = db.search_queries()
    assert result is movie
    assert db.relaxed_year is False


def test_search_not_found_keeps_the_first_query():
    db = db_online("Nothing", "Nothing (Niente) 2020.mkv", 2020, {})
    assert db.search_queries() == (None, [])
    assert db.query == "Nothing"


@pytest.mark.parametrize("query, title, similar", [
    ("Ranma 1/2", "Ranma1/2", True),
    ("Area 51", "Area51", True),
    ("Ranma", "Ranma1/2", False),
    ("Ranma", None, False),
])
def test_similar(query, title, similar):
    assert DbOnline.similar(query, title) is similar


class Show(Movie):
    def get_original(self):
        return self.original


def test_the_year_in_a_date_finds_the_new_show():
    """ 'Ranma.1-2.2024': the 2024 show, not the 1989 one also called 'Ranma' """
    from ittup.common.title import Guessit
    name = "Ranma.1-2.2024.S03E09.Ryoga.Come.Home.1080p.NF.WEB-DL.ENG.ITA.JAP.H264-TBK.mkv"
    old = Show(id=1, title="Ranma ½", original="らんま½", date="1989-04-15")
    new = Show(id=2, title="Ranma1/2", original="らんま1/2", date="2024-10-05")
    db = DbOnline.__new__(DbOnline)
    db.media = SimpleNamespace(title=name, guess_filename=Guessit(name))
    db.query, db.category, db.no_title, db.relaxed_year = "Ranma", "tv", None, False
    db._search = lambda q, category: {"Ranma": [old, new], "Ranma 1/2": [old, new]}.get(q, [])
    db.alternative = lambda media_id, category: [SimpleNamespace(title="Ranma")] if media_id == 1 else []
    db.translations = lambda media_id, category: []
    result, _ = db.search_queries()
    assert result is new
    assert db.query == "Ranma 1/2"


def test_an_alternative_title_of_another_year_is_skipped():
    old = Show(id=1, title="Old", original="Old", date="1989-04-15")
    db = db_online("Ranma", "Ranma 2024 S01E01.mkv", 2024, {"Ranma": [old]})
    db.alternative = lambda media_id, category: [SimpleNamespace(title="Ranma")]
    assert db.is_like([old]) is False
    # Without a year the alternative title is enough
    db.media.guess_filename.guessit_year = None
    assert db.is_like([old]) is old


def test_a_show_with_a_date_as_title_is_found():
    """ Issue #207: '12.12.12' is the title of the 2026 show, not December 12th 2012 """
    from ittup.core.media import Media
    show = Show(id=254630, title="12 12 12", original="12 12 12", date="2026-11-13")
    db = DbOnline.__new__(DbOnline)
    db.media = Media("/media", "12.12.12.S01E08.The.Banks.Must.Pay.1080p.ATVP.WEB-DL.ENG.ITA.H265-TBK.mkv")
    db.query, db.category, db.no_title, db.relaxed_year = db.media.guess_title, "tv", None, False
    db._search = lambda q, category: {"12 12 12": [show]}.get(q, [])
    db.alternative = db.translations = lambda media_id, category: []
    result, _ = db.search_queries()
    assert result is show
    assert db.query == "12 12 12"
