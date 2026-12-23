# -*- coding: utf-8 -*-
import re
from datetime import date
from typing import Any

import guessit
from ittup.common.utility import ManageTitles

# Only numbers before the season of a TV show, with the year after them if there is one:
# '12.12.12.S01E08', '1923.S01', '9-1-1.S07E01', '12.12.12.2026.S01E08'
NUMERIC_TITLE = re.compile(r"^[\s._-]*(\d{1,4}(?:[\s._-]+\d{1,4}){0,3}?)[\s._-]+"
                           r"(?:[\[(]?((?:19|20)\d{2})[\])]?[\s._-]+)?"
                           r"(?=S\d{1,3}(?:[\s._-]*E\d+)*(?![a-z0-9]))", re.IGNORECASE)


def guess_name(name: str, options: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    What guessit reads in a release name. The numbers before the season of a TV show are its title: guessit reads
    '12.12.12.S01E08' as December 12th 2012 and '1923.S01E01' as the year, and takes the episode title as the title
    """
    match = NUMERIC_TITLE.match(name)
    if not match:
        return guessit.guessit(name, options)
    title, year = match.groups()
    # guessit reads the rest of the name after a title with no numbers
    guess = guessit.guessit(f"Title {f'{year} ' if year else ''}{name[match.end():]}", options)
    guess["title"] = re.sub(r"[\s._-]+", " ", title)
    return guess


class Guessit:

    def __init__(self, filename: str):
        temp_name = ManageTitles.replace(filename)
        self.guessit = guess_name(temp_name)
        self.filename = filename

    @property
    def guessit_title(self) -> str:
        """
        Estrae la stringa con il titolo dal nome del file film_title o title(serie ?)
        :return:
        """
        #
        # Se fallisce guessit ad esempio in questo caso :
        # titolo : 1923 ( nessun altra informazione nel titolo)
        # MatchesDict([('year', 1923), ('type', 'movie')])
        # dove non trova ne title e film_title e erroneamente lo credo un movie..
        # bypass guessit e ritorna filename alla ricerca di tmdb
        return self.guessit.get("film_title", self.guessit.get("title", self.filename))

    @property
    def guessit_alternative(self) -> str:
        """
        Estrae la stringa con il titolo dal nome del file film_title o title(serie ?)
        :return:
        """
        return self.guessit.get(
            "alternative_title", self.guessit.get("title", self.filename)
        )

    @property
    def guessit_year(self) -> int | None:
        """
        The year in the file name
        guessit may read the year as part of a date: 'Ranma.1-2.2024' is February 1st 2024. Its year is kept,
        otherwise the TMDB search can't tell the 2024 show from the 1989 one
        """
        if "year" in self.guessit:
            return self.guessit["year"]
        day = self.guessit.get("date")
        return day.year if isinstance(day, date) else None

    @property
    def guessit_episode(self) -> str | None:
        """
        Estrae il numero di episodio dal titolo
        :return:
        """
        return self.guessit["episode"] if "episode" in self.guessit else None

    @property
    def guessit_season(self) -> str | None:
        """
        Estrae il numero di stagione dal titolo
        :return:
        """
        # return int(self.guessit['season']) if 'season' in self.guessit else None
        return self.guessit["season"] if "season" in self.guessit else None

    @property
    def guessit_episode_title(self) -> str:
        """
        Get the episode title
        :return:
        """
        return guess_name(self.filename, {"excludes": "part"}).get("episode_title", "")


    @property
    def type(self) -> str | None:
        """
        Determina se è una serie verificando la presenza di un numero di stagione
        :return:
        """
        return self.guessit["type"] if "type" in self.guessit else None

    @property
    def source(self) -> str | None:
        """
        Grab the source
        :return:
        """
        return self.guessit["source"] if "source" in self.guessit else None

    @property
    def other(self) -> str | None:
        """
        Grab the 'other' info
        :return:
        """
        return self.guessit["other"] if "other" in self.guessit else None

    @property
    def audio_codec(self) -> str | None:
        """
        Grab the 'other' info
        :return:
        """
        return self.guessit["audio_codec"] if "audio_codec" in self.guessit else None

    @property
    def subtitle(self) -> str | None:
        """
        Grab the 'other' subtitle
        :return:
        """
        return self.guessit["subtitle"] if "subtitle" in self.guessit else None

    @property
    def release_group(self) -> str | None:
        """
        Grab the 'release_group'
        :return:
        """
        return (
            self.guessit["release_group"] if "release_group" in self.guessit else None
        )

    @property
    def screen_size(self) -> str | None:
        """
        Grab the 'screen_size'
        :return:
        """
        return self.guessit["screen_size"] if "screen_size" in self.guessit else None
