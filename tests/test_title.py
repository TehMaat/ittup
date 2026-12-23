# -*- coding: utf-8 -*-
import pytest

from ittup.common.utility import ManageTitles


@pytest.mark.parametrize("title, name, spelling", [
    ("Spider Man No Way Home", "Spider-Man.No.Way.Home.2021.1080p.WEB-DL.mkv", "Spider-Man No Way Home"),
    ("Mission Impossible Dead Reckoning", "Mission: Impossible - Dead Reckoning (2023) 1080p.mkv",
     "Mission: Impossible - Dead Reckoning"),
    ("Fast & Furious", "Fast & Furious 2009 1080p BluRay.mkv", "Fast & Furious"),
    ("Ciao! Come Stai", "Ciao! Come Stai 2020 1080p.mkv", "Ciao! Come Stai"),
    ("Il Ragazzo e l Airone", "Il.Ragazzo.e.l'Airone.2023.1080p.mkv", "Il Ragazzo e l'Airone"),
    ("Ocean s Eleven", "Ocean's_Eleven_2001_1080p.mkv", "Ocean's Eleven"),
    ("S W A T", "S.W.A.T.2017.S01.1080p", "S.W.A.T"),
    ("Mr Robot", "Mr. Robot S01 1080p", "Mr. Robot"),
    # Not in the name: the guessit title
    ("Some Title", "Other.Name.2020.mkv", "Some Title"),
    (None, "Other.Name.2020.mkv", None),
])
def test_original_spelling(title, name, spelling):
    assert ManageTitles.original_spelling(title, name) == spelling


def test_italian_title_from_tmdb():
    from ittup.core.media_manager.VideoManager import VideoManager
    assert VideoManager.italian_title({"title": "Spider-Man: No Way Home"}) == "Spider-Man: No Way Home"
    assert VideoManager.italian_title({"name": "La casa di carta"}) == "La casa di carta"
    assert VideoManager.italian_title({"title": "Città di Dio"}) == "Città di Dio"
    # No Italian translation: the original title in another script
    assert VideoManager.italian_title({"title": "千と千尋の神隠し"}) is None
    assert VideoManager.italian_title({"title": ""}) is None
    assert VideoManager.italian_title(None) is None


def test_the_tmdb_title_replaces_the_file_name_title():
    from types import SimpleNamespace
    from ittup.common.tags import SearchTags
    mediafile = SimpleNamespace(video_track=[], audio_track=[], subtitle_track=[])
    media = SimpleNamespace(mediafile=mediafile, torrent_pack=False, resolution="1080p", pack=None)
    search = SearchTags(filename="Wicked.Part.2.2025.1080p.WEB-DL.mkv", title="Wicked", year=2025, season=None,
                        episode=None, media=media, tags_position=["title", "year", "part", "source"],
                        releaser_sign="")
    assert search.process()[0] == "Wicked 2025 Part 2 WEB-DL"
    assert search.set_title("Wicked - Parte 2")[0] == "Wicked - Parte 2 2025 WEB-DL"


def test_a_word_with_part_inside_keeps_the_part_tag():
    from types import SimpleNamespace
    from ittup.common.tags import SearchTags
    media = SimpleNamespace(mediafile=SimpleNamespace(video_track=[], audio_track=[], subtitle_track=[]),
                            torrent_pack=False, resolution="1080p", pack=None)
    search = SearchTags(filename="Movie.Part.2.2020.mkv", title="Movie", year=2020, season=None, episode=None,
                        media=media, tags_position=["title", "year", "part"], releaser_sign="")
    search.process()
    assert search.set_title("The Departed")[0] == "The Departed 2020 Part 2"


@pytest.mark.parametrize("filename, expected", [
    ("Titolo_1990_BDRip_1080p.mkv", "Titolo 1990 BDRip"),
    ("Titolo_1990_WEB-DL_1080p.mkv", "Titolo 1990 WEB-DL"),
    ("Titolo_1990_WebDL_1080p.mkv", "Titolo 1990 WEB-DL"),
    ("Titolo.1990.(WEB-DL).1080p.mkv", "Titolo 1990 WEB-DL"),
    ("Titolo 1990 [BluRay] 1080p.mkv", "Titolo 1990 BluRay"),
    ("Titolo_1990_Part_2_1080p.mkv", "Titolo 1990 Part 2"),
])
def test_the_source_between_special_characters(filename, expected):
    from types import SimpleNamespace
    from ittup.common.tags import SearchTags
    media = SimpleNamespace(mediafile=SimpleNamespace(video_track=[], audio_track=[], subtitle_track=[]),
                            torrent_pack=False, resolution="1080p", pack=None)
    search = SearchTags(filename=filename, title="Titolo", year=1990, season=None, episode=None, media=media,
                        tags_position=["title", "year", "part", "source"], releaser_sign="")
    assert search.process()[0] == expected


@pytest.mark.parametrize("filename, expected", [
    ("Titolo 1990 1080p VU REMUX DTS-HD MA 5.1.mkv", "Titolo 1990 VU REMUX"),
    ("Titolo.1990.1080p.REMUX.VU.mkv", "Titolo 1990 VU REMUX"),
    ("Titolo 1990 1080p Remux vu.mkv", "Titolo 1990 VU REMUX"),
    ("Titolo 1990 1080p BluRay REMUX.mkv", "Titolo 1990 BluRay REMUX"),
    ("Titolo 1990 1080p UNTOUCHED.mkv", "Titolo 1990 UNTOUCHED REMUX"),
    # A *Mux tag gets no REMUX after it: 'BDMux', not 'BDMUX REMUX'
    ("Titolo.1990.1080p.BDMux.ITA.ENG.DD5.1.x264-BlackBit.mkv", "Titolo 1990 BDMux-BlackBit"),
    ("Titolo.1990.1080p.DLMux.ITA.ENG.H264.mkv", "Titolo 1990 DLMux"),
    ("Titolo.1990.DVDMux.ITA.XviD.avi", "Titolo 1990 DVDMux"),
    ("Titolo.1990.1080p.BDREMUX.mkv", "Titolo 1990 BDREMUX"),
])
def test_the_remux_tags_are_vu_remux(filename, expected):
    from types import SimpleNamespace
    from ittup.common.tags import SearchTags
    media = SimpleNamespace(mediafile=SimpleNamespace(video_track=[], audio_track=[], subtitle_track=[]),
                            torrent_pack=False, resolution="1080p", pack=None)
    search = SearchTags(filename=filename, title="Titolo", year=1990, season=None, episode=None, media=media,
                        tags_position=["title", "year", "source", "remux"], releaser_sign="")
    assert search.process()[0] == expected


RANMA = "Ranma.1-2.2024.S03E09.Ryoga.Come.Home.1080p.NF.WEB-DL.ENG.ITA.JAP.H264-TBK.mkv"


@pytest.mark.parametrize("filename, year", [
    # guessit reads '1-2.2024' as February 1st 2024: the year is the year of the date
    (RANMA, 2024),
    ("Show.2024.02.01.1080p.WEB-DL.mkv", 2024),
    ("Ranma.2024.S03E09.1080p.mkv", 2024),
    ("The.Matrix.1999.1080p.BluRay.x264.mkv", 1999),
    ("Mare.Fuori.S04E01.1080p.mkv", None),
])
def test_guessit_year(filename, year):
    from ittup.common.title import Guessit
    assert Guessit(filename).guessit_year == year


# Issue #207: a TV show whose title is a date or a number
@pytest.mark.parametrize("name, title, year, season, episode", [
    ("12.12.12.S01E08.The.Banks.Must.Pay.1080p.ATVP.WEB-DL.ENG.ITA.Atmos.DDP5.1.H265-TBK.mkv", "12 12 12", None, 1, 8),
    ("12 12 12 S01E08 Le banche devono pagare 2160p DVHDR10.mkv", "12 12 12", None, 1, 8),
    # No episode title: the name written by RENAME_FILES
    ("12.12.12.S01E08.2160p.UHD.WEB-DL.DD+.5.1.Atmos.ITA.ENG.SUBS.DV.HDR10+.H.265.mkv", "12 12 12", None, 1, 8),
    # A season pack
    ("12.12.12.S01.1080p.WEB-DL.H264-TBK", "12 12 12", None, 1, None),
    ("1923.S01E01.Titolo.Episodio.1080p.WEB-DL.H264-TBK.mkv", "1923", None, 1, 1),
    ("1992.S01E01.1080p.WEB-DL.H264-TBK.mkv", "1992", None, 1, 1),
    # The year after the title
    ("12.12.12.2026.S01E08.1080p.WEB-DL.H264-TBK.mkv", "12 12 12", 2026, 1, 8),
    ("12.12.12.(2026).S01E08.1080p.WEB-DL.H264-TBK.mkv", "12 12 12", 2026, 1, 8),
    ("1923.2022.S01E01.1080p.WEB-DL.H264-TBK.mkv", "1923", 2022, 1, 1),
    # Read well by guessit alone
    ("11.22.63.S01E01.The.Rabbit.Hole.1080p.WEB-DL.H264-TBK.mkv", "11 22 63", None, 1, 1),
    ("11.22.63.2016.S01E01.1080p.WEB-DL.H264-TBK.mkv", "11 22 63", 2016, 1, 1),
    ("22.11.63.S01E01.La.Tana.Del.Coniglio.1080p.WEB-DL.H264-TBK.mkv", "22 11 63", None, 1, 1),
    ("9-1-1.S07E01.Abandon.Ships.1080p.WEB-DL.H264-TBK.mkv", "9 1 1", None, 7, 1),
    ("24.S01E01.Midnight.1080p.WEB-DL.H264-TBK.mkv", "24", None, 1, 1),
    # A title with words: the date and the year are not the title
    ("Ranma.1-2.2024.S01E01.1080p.WEB-DL.H264-TBK.mkv", "Ranma", 2024, 1, 1),
    ("The.Daily.Show.2024.03.12.1080p.WEB-DL.H264-TBK.mkv", "The Daily Show", 2024, None, None),
    ("Doctor.Who.2005.S01E01.1080p.WEB-DL.H264-TBK.mkv", "Doctor Who", 2005, 1, 1),
    # Movies
    ("1917.2019.1080p.WEB-DL.H264-TBK.mkv", "1917", 2019, None, None),
    ("2012.2009.1080p.WEB-DL.H264-TBK.mkv", "2012", 2009, None, None),
])
def test_a_show_with_a_number_as_title(name, title, year, season, episode):
    from ittup.core.media import Media
    media = Media("/media", name)
    guess = media.guess_filename
    assert (media.guess_title, guess.guessit_year, guess.guessit_season, guess.guessit_episode) \
        == (title, year, season, episode)
