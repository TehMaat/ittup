# -*- coding: utf-8 -*-
import math
import re

import babelfish
import guessit

from ittup.common.trackers.signs_list import SIGNS_LIST
from ittup.common.trackers.tags_list import TAGS_LIST
from ittup.common.utility import ManageTitles, System
from ittup.common.mediainfo import MediaFile
from ittup.common.rename import TitleInfo
from ittup.core.media import Media
from ittup.view import custom_console

# HDR tags from the parts of the MediaInfo HDR format, split on " / " (e.g. "Dolby Vision / SMPTE ST 2094 App 4",
# "HDR10 / HDR10+", "Blu-ray / HDR10"): each part is read on its own, so every combination gets a tag
HDR10PLUS_FORMATS = ("SMPTE ST 2094", "SMPTE ST 2094 APP 4")
HDR10_FORMATS = ("SMPTE ST 2086",)
# Parts with no HDR tag of their own: the Blu-ray compatibility of Dolby Vision profile 7
NEUTRAL_HDR_FORMATS = ("", "BLU-RAY")
# MediaInfo names of the HLG transfer (ARIB STD-B67)
HLG_TRANSFERS = ("HLG", "ARIB STD-B67")
# ABR/2-pass with a VBV limit above this many times the average bitrate: the limit is the maximum of the level
# (e.g. 50000 for 4.1 Main), not the cap of a streaming service, which stays close to the average (1-3 times)
VBV_RATIO_MAX = 4


def hdr_part(part: str) -> str | None:
    """HDR tag of one part of the MediaInfo HDR format: '' when it adds nothing, None when it is unknown"""
    part = part.strip().upper()
    if part.startswith(("DOLBY VISION", "DOVI")):
        return "DV"
    if part.startswith(("HDR10+", "HDR10PLUS", "HDRPLUS")) or part in HDR10PLUS_FORMATS:
        return "HDR10+"
    if part.startswith("HDR10") or part in HDR10_FORMATS:
        return "HDR10"
    if part == "HDR":
        return "HDR"
    if part in NEUTRAL_HDR_FORMATS:
        return ""
    return None


def hdr_tag(*formats: str) -> tuple[str, list[str]]:
    """
    HDR tag from the MediaInfo HDR formats (commercial name and format): 'DV' plus the best of HDR10+/HDR10.
    Returns the tag and the unknown parts. An unknown format never leaves the tag empty: 'DV' or at least 'HDR'
    """
    tags = set()
    unknown = []
    for hdr_format in formats:
        for part in hdr_format.split(" / "):
            tag = hdr_part(part)
            if tag is None:
                if part.strip() not in unknown:
                    unknown.append(part.strip())
            elif tag:
                tags.add(tag)
    base = next((tag for tag in ("HDR10+", "HDR10", "HDR") if tag in tags), "")
    tag = " ".join(t for t in ("DV" if "DV" in tags else "", base) if t)
    return tag or "HDR", unknown


def is_hlg(*transfers: str) -> bool:
    """
    True when one of the MediaInfo transfer characteristics is HLG. Each field can hold more values split on
    " / " (e.g. 'HLG / BT.2020 (10-bit)': the stream signals BT.2020 in the VUI and HLG in the alternative
    transfer characteristics SEI), and the HLG of the stream can be only in 'transfer_characteristics_original'
    """
    return any(part.strip().upper() in HLG_TRANSFERS
               for transfer in transfers for part in str(transfer or "").split(" / "))


audio_translate = {
    "AC3": "DD",
    "AAC LC": "AAC",
    "AAC LC SBR": "HE-AAC",
    "AC-3": "DD",
    "EAC3": "DD+",
    "E-AC3": "DD+",
    "E-AC-3": "DD+",
    "E-AC-3 JOC": "DD+",
    "DTS": "DTS",
    "DTS ES": "DTS-ES",
    "DTS ES XLL": "DTS-HD MA",
    "DTS XLL": "DTS-HD MA",
    "MLP FBA 16-ch": "TrueHD",
    "MPEG Audio": "MPEG",
}

# Channels written in the title from the number of channels of the track
audio_channels = {1: "1.0", 2: "2.0", 6: "5.1", 8: "7.1"}

# Audio codecs from the best to the worst: only the best ones go in the title
audio_rank = ["TrueHD", "DTS-HD MA", "FLAC", "PCM", "DTS-ES", "DTS", "DD+", "DD", "AAC", "HE-AAC", "Opus", "MPEG"]
# The title keeps the best codec of each written language, then fills up to MAX_AUDIO_CODECS with the
# tracks with no language
MAX_AUDIO_CODECS = 2
# Up to MAX_AUDIO_LANGUAGES all the audio languages are written; with more only ITA and ENG and MULTI
MAX_AUDIO_LANGUAGES = 2
# Original language (TMDB ISO 639-1) when it is not known yet
DEFAULT_ORIGINAL_LANGUAGE = "en"

# Codec family from the MediaInfo 'format' of the video track
video_family = {
    "AVC": "264",
    "HEVC": "265",
}

# Release type from the source/remux tags of the file name. Each tag is mapped on its own:
# DLMUX is in the "remux" category but it is a WEB-DL
UNTOUCHED_TAGS = {"REMUX", "BDREMUX", "VU", "UNTOUCHED", "FULL DISC"}
# A BDMux/DVDMux is a type of its own: the audio of the disc muxed with a video that is often an encode, sometimes
# the video of the disc. The video track tells which
MUX_TAGS = {"BDMUX", "DVDMUX"}
WEB_TAGS = {"WEB-DL", "WEB", "WEBDL", "WEB-DLMUX", "WEBDLMUX", "WEB-MUX", "WEBMUX", "DLMUX", "HDTV"}
# The WEB tags whose video is the stream of the service: HDTV is a capture, often encoded
WEB_DL_TAGS = WEB_TAGS - {"HDTV"}
ENCODE_TAGS = {"ENCODE", "WEBRIP", "BDRIP", "BRRIP", "DVDRIP", "UHDRIP", "FHDRIP", "WEB-DLRIP", "WEBDLRIP"}

# Video formats of the encodes made at home: a file without source in these codecs is an encode
ENCODE_FORMATS = {"AV1", "VP9"}
# Encoders other than x264/x265 in 'Writing application' (General) or 'Writing library' (video): the video was
# encoded again (HandBrake always encodes the video, it can't copy it)
HOME_ENCODER = re.compile(r"handbrake|svt[-_ ]?av1|libaom|aomenc|rav1e|libvpx", re.IGNORECASE)

# How each release type writes the 264/265 codec
video_codec_labels = {
    "untouched": {"264": "AVC", "265": "HEVC"},
    "web": {"264": "H.264", "265": "H.265"},
    "encode": {"264": "x264", "265": "x265"},
}

# x264, x.264, H264, H.265, AVC, HEVC... in the file name
NAME_CODEC_PATTERN = re.compile(r'(?<![a-z0-9])(?:([xh])[._ -]?26([45])|(avc)|(hevc))(?![a-z0-9])', re.IGNORECASE)

# The tags of a release name start at the year, the season or the resolution after the title
RELEASE_TAGS_START = re.compile(r"(?<![^\W_])(?:(?:19|20)\d{2}|S\d{1,2}(?:E\d+)?|\d{3,4}[pi])(?![^\W_])",
                                re.IGNORECASE)

TAG_NORMALIZE = {
    "BLURAY": "BluRay",
    "BLU-RAY": "BluRay",
    "WEB": "WEB-DL",
    "WEBDL": "WEB-DL",
    "WEBMUX": "WEBMux",
    "WEB-MUX": "WEB-Mux",
    "WEB-DLMUX": "WEB-DLMux",
    "WEBDLMUX": "WEBDLMux",
    "DLMUX": "DLMux",
    "BDMUX": "BDMux",
    "DVDMUX": "DVDMux",
    "BDRIP": "BDRip",
    "WEBRIP": "WEBRip",
    "UHDRIP": "UHDRip",
}


# The end of a file name: the release group is right before it
VIDEO_EXTENSION = re.compile(r"\.(?:mp4|mkv|avi|mov|wmv|flv|webm|mpeg|mpg|m4v|m2ts|ts|3gp)$", re.IGNORECASE)
# Words guessit reads as a release group at the end of a name that are not one ('Film.H264-MULTI'), and the
# tags of the title ('Film.1990.REMUX.VU')
# The video codecs written in a name: never a release group, also when SIGNS_LIST has them ('XVID')
VIDEO_CODECS = {"XVID", "DIVX", "H264", "H265", "HEVC", "AVC", "AV1"}
NOT_A_GROUP = ({"MULTI", "DUAL", "SUB", "SUBS", "SUBITA", "ITALIAN", "ENGLISH"} | VIDEO_CODECS
               | {tag.upper() for tag in TAGS_LIST})
# HDR tags at the end of a name, also glued together: 'DVHDR10', 'DoVi.HDR10+', 'HDR10Plus' are not a release group
HDR_TAG = r"(?:DV|DOVI|DOLBY[-_. ]?VISION|HDR10(?:\+|PLUS|P)?|HDR|HLG|SDR)"
HDR_TAGS_ONLY = re.compile(rf"{HDR_TAG}(?:[-_. ]*{HDR_TAG})*", re.IGNORECASE)


class SearchTags(object):
    def __init__(self, filename, title: str, year: str, season: int, episode: int,
                 media: Media, tags_position: list, releaser_sign: str, default_source: str | None = None):

        self.mediafile: MediaFile = media.mediafile
        self.tags_position = tags_position
        self.releaser_sign = releaser_sign
        # DEFAULT_SOURCE: the source of the files whose name and MediaInfo don't tell it (es. 'WEB-DL')
        self.default_source = default_source
        self.media: Media = media
        self.filename = filename
        self.episode = episode
        self.season = season
        self.title = title
        self.year = year
        self.tags_dict = {}
        self.release_type: str | None = None
        self.name_family: str | None = None
        # The source and remux tags read from MediaInfo when the file name has no source
        self.mediainfo_tags: dict[str, list[str]] = {}
        # No source in the name nor in MediaInfo: the H.264/H.265 video is taken as an encode of a Blu-ray
        self.assumed_encode = False
        # No source in the name nor in MediaInfo, no encoder signature and H264/H.265 in the name: a WEB-DL
        self.assumed_web_dl = False
        # No source in the name nor in MediaInfo: an encode with the E-AC-3 audio of a streaming service
        self.assumed_webrip = False
        # Why a file with no source is taken as an encode (es. 'AV1', 'HandBrake')
        self.encode_hint = "x264/x265 signature or codec in the name"
        # No source in the name nor in MediaInfo: the source is DEFAULT_SOURCE
        self.used_default_source = False
        self.original_language: str = DEFAULT_ORIGINAL_LANGUAGE
        # Why the file may not be what its name says (es. a fake REMUX): the upload asks for moderation
        self.review_reasons: list[str] = []

        self.TAG_TYPES: dict = TAGS_LIST

    @staticmethod
    def normalize_version_tag(tag: str) -> str:
        tag_esc = re.escape(tag)
        return tag_esc

    @staticmethod
    def normalize_part_tag(title: str) -> str | None:
        """
        Extract substring PartX
        Try to remove noisy chars and return a normalized tag
        Part1, Part 1, Part.1, [Part 1], Parte1, Pt1, Prt 2,
        """
        pattern = r'[\[\(]?(?<![^\W_])(?:Part|Parte|Pt|Prt)[\s\._-]*?(\d+)(?![^\W_])[\]\)]?'
        match = re.search(pattern, title, re.IGNORECASE)
        if match:
            part_number = match.group(1)
            return f"Part {part_number}"
        return None

    @staticmethod
    def normalize_platform_tag(tag: str) -> str:
        tag_esc = re.escape(tag)
        return tag_esc

    @staticmethod
    def normalize_sources(tag: str) -> str:
        tag_esc = re.escape(tag)
        return tag_esc

    @staticmethod
    def normalize_remux(tag: str) -> str:
        tag_esc = re.escape(tag)
        return tag_esc

    @staticmethod
    def normalize_video_encoder(tag: str) -> str:
        tag_esc = re.escape(tag)
        tag_esc = re.sub(r'([A-Z])(\d+)', r'\1[._-]?\2', tag_esc)
        return tag_esc

    def expand_platform_rip(self, filename: str) -> str:
        """
        Split a platform rip into the platform and the WEBRip source (es. 'NFRip' -> 'NF WEBRip')
        """
        platforms = [tag for tag, category in self.TAG_TYPES.items() if category == "platform"]
        if not platforms:
            return filename
        pattern = r'(?<![a-z0-9])(' + "|".join(re.escape(tag) for tag in platforms) + r')rip(?![a-z0-9])'
        return re.sub(pattern, r'\1 WEBRip', filename, flags=re.IGNORECASE)

    def build_title(self, dictionary: dict) -> str:
        # /// Build the title
        build = []
        for k, v in dictionary.items():
            if isinstance(v, list):
                for item in v:
                    build.append(str(item))
            else:
                build.append(str(v))

        refactored = ' '.join(build) + self.releaser_sign
        return refactored

    def find_tags(self, text: str) -> dict[str, list[str]]:
        """
        Tags of the tags list written in a release name, by category: {'source': ['WEB-DL'], ...}
        """
        patterns = []
        # loop sorted TAG_TYPES dictionary
        for tag, category in sorted(self.TAG_TYPES.items(), key=lambda x: len(x[0]), reverse=True):
            if category == "version":
                norm = self.normalize_version_tag(tag)
            elif category == "platform":
                norm = self.normalize_platform_tag(tag)
            elif category == "remux":
                norm = self.normalize_remux(tag)
            elif category == "source":
                norm = self.normalize_sources(tag)
            elif category == "video_encoder":
                norm = self.normalize_video_encoder(tag)
            else:
                norm = re.escape(tag)
            # Save a regex pattern for each category, with the tag as the tags list writes it
            patterns.append([norm, category, tag])

        # NFRip -> NF WEBRip: the streaming platform and the source
        text = self.expand_platform_rip(text)

        # Run regex: a tag is delimited by anything but a letter or a digit ('Titolo_1990_BDRip_1080p')
        tags = {}
        positions = {}
        for p, category, tag in patterns:
            regex = re.compile(r'(?<![^\W_])' + p + r'(?![^\W_])', re.IGNORECASE)
            match = regex.search(text)
            if match:
                # The title writes the tag as the tags list does, not as the file name ('Repack' -> 'REPACK')
                tags.setdefault(category, []).append(TAG_NORMALIZE.get(tag.upper(), tag))
                positions.setdefault(category, []).append(match.start())
                # Hide the tag from the shorter ones, keeping the positions: 'WEB-DLMux' is not also 'WEB' and
                # 'DLMux', 'WEB-MUX' not also 'MUX'
                text = text[:match.start()] + " " * len(match.group(0)) + text[match.end():]
        # Remux tags in the order of the name, but always 'VU REMUX' (the ItaTorrents type), never 'REMUX VU'
        if len(tags.get('remux', [])) > 1:
            remux = [tag for _, tag in sorted(zip(positions['remux'], tags['remux']))]
            upper = [tag.upper() for tag in remux]
            if 'VU' in upper and 'REMUX' in upper:
                vu = remux.pop(upper.index('VU'))
                remux.insert([tag.upper() for tag in remux].index('REMUX'), vu)
            tags['remux'] = remux
        return tags

    def process(self) -> tuple[str, dict]:
        self.tags_position = [x.lower() for x in self.tags_position]
        self.tags_dict.update(self.find_tags(self.filename))

        # /// Tags with no categories
        # Identify PartX
        norm = self.normalize_part_tag(self.filename)

        # Remove duplicate regex (findall)
        # es WEB-DL
        if self.tags_dict.get("source", None):
            self.tags_dict["source"] = list(dict.fromkeys(self.tags_dict["source"]))

        # x264/x265 from the file name only tell the codec family: the codec is written by vcodec
        name_encoders = self.tags_dict.pop('video_encoder', [])
        self.name_family = self.codec_family_from_name(self.filename, name_encoders)

        # No source in the file name: read it from MediaInfo when it tells it
        if not self.tags_dict.get('source') and not self.tags_dict.get('remux'):
            found = self.mediainfo_source()
            if found:
                self.mediainfo_tags = found
                self.tags_dict.update({category: list(tags) for category, tags in found.items()})
                source = ' '.join(sum(found.values(), []))
                if self.used_default_source:
                    custom_console.bot_log(f"Source not in the file name nor in MediaInfo: '{source}' from"
                                           f" DEFAULT_SOURCE")
                elif self.assumed_webrip:
                    custom_console.bot_log(f"Source not in the file name nor in MediaInfo: '{source}' for an encode"
                                           f" ({self.encode_hint}) with E-AC-3 audio")
                elif self.assumed_encode:
                    custom_console.bot_log(f"Source not in the file name nor in MediaInfo: '{source}' for an encode"
                                           f" ({self.encode_hint})")
                elif self.assumed_web_dl:
                    custom_console.bot_log(f"Source not in the file name nor in MediaInfo: '{source}' from the"
                                           f" H.264/H.265 codec in the name (no x264/x265 signature)")
                else:
                    custom_console.bot_log(f"Source not in the file name: '{source}' from MediaInfo")

        # Read the release type before 'remux' gets the REMUX tag appended below
        self.release_type = self.detect_release_type(
            self.tags_dict.get('source', []) + self.tags_dict.get('remux', [])
        )
        if self.assumed_encode:
            # The title writes x264/x265 as the tracker type Encode, even when the encoder signature was removed
            self.release_type = "encode"

        if norm:
            # Skip if it is part of title es: "Wicked.Parte.2.2025.iTA" Title = Wicked Parte 2
            if not any(t in self.title.lower() for t in ['part', 'parte']):
                self.tags_dict.update({'part': norm})

        # /// Read from mediainfo
        updated_category = {}
        for category in self.tags_position:
            if category == "remux":
                remux_tags = self.tags_dict.get('remux', None)
                if remux_tags:
                    # 'VU' and 'UNTOUCHED' are written 'VU REMUX': a *Mux tag (REMUX, BDMux, DLMux, DVDMux) is
                    # already the type of the release and gets no REMUX after it
                    if not any(str(tag).upper().endswith('MUX') for tag in remux_tags):
                        remux_tags.append('REMUX')
                        self.tags_dict.update({'remux': remux_tags})

            elif category == "acodec":
                updated_category = self.mediainfo_audio(category=category)

            elif category == "vcodec":
                updated_category = self.mediainfo_video(category=category)

            elif category == "hdr":
                updated_category = self.mediainfo_hdr(category=category)
                if not updated_category:
                    updated_category = {category: 'SDR'}

            elif category == "uhd":
                updated_category = self.mediainfo_uhd(category=category)


            elif category == "subtitle":
                if self.mediafile.subtitle_track:
                    updated_category = {'subtitle': "SUBS" if len(self.mediafile.subtitle_track) > 1 else "SUB"}

            if updated_category:
                self.tags_dict.update(updated_category)

        # /// Add S#E#, title, Year
        if not self.media.torrent_pack:
            se_str = ''
            if self.season is not None and self.episode is not None:
                se_str = f"S{self.season:02d}E{self.episode:02d}"
            elif self.season is not None:
                se_str = f"S{self.season:02d}"
            elif self.episode is not None:
                se_str = f"E{self.episode:02d}"
        else:
            se_str = self.media.pack

        self.tags_dict.update({'title': self.title})
        if self.year:
            self.tags_dict.update({'year': self.year})
        if se_str:
            self.tags_dict.update({'season': se_str})

        if not self.releaser_sign:
            # No -tag nor RELEASER_SIGN: the release group of the file name
            self.releaser_sign = self.detect_releaser(self.filename)

        return self.ordered_title()

    def set_original_language(self, original_language: str | None) -> tuple[str, dict]:
        """
        Rebuild the audio tags of the title processed before with the original language from TMDB (es. 'ja')
        """
        self.original_language = (original_language or DEFAULT_ORIGINAL_LANGUAGE).lower()
        if "acodec" in self.tags_position:
            self.tags_dict.update(self.mediainfo_audio(category="acodec"))
        return self.ordered_title()

    def set_title(self, title: str) -> tuple[str, dict]:
        """
        Rebuild the title with a new media title (es. the Italian title from TMDB)
        """
        self.title = title
        self.tags_dict.update({'title': title})
        # The part is already in the new title (es. 'Wicked - Parte 2')
        if re.search(r'(?<![a-z])part[ei]?(?![a-z])', title, re.IGNORECASE):
            self.tags_dict.pop('part', None)
        return self.ordered_title()

    def set_season(self, se_str: str) -> tuple[str, dict]:
        """
        Rebuild the title with a new season tag (es. 'S04' for a pack with every episode of the season)
        """
        self.tags_dict.update({'season': se_str})
        return self.ordered_title()

    def title_info(self) -> TitleInfo:
        """
        What the file names should say according to the title and MediaInfo (RENAME_FILES)
        """
        _, tags_dict = self.ordered_title()
        video = self.mediafile.video_track[0] if self.mediafile.video_track else {}
        source = [str(tag) for tag in tags_dict.get('source', []) + tags_dict.get('remux', [])]
        return TitleInfo(resolution=self.media.resolution, family=video_family.get(str(video.get('format') or '')),
                         source=" ".join(source) or None, year=tags_dict.get('year') or None)

    def ordered_title(self) -> tuple[str, dict]:
        # /// Order according to tag position
        tags_dict = {
            k: self.tags_dict[k]
            for k in self.tags_position
            if k in self.tags_dict
        }
        new_title = self.build_title(tags_dict)
        return new_title, tags_dict

    @staticmethod
    def audio_language(audio: dict) -> str | None:
        """
        ISO alpha-3 language of an audio track, None when it is not tagged
        """
        for l in audio.get('other_language', []):
            c = ManageTitles.convert_iso(l)
            if c:
                return c[0] if isinstance(c, list) else c
        return None

    @staticmethod
    def channel_count(audio: dict) -> int:
        """
        Number of channels of an audio track, 0 when MediaInfo doesn't tell it (es. '2 / 1' -> 2)
        """
        match = re.match(r'\s*(\d+)', str(audio.get('channel_s') or ''))
        return int(match.group(1)) if match else 0

    @staticmethod
    def audio_score(codec: str, atmos: bool, channel_s: int) -> tuple:
        """
        Sort key of an audio track: codec, then Atmos, then channels
        """
        rank = len(audio_rank) - audio_rank.index(codec) if codec in audio_rank else 0
        return rank, atmos, channel_s

    def mediainfo_audio(self, category: str) -> dict:
        languages = []
        # [(score, label, language)]
        tracks = []
        if self.mediafile.audio_track:
            for audio in self.mediafile.audio_track:
                language = self.audio_language(audio)
                other_format = audio.get('other_format', [])
                if other_format:
                    codec_translated = audio_translate.get(other_format[0], '')
                    if not codec_translated:
                        codec_translated = other_format[0]
                    # Check Atmos
                    dolby = audio.get('commercial_name', "").lower()
                    atmos = 'Atmos' if 'atmos' in dolby else ''
                    # Add audio codec
                    channel_s = self.channel_count(audio)
                    # Add channels
                    ch = audio_channels.get(channel_s, "")
                    tracks.append((self.audio_score(codec_translated, bool(atmos), channel_s),
                                   f"{codec_translated} {ch} {atmos}".strip(), language))

                # Add flags
                if language:
                    languages.append(language)
                languages = list(dict.fromkeys(languages))

        # Flags: up to MAX_AUDIO_LANGUAGES all the languages, ITA and ENG first. With more only ITA and ENG
        # (the first language of the file without them) and MULTI stands for the other languages
        if len(languages) <= MAX_AUDIO_LANGUAGES:
            flags = list(dict.fromkeys(language for language in ["ITA", "ENG"] + languages if language in languages))
        else:
            flags = [language for language in ["ITA", "ENG"] if language in languages] or languages[:1]
        if len(languages) > len(flags):
            self.tags_dict.update({'multi': 'MULTI'})
        else:
            self.tags_dict.pop('multi', None)

        # Best codec of each flag, then the tracks with no language up to MAX_AUDIO_CODECS
        best_first = sorted(tracks, key=lambda track: track[0], reverse=True)
        picked = [track for flag in flags for track in [track for track in best_first if track[2] == flag][:1]]
        picked += [track for track in best_first if track[2] is None]
        audio_codecs = []
        for _, label, _ in picked:
            if label not in audio_codecs and len(audio_codecs) < MAX_AUDIO_CODECS:
                audio_codecs.append(label)
        audio_codecs.extend(flags)
        return {category: audio_codecs}

    def mediainfo_source(self) -> dict[str, list[str]]:
        """
        Source of a file with no source in its name, from MediaInfo:
        - the release name some files keep in their metadata title (es. 'Movie.2020.1080p.WEB-DL.H.264-GRP')
        - the disc of the remuxes made with MakeMKV and other rippers ('Original source medium: Blu-ray')
        Then DEFAULT_SOURCE, and last the guess from the codec in the name (H264: WEB-DL, x264: BluRay encode)
        Returns the 'source' and 'remux' tags, empty when MediaInfo doesn't tell the source
        """
        general = getattr(self.mediafile, 'general_track', None) or {}
        video = self.mediafile.video_track[0] if self.mediafile.video_track else {}

        for text in (general.get('title'), general.get('movie_name'), video.get('title')):
            text = str(text or '')
            # Only a release name: a plain title ('Charlotte's Web') has no year, season or resolution after it
            start = RELEASE_TAGS_START.search(text)
            if not start or start.start() == 0:
                continue
            tags = self.find_tags(text[start.start():])
            found = {category: list(dict.fromkeys(tags[category])) for category in ('source', 'remux')
                     if tags.get(category)}
            if found:
                return found

        medium = f"{general.get('original_source_medium') or ''} {video.get('original_source_medium') or ''}"
        medium = medium.lower()
        encoded = self.encoder_signature(video) is not None
        if 'blu-ray' in medium or 'bluray' in medium:
            # The video track copied from the disc is a remux, re-encoded it is an encode of the Blu-ray
            return {'source': ['BluRay']} if encoded else {'source': ['BluRay'], 'remux': ['REMUX']}
        if 'dvd' in medium:
            return {'source': ['DVDRip']} if encoded else {}
        if self.default_source:
            # The user knows where the files come from (es. a seedbox of WEB-DL): it wins over the guesses from the
            # codec, the encoder and the audio
            self.used_default_source = True
            tag = self.default_source.strip().upper()
            return {'source': [TAG_NORMALIZE.get(tag, tag)]}
        home_encoder = self.home_encoder(general, video)
        if not home_encoder and self.no_source_web_dl(video):
            # The releaser writes H.264/H.265 for the stream of the service and x264/x265 for their own encode
            self.assumed_web_dl = True
            return {'source': ['WEB-DL']}
        if home_encoder or self.no_source_encode(video):
            if home_encoder:
                self.encode_hint = home_encoder
            if self.web_audio():
                # E-AC-3 is the audio of the streaming services, not of the Blu-ray: the encode of a WEB-DL
                self.assumed_webrip = True
                return {'source': ['WEBRip']}
            # The tracker type Encode is the encode of a Blu-ray (WEBRip, BDRip and DVDRip have their own type)
            self.assumed_encode = True
            return {'source': ['BluRay']}
        return {}

    @staticmethod
    def home_encoder(general: dict, video: dict) -> str | None:
        """
        Why a video with no source is an encode made at home, beyond the x264/x265 signature: an AV1/VP9 video
        ('AV1') or the name of an encoder in 'Writing application' (General) or 'Writing library' (video)
        ('HandBrake'). None when neither tells it
        """
        for text in (general.get('writing_application'), video.get('writing_library')):
            match = HOME_ENCODER.search(str(text or ''))
            if match:
                return match.group(0)
        video_format = str(video.get('format') or '')
        return video_format if video_format in ENCODE_FORMATS else None

    def web_audio(self) -> bool:
        """
        An E-AC-3 audio track (also E-AC-3 JOC, Atmos): the audio of the streaming services, almost never the main
        audio of a Blu-ray (AC-3, DTS, TrueHD, PCM)
        """
        audio_tracks = getattr(self.mediafile, 'audio_track', None) or []
        return any(str(audio.get('format') or '').upper().startswith('E-AC-3') for audio in audio_tracks)

    def no_source_encode(self, video: dict) -> bool:
        """
        Neither the name nor MediaInfo tell the source: an H.264/H.265 video is an encode when the video track has
        the x264/x265 signature or the name writes the codec (the codec in the name makes the tracker type Encode).
        Without both the video stays as it is (es. 'H.264')
        """
        video_format = str(video.get('format') or '')
        family = video_family.get(video_format) if video_format else self.name_family
        return bool(family) and (self.encoder_signature(video) is not None or self.name_family is not None)

    def no_source_web_dl(self, video: dict) -> bool:
        """
        Neither the name nor MediaInfo tell the source: an H.264/H.265 video is a WEB-DL when the video track has no
        x264/x265 signature and the name writes the codec as H264, H.264, H265 or H.265 (the releaser's spelling of
        the stream of a service). x264/x265, AVC/HEVC or a signature keep it an encode (no_source_encode)
        """
        video_format = str(video.get('format') or '')
        family = video_family.get(video_format) if video_format else self.name_family
        return (bool(family) and self.encoder_signature(video) is None
                and self.name_web_codec(self.filename) and self.name_family is not None)

    @staticmethod
    def detect_release_type(tags: list) -> str | None:
        """
        Release type from the source/remux tags: 'encode', 'untouched', 'mux' (BDMux, DVDMux), 'web' or None when
        uncertain
        (es. BLURAY alone or no tags)
        """
        names = {str(tag).upper() for tag in tags}
        if names & ENCODE_TAGS:
            return "encode"
        if names & UNTOUCHED_TAGS:
            return "untouched"
        if names & MUX_TAGS:
            return "mux"
        if names & WEB_TAGS:
            return "web"
        return None

    @staticmethod
    def codec_family_from_name(filename: str, name_encoders: list) -> str | None:
        """
        Codec family ('264' or '265') written in the file name, None if missing or ambiguous
        """
        families = {str(tag)[-3:] for tag in name_encoders}
        for match in NAME_CODEC_PATTERN.finditer(filename):
            if match.group(2):
                families.add(f"26{match.group(2)}")
            elif match.group(3):
                families.add("264")
            else:
                families.add("265")
        families &= {"264", "265"}
        return families.pop() if len(families) == 1 else None

    @staticmethod
    def name_codec_spellings(filename: str) -> set[str]:
        """
        How the file name writes the codec: 'x' (x264/x265), 'h' (H264/H.265), 'avc', 'hevc'
        """
        return {(match.group(1) or match.group(3) or match.group(4)).lower()
                for match in NAME_CODEC_PATTERN.finditer(filename)}

    @staticmethod
    def name_web_codec(filename: str) -> bool:
        """
        The file name writes the codec only as H264, H.264, H265 or H.265: not x264/x265, AVC or HEVC
        """
        return SearchTags.name_codec_spellings(filename) == {"h"}

    @staticmethod
    def name_encode_codec(filename: str) -> bool:
        """
        The file name writes the codec only as x264 or x265: the releaser's own encode
        """
        return SearchTags.name_codec_spellings(filename) == {"x"}

    def web_dl_source(self) -> bool:
        """
        The name says WEB-DL, DLMux, WEBMux...: the video should be the stream of the service
        """
        tags = self.tags_dict.get('source', []) + self.tags_dict.get('remux', [])
        return bool({str(tag).upper() for tag in tags} & WEB_DL_TAGS)

    def add_review_reason(self, reason: str) -> None:
        """
        A reason to ask the tracker to moderate the upload: the file may not be what its name says
        """
        if reason not in self.review_reasons:
            self.review_reasons.append(reason)

    @staticmethod
    def encoder_signature(video: dict) -> str | None:
        """
        x264/x265 signature left by the encoder in the video track ('264', '265' or None)
        """
        library = str(video.get('writing_library') or '').lower()
        for family in ("264", "265"):
            if f"x{family}" in library:
                return family
        settings = str(video.get('encoding_settings') or '').lower()
        if "cabac=" in settings:
            return "264"
        if "cpuid=" in settings or "ctu=" in settings:
            return "265"
        return None

    @staticmethod
    def home_encode_settings(video: dict) -> str | None:
        """
        x264/x265 settings of an encode made at home, None otherwise:
        - CRF with no VBV limit (es. 'x264 crf=21.0, no VBV')
        - ABR or 2-pass with no VBV limit (es. 'x264 2pass bitrate=3270, no VBV'), or with a limit more than
          VBV_RATIO_MAX times the average bitrate (es. 'x264 abr bitrate=4400, vbv_maxrate=50000')
        A streaming service always caps the bitrate close to the average (VBV): a WEB-DL with these settings
        was encoded again. Missing or unreadable values give None: better a missed warning than a false one
        """
        family = SearchTags.encoder_signature(video)
        if not family:
            return None
        settings = {}
        for item in str(video.get('encoding_settings') or '').split('/'):
            key, separator, value = item.strip().partition('=')
            if separator:
                settings[key.strip().lower()] = value.strip()
        # x264 writes vbv_maxrate only with a limit, x265 always writes vbv-maxrate (0 = no limit)
        maxrate_key = 'vbv_maxrate' if 'vbv_maxrate' in settings else 'vbv-maxrate'
        maxrate = SearchTags.setting_number(settings.get(maxrate_key, '0'))
        if maxrate is None:
            return None
        rc = settings.get('rc', '').lower()
        if rc == 'crf':
            if not settings.get('crf') or maxrate > 0:
                return None
            return f"x{family} crf={settings['crf']}, no VBV"
        if rc not in ('abr', '2pass'):
            return None
        bitrate = SearchTags.setting_number(settings.get('bitrate', ''))
        if not bitrate or bitrate <= 0:
            return None
        description = f"x{family} {rc} bitrate={settings['bitrate']}"
        if maxrate <= 0:
            return f"{description}, no VBV"
        if maxrate > VBV_RATIO_MAX * bitrate:
            return f"{description}, {maxrate_key}={settings[maxrate_key]}"
        return None

    @staticmethod
    def setting_number(value: str) -> float | None:
        """
        Number of an x264/x265 setting ('4400' -> 4400.0), None when it isn't a finite number
        """
        try:
            number = float(value)
        except ValueError:
            return None
        return number if math.isfinite(number) else None

    @staticmethod
    def normalize_other_codec(video: dict, filename: str) -> str:
        """
        Codecs other than 264/265 (AV1, VP9, VC-1, MPEG-2, XviD...)
        """
        video_format = str(video.get('format') or '')
        if video_format == "MPEG Video":
            version = re.search(r'\d', str(video.get('format_version') or ''))
            return f"MPEG-{version.group(0)}" if version else "MPEG"
        if video_format == "MPEG-4 Visual":
            hint = f"{video.get('codec_id') or ''} {video.get('writing_library') or ''} {filename}".upper()
            if "XVID" in hint:
                return "XviD"
            if "DIVX" in hint or "DX50" in hint:
                return "DivX"
            return "MPEG-4"
        return video_format

    def mediainfo_video(self, category: str) -> dict:
        video = self.mediafile.video_track[0] if self.mediafile.video_track else {}
        video_format = str(video.get('format') or '')
        mediainfo_family = video_family.get(video_format)

        # The file name tells the family, MediaInfo wins when they don't agree
        family = self.name_family
        if video_format:
            if self.name_family and self.name_family != mediainfo_family:
                custom_console.bot_warning_log(
                    f"<> Video codec warning: the file name says {self.name_family} but MediaInfo says"
                    f" '{video_format}'. Using MediaInfo")
            family = mediainfo_family

        if not family:
            if video_format:
                return {category: self.normalize_other_codec(video, self.filename)}
            return {}

        # The encoder in MediaInfo is only a check: it is never read on a WEB-DL
        if self.release_type == "untouched":
            if self.encoder_signature(video):
                encoder = video.get('writing_library') or 'x' + family
                custom_console.bot_warning_log(
                    f"<> Warning: possible fake REMUX, the video track was encoded with '{encoder}'")
                self.add_review_reason(f"possible fake REMUX: video encoded with {encoder}")
            label = "untouched"
        elif self.release_type == "mux":
            # Not a REMUX: an encoded video is no fake. x264/x265 when the video was encoded (the signature, or
            # x264/x265 in the name when the signature was removed), AVC/HEVC when it is the video of the disc
            encoded = self.encoder_signature(video) or self.name_encode_codec(self.filename)
            label = "encode" if encoded else "untouched"
        elif self.release_type in ("encode", "web"):
            label = self.release_type
            if self.release_type == "web" and self.web_dl_source():
                home_encode = self.home_encode_settings(video)
                if home_encode:
                    custom_console.bot_warning_log(
                        f"<> Warning: possible WEBRip, the video track was encoded with {home_encode}:"
                        f" a WEB-DL keeps the stream of the service. Check the source in the name")
                    self.add_review_reason(f"possible WEBRip: {home_encode}")
        else:
            # BluRay alone or no source: the x264/x265 signature makes it an encode. When the name writes the source
            # (es. 'Movie.2025.1080p.BluRay.x264-GRP') x264/x265 in the name do too: the signature is often removed.
            # A source read from MediaInfo (es. a DVD copy) is not overruled by the name
            name_source = bool(self.tags_dict.get('source')) and not self.mediainfo_tags
            encoded = self.encoder_signature(video) or (name_source and self.name_encode_codec(self.filename))
            label = "encode" if encoded else "web"

        return {category: video_codec_labels[label][family]}

    def mediainfo_hdr(self, category: str) -> dict:
        if self.mediafile.video_track:
            for video in self.mediafile.video_track:
                hdr_format_commercial = video.get('hdr_format_commercial', "")
                hdr_format = video.get('hdr_format', "")
                other_hdr_format = video.get('other_hdr_format', "")
                colour_primaries = video.get('color_primaries', "")
                matrix_coefficients = video.get('matrix_coefficients', "")
                bit_depth = video.get('bit_depth', "")
                transfer_characteristics = video.get('transfer_characteristics', "")
                transfer_characteristics_original = video.get('transfer_characteristics_original', "")
                # Check hdr
                if hdr_format_commercial or hdr_format:
                    hdr, unknown = hdr_tag(hdr_format_commercial, hdr_format)
                    custom_console.bot_log(f"Hdr format: '{hdr_format}'")
                    custom_console.bot_log(f"Hdr format commercial: '{hdr_format_commercial}'")
                    if unknown:
                        custom_console.bot_warning_log(
                            f"<> HDR Warning: unknown HDR format {unknown} in '{hdr_format_commercial}',"
                            f" the tag is '{hdr}'")

                    # Search for fake remux
                    if hdr.startswith("DV") and any("dvhe.08" in s or "Profile 8" in s for s in other_hdr_format):
                        if self.tags_dict.get('remux', ''):
                            remux = self.tags_dict.get('remux', '')
                            remux.append('HYBRID')
                            self.tags_dict.update({'remux': remux})
                            custom_console.bot_warning_log(
                                f"<> Warning: HYBRID REMUX with {other_hdr_format}")
                    return {category: hdr}
                else:
                    if "2020" in colour_primaries and "2020" in matrix_coefficients:
                        # HLG has no HDR metadata, so MediaInfo has no HDR format: only the transfer tells it
                        if is_hlg(transfer_characteristics, transfer_characteristics_original):
                            return {category: 'HLG'}
                        if bit_depth == 10 and transfer_characteristics.strip() == 'PQ':
                            return {category: 'PQ10'}
                        else:
                            custom_console.bot_warning_log(f"<> PQ10 Warning:")
                            custom_console.bot_log(f"colour_primaries: {colour_primaries}")
                            custom_console.bot_log(f"matrix_coefficients: {matrix_coefficients}")
                            custom_console.bot_log(f"bit_depth: |{bit_depth}|")
                            custom_console.bot_log(f"transfer_characteristics: |{transfer_characteristics}|")

        return {}

    def mediainfo_uhd(self, category: str) -> dict:
        """
        The resolution and its UHD/FullHD/HD/SD tag. An unknown resolution ('altro': MediaInfo has no width)
        is not written, and a resolution with no tag has only the resolution
        """
        mapping = {
            '2160p': 'UHD',
            '1080p': 'FullHD',
            '1080i': 'FullHD',
            '720p': 'HD',
            '576p': 'SD',
            '576i': 'SD',
            '480p': 'SD',
            '480i': 'SD',
        }
        resolution = self.media.resolution
        if not resolution or str(resolution).lower() == System.NO_RESOLUTION:
            return {}
        tags = {'resolution': resolution}
        if resolution in mapping:
            tags['uhd'] = mapping[resolution]
        return tags

    @staticmethod
    def detect_releaser(name: str) -> str:
        """
        The release group at the end of a file or folder name, with a '-' before it: '-NAHOM' from '..H.264-NAHOM',
        '-LFi' from '..AVC.LFi', '-Dr4gon MIRCrew' from '..x264-Dr4gon MIRCrew.mkv'. '' when there is none

        guessit reads it. It counts only at the end of the name after a separator ('Spider-Man.2002..' has no group)
        and when it isn't a language or a word like MULTI ('..AC3.ITA-ENG'). Otherwise the releasers of SIGNS_LIST
        are searched at the end of the name, the longest first ('SP33DY94-MIRCREW' before 'MIRCREW')
        """
        base_name = VIDEO_EXTENSION.sub("", str(name).strip())

        group = guessit.guessit(base_name).get("release_group")
        if isinstance(group, str) and SearchTags.is_release_group(group, base_name):
            return f"-{group}"

        return SearchTags.sign_at_the_end(base_name, [sign for sign in SIGNS_LIST if sign.upper() not in VIDEO_CODECS])

    @staticmethod
    def sign_at_the_end(base_name: str, signs) -> str:
        """
        The longest sign of signs at the end of base_name, after a separator, with a '-' before it. '' when none is
        """
        # '-', '_', '.' and spaces between the words of a sign are interchangeable, so 'IDN-CREW' also finds
        # 'iDN_CreW' instead of stopping at 'CreW'
        for sign in sorted(signs, key=len, reverse=True):
            words = [word for word in re.split(r"[-_. ]+", str(sign)) if word]
            if not words:
                continue
            pattern = r"(?<![^\W_])" + r"[-_. ]+".join(re.escape(word) for word in words) + r"\]?$"
            match = re.search(pattern, base_name, re.IGNORECASE)
            if match:
                return f"-{match.group(0).rstrip(']')}"
        return ""

    @staticmethod
    def is_release_group(group: str, base_name: str) -> bool:
        """
        The release group guessit read is at the end of the name, after a separator, and is not a language or a tag
        """
        if not re.search(r"[-. _\[]" + re.escape(group) + r"\]?$", base_name, re.IGNORECASE):
            return False
        if group.upper() in NOT_A_GROUP or HDR_TAGS_ONLY.fullmatch(group):
            return False
        # A group with a tag among its words took part of the name with it: 'Sub - iDN_CreW' from '..Sub - iDN_CreW'
        words = [word for word in re.split(r"[-_. ]+", group) if word]
        if len(words) > 1 and any(word.upper() in NOT_A_GROUP for word in words):
            return False
        for language in (babelfish.Language.fromalpha3b, babelfish.Language.fromalpha2):
            try:
                language(group.lower())
                return False
            except (ValueError, KeyError, babelfish.Error):
                pass
        return True
