# -*- coding: utf-8 -*-
import ipaddress
import json
import os
import shutil
import re
import unicodedata

from datetime import datetime

from pydantic import BaseModel, model_validator
from pathvalidate import sanitize_filepath
from urllib.parse import urlparse
from pathlib import Path

from ittup.common.trackers.signs_list import SIGNS_LIST
from ittup.common.trackers.tags_list import TAGS_LIST
from ittup.common.trackers.ban_list import BAN_LIST
from ittup.common.trackers import tracker_list

from ittup.common.utility import ManageTitles

from ittup.common.about import __version__

config_file = "ittup.json"
user_tags_file = "tags_list.json"
user_sign_file = "sign_list.json"
bane_file = "ban_list.json"

version = __version__

if os.name == "nt":
    CONFIG_DIR: Path = Path(os.getenv("LOCALAPPDATA", ".")) / "ittup_config"
    # Configuration folder used by Unit3Dup, the project ITTup was forked from
    LEGACY_CONFIG_DIR: Path = Path(os.getenv("LOCALAPPDATA", ".")) / "Unit3Dup_config"
else:
    CONFIG_DIR: Path = Path.home() / "ittup_config"
    LEGACY_CONFIG_DIR: Path = Path.home() / "Unit3Dup_config"

WATCHER_DESTINATION_PATH: Path = CONFIG_DIR / "watcher_destination_path"
WATCHER_PATH: Path = CONFIG_DIR / "watcher_path"
WATCHER_QUARANTINE_PATH: Path = CONFIG_DIR / "watcher_quarantine_path"
# The watcher uploads left to do, kept across restarts
WATCHER_QUEUE_PATH: Path = CONFIG_DIR / "watcher_queue.json"
# The TMDB IDs typed by the user for the titles TMDB doesn't find: not asked again for the same title
MANUAL_IDS_PATH: Path = CONFIG_DIR / "manual_ids.json"
CACHE_PATH: Path = CONFIG_DIR / "cache_path"
TORRENT_ARCHIVE_PATH: Path = CONFIG_DIR / "torrent_archive_path"
# The screenshots of the contents not uploaded that the image hosts could not delete: remove them by hand
SCREENSHOTS_TO_DELETE_PATH: Path = CONFIG_DIR / "screenshots_to_delete.txt"
DEFAULT_JSON_PATH: Path = CONFIG_DIR / f"{config_file}"
USER_TAGS_PATH: Path = CONFIG_DIR / f"{user_tags_file}"
USER_SIGN_PATH: Path = CONFIG_DIR / f"{user_sign_file}"
BAN_TAGS_PATH: Path = CONFIG_DIR / f"{bane_file}"

# Legacy file name -> new path
LEGACY_CONFIG_FILES: dict[str, Path] = {
    "Unit3Dbot.json": DEFAULT_JSON_PATH,
    user_tags_file: USER_TAGS_PATH,
    user_sign_file: USER_SIGN_PATH,
    bane_file: BAN_TAGS_PATH,
}

# Attributes where '' already means the default value: older versions added the new attributes to the
# user's json file with an empty value. The config file is rewritten with the default value
EMPTY_MEANS_DEFAULT: dict[str, set[str]] = {
    "torrent_client_config": {"QBIT_SKIP_CHECK", "QBIT_ENABLED"},
    "user_preferences": {"TMDB_DEBUG", "RENAME_FILES", "CHECK_CORRUPTED", "CHECK_CORRUPTED_START",
                         "CHECK_CORRUPTED_END", "CHECK_CORRUPTED_IGNORE_DV", "WATCHER_TIMEOUT",
                         "WATCHER_MAX_RETRIES", "WATCHER_PATH", "WATCHER_DESTINATION_PATH",
                         "WATCHER_QUARANTINE_PATH", "TORRENT_ARCHIVE_PATH", "CACHE_PATH", "TIMEOUT_SCSHOT",
                         "TONEMAP_SCSHOT", "SCREENSHOTS_QUORUM"},
}

# Renamed attributes, section -> {old name: new name}: the new one takes the value of the old one,
# unless the user's json file already has it. The old name is obsolete (it stays in the backup)
RENAMED_KEYS: dict[str, dict[str, str]] = {
    # ImgFI (imgfi.com) replaced by OnlyImage (onlyimage.org)
    "tracker_config": {"IMGFI_KEY": "ONLYIMAGE_KEY"},
    "user_preferences": {"IMGFI_PRIORITY": "ONLYIMAGE_PRIORITY"},
}

# Old name -> what the user should check after the value moved to the new name
RENAMED_KEYS_NOTES: dict[str, str] = {
    "IMGFI_KEY": "ImgFI has been replaced by OnlyImage: your ImgFI key is now ONLYIMAGE_KEY. If the uploads"
                 " to OnlyImage fail, create a key on https://onlyimage.org and put it in ONLYIMAGE_KEY",
}


def get_default_path(field: str) -> str:
    default_paths = {
        "TORRENT_ARCHIVE_PATH": TORRENT_ARCHIVE_PATH,
        "CACHE_PATH": CACHE_PATH,
        "WATCHER_DESTINATION_PATH": WATCHER_DESTINATION_PATH,
        "WATCHER_PATH": WATCHER_PATH,
        "WATCHER_QUARANTINE_PATH": WATCHER_QUARANTINE_PATH,
    }
    return str(default_paths[field])


class Ccolors:
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'


class TrackerConfig(BaseModel):
    ITT_URL: str
    ITT_APIKEY: str | None = None
    ITT_PID: str | None = None
    TMDB_APIKEY: str | None = None
    TVDB_APIKEY: str | None = None
    IMGBB_KEY: str | None = None
    FREE_IMAGE_KEY: str | None = None
    LENSDUMP_KEY: str | None = None
    PTSCREENS_KEY: str | None = None
    ONLYIMAGE_KEY: str | None = None
    PASSIMA_KEY: str | None = None
    IMARIDE_KEY: str | None = None
    YOUTUBE_KEY: str | None = None
    IGDB_CLIENT_ID: str | None = None
    IGDB_ID_SECRET: str | None = None


class TorrentClientConfig(BaseModel):
    QBIT_USER: str | None = None
    QBIT_PASS: str | None = None
    QBIT_HOST: str = "http://localhost"
    # None: the port of QBIT_HOST or of its scheme (reverse proxy)
    QBIT_PORT: int | None = 8080
    SHARED_QBIT_PATH: str | None = None
    QBIT_SKIP_CHECK: bool = True
    QBIT_ENABLED: bool = True
    TRASM_USER: str | None = None
    TRASM_PASS: str | None = None
    TRASM_HOST: str = "http://localhost"
    TRASM_PORT: int = 9091
    SHARED_TRASM_PATH: str | None = None
    RTORR_USER: str | None = None
    RTORR_PASS: str | None = None
    RTORR_HOST: str = "scgi://localhost"
    RTORR_PORT: int = 5000
    SHARED_RTORR_PATH: str | None = None
    TORRENT_CLIENT: str | None = None
    TAG: str | None = None
    CATEGORY_MOVIE: str | None = None
    CATEGORY_TV: str | None = None


class UserPreferences(BaseModel):
    PTSCREENS_PRIORITY: int = 0
    LENSDUMP_PRIORITY: int = 1
    FREE_IMAGE_PRIORITY: int = 2
    IMGBB_PRIORITY: int = 3
    ONLYIMAGE_PRIORITY: int = 4
    PASSIMA_PRIORITY: int = 5
    IMARIDE_PRIORITY: int = 6
    TAGS_POSITION_MOVIE: list[str] | None = None
    TAGS_POSITION_SERIE: list[str] | None = None

    NUMBER_OF_SCREENSHOTS: int = 4
    YOUTUBE_PREF_LANG: str | None = None
    DUPLICATE_ON: bool = False
    SKIP_DUPLICATE: bool = False
    SKIP_TMDB: bool = False
    SKIP_YOUTUBE: bool = False
    SIZE_TH: int = 50
    WATCHER_INTERVAL: int = 60
    WATCHER_TIMEOUT: int = 3600
    WATCHER_PATH: str | None = None
    WATCHER_DESTINATION_PATH: str | None = None
    WATCHER_QUARANTINE_PATH: str | None = None
    WATCHER_MAX_RETRIES: int = 5
    TORRENT_ARCHIVE_PATH: str | None = None
    CACHE_PATH: str | None = None
    COMPRESS_SCSHOT: int = 4
    RESIZE_SCSHOT: bool = False
    TIMEOUT_SCSHOT: int = 120
    TONEMAP_SCSHOT: bool = False
    SCREENSHOTS_QUORUM: bool = False
    TORRENT_COMMENT: str | None = "no_comment"
    PREFERRED_LANG: str | None = "all"
    RELEASER_SIGN: str | None = None
    ANON: bool = False
    WEBP_ENABLED: bool = False
    CACHE_SCR: bool = False
    CACHE_DBONLINE: bool = False
    TMDB_DEBUG: bool = False
    PERSONAL_RELEASE: bool = False
    AUTO_MODERATION: bool = True
    RENAME_FILES: bool = False
    # Source of the files whose name and MediaInfo don't tell it (es. 'WEB-DL'), None: deduced from the codec
    DEFAULT_SOURCE: str | None = None
    CHECK_CORRUPTED: bool = True
    CHECK_CORRUPTED_START: int = 10
    CHECK_CORRUPTED_END: int = 90
    CHECK_CORRUPTED_IGNORE_DV: bool = False
    FAST_LOAD: int = 0
    MY_SIGN: str | None = None
    MY_URL: str | None = None
    MY_TEXT_H: str | None = None
    MY_TEXT_1: str | None = None
    MY_TEXT_2: str | None = None
    MY_TEXT_3: str | None = None

class Options(BaseModel):
    FTPX_USER: str = "user"
    FTPX_PASS: str = "pass"
    FTPX_IP: str = "127.0.0.1"
    FTPX_PORT: int = 2121
    FTPX_LOCAL_PATH: str | None = None
    FTPX_ROOT: str = "."
    FTPX_KEEP_ALIVE: bool = False


class ConsoleOptions(BaseModel):
    NORMAL_COLOR: str = "blue bold"
    ERROR_COLOR: str = "red bold"
    WELCOME_MESSAGE: str = "ITT"
    WELCOME_MESSAGE_COLOR: str = "blue"
    WELCOME_MESSAGE_BORDER_COLOR: str = "yellow"
    PANEL_MESSAGE_COLOR: str = "blue"
    PANEL_MESSAGE_BORDER_COLOR: str = "yellow"
    QUESTION_MESSAGE_COLOR: str = "yellow"


class Validate:

    @staticmethod
    def url(value: str, field_name: str) -> str:
        """
        Validates URL
        """
        parsed_url = urlparse(value)
        if not (parsed_url.scheme and parsed_url.netloc) or parsed_url.scheme not in ["http", "https"]:
            print(f"->  Invalid URL value for {field_name} '{value}'")
            exit(1)
        return value

    @staticmethod
    def pid(value: str, field_name: str) -> str:
        """
        Validates pid
        """
        # If pid is unset
        if 'no_pid' in value.lower():
            print(f"->  No PID value for {field_name} '{value}'")
            exit(1)
        return value

    @staticmethod
    def string(value: str | None, field_name: str) -> str | None:
        """
        Validates string
        """
        if isinstance(value, str) and value.strip() or 'no_key' in value.lower():
            return value

        # Dont exit if the field_name is a tracker name
        tracker_from_field_name = field_name.split('_')[0]
        if tracker_from_field_name in tracker_list:
            return value
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
        exit(1)

    @staticmethod
    def validate_path(path: str) -> str | None:
        try:
            # Remove wrong chars
            sanitized_path = sanitize_filepath(path)

            # not configured = no_path -> the caller falls back to the default path
            if 'no_path' in sanitized_path.lower():
                return None

            # '.' current path
            if sanitized_path == '.':
                return sanitized_path

            # Test for absolute path ('~' is expanded by the caller)
            return sanitized_path if os.path.isabs(os.path.expanduser(path)) else None
        except ValueError:
            # not a valid path
            return None

    @staticmethod
    def validate_shared_path(path: str) -> str | None:
        try:
            if 'no_path' not in path.lower():
                return sanitize_filepath(path)
            return None
        except ValueError:
            # not a valid path
            return None

    @staticmethod
    def validate_tags_position(position_list: list) -> list | None:

        if not position_list:
            print(f"-> Invalid TAG POSITION list. The list is empty !")
            exit(1)

        if len(position_list) > 17 or len(position_list) < 5:
            print(f"-> Invalid Tag list: number of elements exceeds the maximum allowed tags!")
            exit(1)

        for tag in position_list:
            if tag.lower() not in ["title", "part", "year", "season", "version", "resolution", "uhd", "platform",
                                   "source",
                                   "remux",
                                   "multi", "acodec", "channels", "flag", "subtitle", "vcodec", "hdr", "video_encoder"]:
                print(f"-> Invalid TAG '{tag}'. Please fix your configuration file")
                exit(1)

        return position_list

    @staticmethod
    def unit3dup_path(path: str | None, field_name: str, default_path: str, must_exist: bool = True) -> str | None:
        """
        Validates path
        must_exist: False for a folder created when it is first used (the watcher quarantine)
        return: validated and verified path, with '~' expanded, or the default path
        """
        if isinstance(path, str) and path.strip():
            if validate_path := Validate.validate_path(path=path):
                validate_path = os.path.expanduser(validate_path)
                # check if path exist
                if not must_exist or Path(validate_path).is_dir():
                    return validate_path
                print(f"{Ccolors.WARNING}'{field_name}': the folder '{path}' does not exist."
                      f" Using the default '{default_path}'{Ccolors.ENDC}")
        # otherwise return the default path
        return default_path

    @staticmethod
    def shared_path(path: str | None, field_name: str) -> str | None:
        """
        Validates string
        return: sanitized path or None
        """
        # if it's a str and not an empty string
        if isinstance(path, str) and path.strip():
            # I need to check if it's a valid path without it existing
            # Example:
            # On Linux shared folder:
            # /mnt/hgfs/test_folder
            # On Windows torrent_path:
            # c:\test_folder
            # The torrent client will point to c:\test_folder
            if validate_path := Validate.validate_shared_path(path=path):
                return validate_path
            else:
                # // None = invalid dir
                return None
        return None

    @staticmethod
    def colors(value: str | None, field_name: str) -> str:
        """
        Validates string colors
        """
        if isinstance(value, str) and value.strip():
            if value.lower() in ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
                                 "black bold", "red bold", "green bold", "yellow bold", "blue bold", "magenta bold",
                                 "cyan bold", "white bold"]:
                return value
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
        exit(1)

    @staticmethod
    def iso3166(value: str | None, field_name: str) -> str | None:
        """
        Validates iso3166
        """
        if isinstance(value, str) and value.strip():
            if ManageTitles.convert_iso(value):
                return value
            if value.lower() == 'all':
                return value
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
        exit(1)

    @staticmethod
    def ip(value: str, field_name: str, default_value: str) -> str:
        """
        Validates IP address
        """
        if not value:
            return default_value
        try:
            parsed_ip = ipaddress.ip_address(value)
            return value
        except ValueError:
            print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
            exit(1)

    @staticmethod
    def host(value: str, field_name: str, default_value: str) -> str:
        """
        Validates a host: an IP, a hostname or a FQDN, with an optional scheme, port and path
        e.g. '127.0.0.1', 'seedbox.example.com', 'https://seedbox.example.com/qbittorrent/' (reverse proxy)
        """
        if not value or not value.strip():
            return default_value
        value = value.strip()
        try:
            # An IPv6 without the square brackets
            ipaddress.ip_address(value)
            return value
        except ValueError:
            pass
        # urlparse needs a scheme to read the host
        url = urlparse(value if value.lower().startswith(("http://", "https://")) else f"//{value}")
        try:
            hostname = url.hostname
            # Raises ValueError for a port that is not a number
            url.port
        except ValueError:
            hostname = None
        if hostname and not url.netloc.endswith(':') and not url.query and not url.fragment:
            try:
                ipaddress.ip_address(hostname)
                return value
            except ValueError:
                # Hostname or FQDN: letters, digits and '-' in each label
                if all(re.fullmatch(r"(?!-)[a-z0-9-]{1,63}(?<!-)", label)
                       for label in hostname.rstrip(".").split(".")):
                    return value
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
        exit(1)

    @staticmethod
    def sign(sign: str) -> str | None:

        title = unicodedata.normalize("NFKD", sign)
        title = title.encode("ascii", "ignore").decode()

        title = re.sub(r'[^A-Za-z0-9.\-_\[\]() ]', '', title)
        title = re.sub(r'\s+', ' ', title).strip()
        return title[:20]

    @staticmethod
    def source(value: str, field_name: str) -> str | None:
        """
        A source tag of the tags list ('WEB-DL', 'WEBRip', 'BluRay'..), any case. Empty: None
        """
        if not isinstance(value, str):
            print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
            exit(1)
        value = value.strip()
        if not value:
            return None
        if TAGS_LIST.get(value.upper()) == "source":
            return value
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json: a source tag (es. WEB-DL, WEBRip,"
              f" BluRay, HDTV) or empty")
        exit(1)

    @staticmethod
    def integer(value: int | str, field_name: str) -> int:
        """
        Validates integer
        """
        try:
            return int(value)
        except (ValueError, TypeError):
            print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
            exit(1)

    @staticmethod
    def boolean(value: bool | str, field_name: str) -> bool:
        """
        Validates boolean
        """
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            normalized_value = value.strip().lower()
            if normalized_value in {"true", "1", "yes"}:
                return True
            elif normalized_value in {"false", "0", "no"}:
                return False
        print(f"-> Please Fix '{field_name}' ['{value}'] in settings.json")
        exit(1)


class Config(BaseModel):
    tracker_config: TrackerConfig
    torrent_client_config: TorrentClientConfig
    user_preferences: UserPreferences
    options: Options
    console_options: ConsoleOptions

    @model_validator(mode='before')
    def set_default_tracker_config(cls, v):

        section = v['tracker_config']
        for field, value in section.items():
            # Obsolete keys left in the user's json file are ignored
            if field.upper() not in TrackerConfig.model_fields:
                continue
            if value is None:
                print(f"Please fix the '{field}' value")
                exit(1)
            else:
                field = field.upper()

                if field in ['ITT_URL']:
                    section[field] = Validate.url(value=section[field], field_name=field)

                if field in ['ITT_PID']:
                    section[field] = Validate.pid(value=section[field], field_name=field)
                else:
                    section[field] = Validate.string(value=section[field], field_name=field)
        return v

    @model_validator(mode='before')
    def set_default_torrent_client_config(cls, v):

        section = v['torrent_client_config']
        for field, value in section.items():
            # Obsolete keys left in the user's json file are ignored
            if field.upper() not in TorrentClientConfig.model_fields:
                continue
            if value is None:
                print(f"Please fix the '{field}' value")
                exit(1)
            else:
                field = field.upper()

                if field == 'QBIT_HOST':
                    section[field] = Validate.host(value=section[field], field_name=field, default_value="127.0.0.1")

                if field == 'TRASM_HOST':
                    section[field] = Validate.ip(value=section[field], field_name=field, default_value="127.0.0.1")

                # No port: QBIT_HOST behind a reverse proxy
                if field == 'QBIT_PORT' and str(section[field]).strip() == '':
                    section[field] = None
                elif field in ['QBIT_PORT', 'TRASM_PORT', 'RTORR_PORT']:
                    section[field] = Validate.integer(value=section[field], field_name=field)

                if field in ['QBIT_PASS', 'TRASM_PASS', 'RTORR_PASS', 'QBIT_USER', 'TRASM_USER', 'RTORR_USER',
                            'TORRENT_CLIENT', 'TAG',  'RTORR_HOST']:
                    section[field] = Validate.string(value=section[field], field_name=field)

                if field in ['SHARED_TRASM_PATH', 'SHARED_QBIT_PATH', 'SHARED_RTORR_PATH']:
                    section[field] = Validate.shared_path(path=section[field], field_name=field)

                if field in ['QBIT_SKIP_CHECK', 'QBIT_ENABLED']:
                    # New attribute added to an existing json file with an empty value: use the default
                    if section[field] == '':
                        section[field] = 'True'
                    section[field] = Validate.boolean(value=section[field], field_name=field)

        return v

    @model_validator(mode='before')
    def set_default_user_preferences(cls, v):
        section = v['user_preferences']

        for field, value in section.items():
            # Obsolete keys left in the user's json file are ignored
            if field.upper() not in UserPreferences.model_fields:
                continue
            if value is None:
                print(f"Please fix the '{field}' value")
                exit(1)
            else:
                field = field.upper()

                # New attribute added to an existing json file with an empty value: use the default
                if field in ['TMDB_DEBUG', 'RENAME_FILES', 'CHECK_CORRUPTED_IGNORE_DV',
                             'TONEMAP_SCSHOT', 'SCREENSHOTS_QUORUM'] and section[field] == '':
                    section[field] = 'False'
                if field == 'CHECK_CORRUPTED' and section[field] == '':
                    section[field] = 'True'
                if field in ['WATCHER_TIMEOUT', 'WATCHER_MAX_RETRIES', 'CHECK_CORRUPTED_START',
                             'CHECK_CORRUPTED_END', 'TIMEOUT_SCSHOT'] and section[field] == '':
                    section[field] = UserPreferences.model_fields[field].default

                if field in ['DUPLICATE_ON', 'SKIP_DUPLICATE', 'SKIP_TMDB', 'SKIP_YOUTUBE', 'RESIZE_SCSHOT', 'ANON',
                             'WEBP_ENABLED', 'CACHE_SCR', 'CACHE_DBONLINE', 'TMDB_DEBUG', 'PERSONAL_RELEASE',
                             'RENAME_FILES', 'CHECK_CORRUPTED', 'CHECK_CORRUPTED_IGNORE_DV', 'TONEMAP_SCSHOT',
                             'SCREENSHOTS_QUORUM', 'AUTO_MODERATION']:
                    section[field] = Validate.boolean(value=section[field], field_name=field)

                if field in ['TORRENT_COMMENT', 'WATCHER_PATH']:
                    section[field] = Validate.string(value=section[field], field_name=field)

                if field in ['NUMBER_OF_SCREENSHOTS', 'COMPRESS_SCSHOT', 'IMGBB_PRIORITY', 'FREE_IMAGE_PRIORITY',
                             'LENSDUMP_PRIORITY', 'PASSIMA_PRIORITY', 'IMARIDE_PRIORITY', 'WATCHER_INTERVAL', 'SIZE_TH',
                             'FAST_LOAD', 'WATCHER_TIMEOUT', 'WATCHER_MAX_RETRIES', 'CHECK_CORRUPTED_START',
                             'CHECK_CORRUPTED_END', 'TIMEOUT_SCSHOT']:
                    section[field] = Validate.integer(value=section[field], field_name=field)

                if field in ['CHECK_CORRUPTED_START', 'CHECK_CORRUPTED_END'] and not 0 <= section[field] <= 100:
                    print(f"-> Please Fix '{field}' ['{section[field]}'] in settings.json: a percentage from 0 to 100")
                    exit(1)

                if field in ['PREFERRED_LANG', 'YOUTUBE_PREF_LANG']:
                    section[field] = Validate.iso3166(value=section[field], field_name=field)

                if field == 'CACHE_PATH':
                    section[field] = Validate.unit3dup_path(path=section[field], field_name=field,
                                                            default_path=get_default_path(field=field))

                if field == 'WATCHER_DESTINATION_PATH':
                    section[field] = Validate.unit3dup_path(path=section[field], field_name=field,
                                                            default_path=get_default_path(field=field))

                if field == 'WATCHER_PATH':
                    section[field] = Validate.unit3dup_path(path=section[field], field_name=field,
                                                            default_path=get_default_path(field=field))

                # Created by the watcher when the first entry is quarantined
                if field == 'WATCHER_QUARANTINE_PATH':
                    section[field] = Validate.unit3dup_path(path=section[field], field_name=field,
                                                            default_path=get_default_path(field=field),
                                                            must_exist=False)

                if field == 'TORRENT_ARCHIVE_PATH':
                    section[field] = Validate.unit3dup_path(path=section[field], field_name=field,
                                                            default_path=get_default_path(field=field))

                if field == 'RELEASER_SIGN':
                    section[field] = Validate.sign(sign=section[field])

                if field == 'DEFAULT_SOURCE':
                    section[field] = Validate.source(value=section[field], field_name=field)

                if field in ['TAGS_POSITION_MOVIE']:
                    section[field] = Validate.validate_tags_position(position_list=section[field])

                if field in ['TAGS_POSITION_SERIE']:
                    section[field] = Validate.validate_tags_position(position_list=section[field])

        start = section.get('CHECK_CORRUPTED_START', UserPreferences.model_fields['CHECK_CORRUPTED_START'].default)
        end = section.get('CHECK_CORRUPTED_END', UserPreferences.model_fields['CHECK_CORRUPTED_END'].default)
        if start >= end:
            print(f"-> Please Fix 'CHECK_CORRUPTED_START' ['{start}'] and 'CHECK_CORRUPTED_END' ['{end}'] "
                  f"in settings.json: the start must be lower than the end")
            exit(1)
        return v

    @model_validator(mode='before')
    def set_default_console_options(cls, v):
        section = v['console_options']

        for field, value in section.items():
            # Obsolete keys left in the user's json file are ignored
            if field.upper() not in ConsoleOptions.model_fields:
                continue
            if value is None:
                print(f"Please fix the '{field}' value")
                exit(1)
            else:
                field = field.upper()
                if field == 'WELCOME_MESSAGE':
                    section[field] = Validate.string(value=section[field], field_name=field)
                else:
                    section[field] = Validate.colors(value=section[field], field_name=field)
        return v


class Load:
    _instance = None
    version = version

    def __new__(cls, *args, **kwargs):
        # return the same instance..
        if not cls._instance:
            cls._instance = super(Load, cls).__new__(cls, *args, **kwargs)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        self.config = self.load_config()

    @staticmethod
    def create_tags_list_file(path: Path):
        """
        Creates a tags list file
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as tags_list_file:
            json.dump(TAGS_LIST, tags_list_file, ensure_ascii=False, indent=4)

    @staticmethod
    def create_sign_list_file(path: Path):
        """
        Creates a sign list file
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as tags_sign_file:
            json.dump(SIGNS_LIST, tags_sign_file, ensure_ascii=False, indent=4)

    @staticmethod
    def create_ban_list_file(path: Path):
        """
        Creates a ban list file
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as ban_list_file:
            json.dump(BAN_LIST, ban_list_file, ensure_ascii=False, indent=4)

    @staticmethod
    def default_config() -> dict:
        """
        The default configuration: the sections and attributes of the config file, in their order
        """
        return {
            "tracker_config": {
                "ITT_URL": "https://itatorrents.xyz",
                "ITT_APIKEY": "no_key",
                "ITT_PID": "no_key",
                "TMDB_APIKEY": "no_key",
                "TVDB_APIKEY": "no_key",
                "IMGBB_KEY": "no_key",
                "FREE_IMAGE_KEY": "no_key",
                "LENSDUMP_KEY": "no_key",
                "PTSCREENS_KEY": "no_key",
                "ONLYIMAGE_KEY": "no_key",
                "PASSIMA_KEY": "no_key",
                "IMARIDE_KEY": "no_key",
                "YOUTUBE_KEY": "no_key",
                "IGDB_CLIENT_ID": "no_key",
                "IGDB_ID_SECRET": "no_key",
            },
            "torrent_client_config": {
                "QBIT_USER": "admin",
                "QBIT_PASS": "no_pass",
                "QBIT_HOST": "127.0.0.1",
                "QBIT_PORT": "8080",
                "SHARED_QBIT_PATH": "no_path",
                "QBIT_SKIP_CHECK": "True",
                "QBIT_ENABLED": "True",
                "TRASM_USER": "admin",
                "TRASM_PASS": "no_pass",
                "TRASM_HOST": "127.0.0.1",
                "TRASM_PORT": "9091",
                "SHARED_TRASM_PATH": "no_path",
                "RTORR_USER": "admin",
                "RTORR_PASS": "no_pass",
                "RTORR_HOST": "127.0.0.1",
                "RTORR_PORT": "9091",
                "SHARED_RTORR_PATH": "no_path",
                "TORRENT_CLIENT": "qbittorrent",
                "TAG": "ADDED TORRENTS",
                "CATEGORY_MOVIE": "movie",
                "CATEGORY_TV": "tv"
            },
            "user_preferences": {
                "PTSCREENS_PRIORITY": 0,
                "LENSDUMP_PRIORITY": 1,
                "FREE_IMAGE_PRIORITY": 2,
                "IMGBB_PRIORITY": 3,
                "ONLYIMAGE_PRIORITY": 4,
                "PASSIMA_PRIORITY": 5,
                "IMARIDE_PRIORITY": 6,
                "NUMBER_OF_SCREENSHOTS": 4,
                "TAGS_POSITION_MOVIE": ["title", "year", "part", "version", "resolution", "uhd", "platform", "source",
                                        "remux",
                                        "multi", "acodec", "channels", "flag", "subtitle", "hdr", "vcodec"],

                "TAGS_POSITION_SERIE": ["title", "season", "version", "resolution", "uhd", "platform", "source",
                                        "remux",
                                        "multi", "acodec", "channels", "flag", "subtitle", "hdr", "vcodec"],

                "YOUTUBE_PREF_LANG": "IT",
                "DUPLICATE_ON": "true",
                "SKIP_DUPLICATE": "false",
                "SKIP_TMDB": "false",
                "SKIP_YOUTUBE": 'true',
                "SIZE_TH": 10,
                "WATCHER_INTERVAL": 60,
                "WATCHER_TIMEOUT": 3600,
                "WATCHER_PATH": "no_path",
                "WATCHER_DESTINATION_PATH": "no_path",
                "WATCHER_QUARANTINE_PATH": "no_path",
                "WATCHER_MAX_RETRIES": 5,
                "TORRENT_ARCHIVE_PATH": "no_path",
                "CACHE_PATH": "no_path",
                "COMPRESS_SCSHOT": 3,
                "RESIZE_SCSHOT": "False",
                "TIMEOUT_SCSHOT": 120,
                "TONEMAP_SCSHOT": "False",
                "SCREENSHOTS_QUORUM": "False",
                "TORRENT_COMMENT": "no_comment",
                "PREFERRED_LANG": "all",
                "ANON": "False",
                "WEBP_ENABLED": "False",
                "CACHE_SCR": "False",
                "CACHE_DBONLINE": "False",
                "TMDB_DEBUG": "False",
                "PERSONAL_RELEASE": "False",
                "AUTO_MODERATION": "True",
                "RENAME_FILES": "False",
                "DEFAULT_SOURCE": "",
                "CHECK_CORRUPTED": "True",
                "CHECK_CORRUPTED_START": 10,
                "CHECK_CORRUPTED_END": 90,
                "CHECK_CORRUPTED_IGNORE_DV": "False",
                "FAST_LOAD": "0",
                "RELEASER_SIGN": "",
                "MY_SIGN": "",
                "MY_URL": "",
                "MY_TEXT_1": "",
                "MY_TEXT_2": "",
                "MY_TEXT_3": "",
                "MY_TEXT_H": ""
            },
            "options": {
                "FTPX_USER": "user",
                "FTPX_PASS": "pass",
                "FTPX_IP": "127.0.0.1",
                "FTPX_PORT": 2121,
                "FTPX_LOCAL_PATH": ".",
                "FTPX_ROOT": ".",
                "FTPX_KEEP_ALIVE": "False",
            },
            "console_options": {
                "NORMAL_COLOR": "blue bold",
                "ERROR_COLOR": "red bold",
                "WELCOME_MESSAGE": "https://itatorrents.xyz",
                "WELCOME_MESSAGE_COLOR": "blue",
                "WELCOME_MESSAGE_BORDER_COLOR": "yellow",
                "PANEL_MESSAGE_COLOR": "blue",
                "PANEL_MESSAGE_BORDER_COLOR": "yellow",
                "QUESTION_MESSAGE_COLOR": "yellow",
            }
        }

    @staticmethod
    def create_default_json_file(path: Path):
        """
        Creates a default configuration file if it doesn't already exist
        """
        default_content = Load.default_config()

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as json_file:
            # pycharm type checking issue (json_file)
            json.dump(default_content, json_file, ensure_ascii=False, indent=4)

    @staticmethod
    def migrate_legacy_config():
        """
        Copy the Unit3Dup configuration into the ITTup configuration folder on the first run.
        The legacy folder is left untouched
        """
        if CONFIG_DIR.exists() or not LEGACY_CONFIG_DIR.is_dir():
            return

        copied = []
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        for legacy_name, new_path in LEGACY_CONFIG_FILES.items():
            legacy_path = LEGACY_CONFIG_DIR / legacy_name
            if legacy_path.is_file():
                shutil.copy2(legacy_path, new_path)
                copied.append(f"{legacy_path} -> {new_path}")

        if copied:
            print(f"{Ccolors.WARNING}-> Found a Unit3Dup configuration in '{LEGACY_CONFIG_DIR}'.{Ccolors.ENDC}")
            print(f"{Ccolors.WARNING}-> Copied to the new ITTup configuration folder '{CONFIG_DIR}':{Ccolors.ENDC}")
            for line in copied:
                print(f"   {line}")
            print(f"{Ccolors.WARNING}-> The old folder has not been modified. "
                  f"From now on edit only the files in '{CONFIG_DIR}'{Ccolors.ENDC}\n")

    @staticmethod
    def load_config():

        Load.migrate_legacy_config()

        if not WATCHER_DESTINATION_PATH.exists():
            print(f"Create default destination watcher path: {WATCHER_DESTINATION_PATH}")
            os.makedirs(WATCHER_DESTINATION_PATH)

        if not WATCHER_PATH.exists():
            print(f"Create default watcher path: {WATCHER_PATH}")
            os.makedirs(WATCHER_PATH)

        if not WATCHER_QUARANTINE_PATH.exists():
            print(f"Create default watcher quarantine path: {WATCHER_QUARANTINE_PATH}")
            os.makedirs(WATCHER_QUARANTINE_PATH)

        if not TORRENT_ARCHIVE_PATH.exists():
            print(f"Create default torrent archive path: {TORRENT_ARCHIVE_PATH}")
            os.makedirs(TORRENT_ARCHIVE_PATH)

        if not CACHE_PATH.exists():
            print(f"Create default cache path: {CACHE_PATH}")
            os.makedirs(CACHE_PATH)

        if not DEFAULT_JSON_PATH.exists():
            print(f"Create default configuration file: {DEFAULT_JSON_PATH}")
            Load.create_default_json_file(DEFAULT_JSON_PATH)

        if not USER_TAGS_PATH.exists():
            print(f"Create default Tags_list file: {USER_TAGS_PATH}")
            Load.create_tags_list_file(USER_TAGS_PATH)

        if not USER_SIGN_PATH.exists():
            print(f"Create default Sign_list file: {USER_SIGN_PATH}")
            Load.create_sign_list_file(USER_SIGN_PATH)

        if not BAN_TAGS_PATH.exists():
            print(f"Create default Ban_list file: {BAN_TAGS_PATH}")
            Load.create_ban_list_file(BAN_TAGS_PATH)

        # Since the last bot version there might are new attributes
        # Load the json file, find the difference between json file and the code. Update the user's json file
        update_config = JsonConfig(default_json_path=DEFAULT_JSON_PATH)
        json_data = update_config.process()

        if not json_data:
            print("Failed to Load default configuration file")
            exit(1)

        return Config(**json_data)


class JsonConfig:
    """
    Rebuild the config json from the default one at every version, keeping the user's values:
    the new attributes get their default value, the obsolete ones are dropped (they stay in the backup)
    """

    def __init__(self, default_json_path: Path):

        # json file path
        self.default_json_path = default_json_path

        # Load the file json
        self.file_config_data = self.validate_json()

        # section -> {attribute: default value} for the attributes added with their default value
        self.new_keys: dict[str, dict] = {}

        # section -> {attribute: default value} for the empty attributes set to their default value
        self.filled_keys: dict[str, dict] = {}

        # section -> [attribute] for the attributes, or the sections, not used anymore
        self.obsolete_keys: dict[str, list] = {}

        # section -> {old name: new name} for the renamed attributes that kept the user's value
        self.renamed_keys: dict[str, dict[str, str]] = {}

        # What to check after a renamed attribute kept a value set by the user
        self.renamed_notes: list[str] = []

    def get_config_updated(self) -> dict:
        """
        The default config with the user's values, in the order of the default config
        """
        rebuilt = {}
        for section, defaults in Load.default_config().items():
            user_section = self.file_config_data.get(section)
            if not isinstance(user_section, dict):
                user_section = {}
            # The attributes are read case-insensitively
            user_values = {key.upper(): value for key, value in user_section.items()}
            for old, new in RENAMED_KEYS.get(section, {}).items():
                if old in user_values and new not in user_values:
                    user_values[new] = user_values[old]
                    self.renamed_keys.setdefault(section, {})[old] = new
                    if old in RENAMED_KEYS_NOTES and user_values[old] not in ("", "no_key", None):
                        self.renamed_notes.append(RENAMED_KEYS_NOTES[old])

            rebuilt[section] = {}
            for key, default in defaults.items():
                if key not in user_values:
                    self.new_keys.setdefault(section, {})[key] = default
                    rebuilt[section][key] = default
                elif user_values[key] == '' and key in EMPTY_MEANS_DEFAULT.get(section, set()) and default != '':
                    self.filled_keys.setdefault(section, {})[key] = default
                    rebuilt[section][key] = default
                else:
                    rebuilt[section][key] = user_values[key]

            obsolete = [key for key in user_section if key.upper() not in defaults]
            if obsolete:
                self.obsolete_keys[section] = obsolete

        for section in self.file_config_data.keys() - rebuilt.keys():
            self.obsolete_keys[section] = ["(whole section)"]

        return rebuilt

    def validate_json(self) -> dict:
        try:
            with open(self.default_json_path, 'r') as file:
                json_data = file.read()
                return json.loads(json_data)

        except json.JSONDecodeError as e:
            print(f"* Please fix the error{Ccolors.WARNING} near Line {e.lineno}{Ccolors.ENDC}"
                  f" and {Ccolors.WARNING}Column {e.colno}{Ccolors.ENDC} in the config file: *\n")
            print(f"{e.msg}\n")
            # Seek And...
            self.aim(line=e.lineno, col=e.colno)
            exit(1)
        except FileNotFoundError:
            print(f"Configuration '{self.default_json_path}' not found")
            exit(1)

    def process(self) -> dict:

        # Json validated and rebuilt data
        json_updated = self.get_config_updated()

        # Same attributes, values and order: nothing to rewrite
        if json.dumps(json_updated) == json.dumps(self.file_config_data):
            return self.file_config_data

        # Advise the user
        self.json_message_new_attributes()

        # Keep every previous file: one backup for each rewrite
        backup_path = f"{self.default_json_path}.bak-{datetime.now():%Y%m%d%H%M%S}"
        shutil.copy2(self.default_json_path, backup_path)
        print(f"-> Backup the current json file..{backup_path}")

        # Update the current json file
        with open(f"{self.default_json_path}", 'w', encoding='utf-8') as file_w:
            # pycharm issue type checking ( file_w)
            json.dump(json_updated, file_w, ensure_ascii=False, indent=4)

        # Validate the file
        print(f"-> Json file updated and validated {self.default_json_path}")
        return self.validate_json()

    def json_message_new_attributes(self):

        print("-- ** The configuration file has been rebuilt for this version, with your values ** --")
        message = ''
        for section, keys in self.new_keys.items():
            message += f"New '{section}' attributes, with the default value: {keys}\n"

        for section, keys in self.filled_keys.items():
            message += f"Empty '{section}' attributes, set to the default value: {keys}\n"

        for section, keys in self.renamed_keys.items():
            message += f"Renamed '{section}' attributes, with your value: {keys}\n"

        for note in self.renamed_notes:
            message += f"{note}\n"

        for section, keys in self.obsolete_keys.items():
            message += f"Obsolete '{section}' attributes, removed (they are kept in the backup): {keys}\n"

        print(message)

    def aim(self, line: int, col: int):
        """
             Try to identify the exact location of json error
        Args:
            line: Error line from the try block
            col:  Error line from the try block
        Returns:
              None
        """

        # Open the configuration file
        with open(self.default_json_path, 'r') as file:
            lines = file.readlines()

        # Test the line value
        if 1 <= line <= len(lines):
            # Create a "context" around the error.... ( 'line' is 1-based )
            line_context1 = lines[line - 2].rstrip('\n') if line > 1 else None
            line_context2 = lines[line].rstrip('\n') if line < len(lines) else None

            # Try to identify the position
            line_text = lines[line - 1].rstrip('\n')
            if line_context1 is not None:
                print(f"{line_context1}")
            print(f"{Ccolors.WARNING}>>> {line_text}{Ccolors.ENDC}")

            # Put the cursor under the error
            cursor = ' ' * (col - 1) + '^'
            print(f"{Ccolors.WARNING}    {cursor}{Ccolors.ENDC}")
            if line_context2 is not None:
                print(f"{line_context2}")
        else:
            print("Line number is out of range !")
