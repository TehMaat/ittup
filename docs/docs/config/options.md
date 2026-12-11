# Advanced options

`user_preferences` section of `ittup.json` (plus `console_options` at the bottom). None of these options is required: the defaults are fine to start with.

## Screenshots

```json
"NUMBER_OF_SCREENSHOTS": 4,
"COMPRESS_SCSHOT": 3,
"RESIZE_SCSHOT": "False",
"TIMEOUT_SCSHOT": 120,
"TONEMAP_SCSHOT": "False",
"SCREENSHOTS_QUORUM": "False",
"WEBP_ENABLED": "False",
```

| Key | Effect |
|---|---|
| `NUMBER_OF_SCREENSHOTS` | How many screenshots to extract from the video |
| `COMPRESS_SCSHOT` | Image compression level |
| `RESIZE_SCSHOT` | Resize screenshots before uploading |
| `TIMEOUT_SCSHOT` | Max **seconds** ffmpeg can take for a single screenshot (`0` = no limit) |
| `TONEMAP_SCSHOT` | `True` = tone maps the HDR screenshots to SDR. `False` (default) = original HDR frames (faster, washed out colors) |
| `WEBP_ENABLED` | Adds an animated webp to the torrent description |
| `SCREENSHOTS_QUORUM` | `True` = a content is uploaded only with all its screenshots on the image hosts, see [Image hosts](imagehosts.md#every-screenshot-or-no-upload). `False` (default) = uploaded with the screenshots that made it |

Screenshots are taken evenly between 10% and 90% of the video. A frame that is too dark is replaced with a brighter one close to it. With `TONEMAP_SCSHOT` set to `True`, HDR videos (HDR10, HDR10+, HLG, Dolby Vision with an HDR10 base layer) are tone mapped to SDR, so the colors don't look washed out: this needs an ffmpeg build with the `zscale` filter (libzimg), included in the common builds. With a Vulkan GPU the `libplacebo` filter is used instead, which also fixes the colors of Dolby Vision profile 5. Without a GPU (e.g. in a container) Vulkan runs on the CPU and libplacebo is very slow: zscale is used, and libplacebo only for what zscale can't handle. If the 4K HDR screenshots stop with `Time Out`, raise `TIMEOUT_SCSHOT`.

## Duplicates

```json
"DUPLICATE_ON": "true",
"SKIP_DUPLICATE": "false",
"SIZE_TH": 10,
```

| Key | Effect |
|---|---|
| `DUPLICATE_ON` | Enables the duplicate check before every upload (same as the `-dup` flag) |
| `SKIP_DUPLICATE` | Skips the content when a duplicate is found, without asking |
| `SIZE_TH` | Percentage threshold: a torrent on the tracker counts as "same content" if its size differs from your file within this percentage |

How the check works:

1. The bot searches the tracker for the title and, for movies and TV shows, for the **TMDB ID** too: it finds the torrents uploaded with a different title (e.g. the original title instead of the Italian one)
2. It skips the torrents of another category and those with **another resolution** (a 720p is not a duplicate of a 1080p)
3. It compares title and year (with the same TMDB ID it is enough to be the same movie or show), season and episode
4. Last, it compares the size with `SIZE_TH`

The log shows how many torrents it checked (`Duplicate check: N torrents on the tracker for '...'`) and, when there are none, `No duplicates of '...'`.

## Cache

```json
"CACHE_PATH": "no_path",
"CACHE_SCR": "False",
"CACHE_DBONLINE": "False",
"TMDB_DEBUG": "False",
```

| Key | Effect |
|---|---|
| `CACHE_PATH` | Cache folder (default: `ittup_config/cache_path`) |
| `CACHE_SCR` | Reuses screenshots already extracted |
| `CACHE_DBONLINE` | Caches the online lookups on disk: the TMDB/IMDB/TVDB/IGDB IDs found for each title and the answers of TMDB, TVDB and IGDB. An upload or a scan repeated on the same contents doesn't send the same requests again. The data is kept for 30 days (the details of a show, which change with its new episodes, for a day); searches with no results are not saved |
| `TMDB_DEBUG` | Logs the TMDB title-matching scores (title, original, alternative titles, translations). Makes extra HTTP requests: keep it off unless you are debugging a wrong match |

## Language, anonymity and signature

```json
"PREFERRED_LANG": "all",
"ANON": "False",
"PERSONAL_RELEASE": "False",
"AUTO_MODERATION": "True",
"RELEASER_SIGN": "",
"TORRENT_COMMENT": "no_comment",
```

| Key | Effect |
|---|---|
| `PREFERRED_LANG` | Preferred language code (ISO 3166, e.g. `it`) or `all`: the bot warns when the audio doesn't match |
| `ANON` | **Anonymous** upload: your username doesn't appear on the torrent page |
| `PERSONAL_RELEASE` | Marks every upload as a personal release (same as the `-personal` flag) |
| `AUTO_MODERATION` | `True` (default) = a file that may not be what its name says (a possible fake REMUX or WEBRip) is uploaded and sent to the staff's moderation, see [Upload](../usage/upload.md#moderation). `False` = only a warning in the log |
| `RELEASER_SIGN` | Your releaser signature, appended to the title (max 20 characters; see [Tags and titles](../usage/tags.md)) |
| `TORRENT_COMMENT` | Comment embedded in the `.torrent` file |

## Tag order in the title

```json
"TAGS_POSITION_MOVIE": ["title", "year", "part", "version", "resolution", "uhd", "platform", "source", "remux", "multi", "acodec", "channels", "flag", "subtitle", "hdr", "vcodec"],
"TAGS_POSITION_SERIE": ["title", "season", "version", "resolution", "uhd", "platform", "source", "remux", "multi", "acodec", "channels", "flag", "subtitle", "hdr", "vcodec"],
```

The **order** in which tags build the torrent title, for movies and TV shows. You can reorder or remove entries (minimum 5); names must stay within the allowed set. Details: [Tags and titles](../usage/tags.md).

## Rename the files as the title

```json
"RENAME_FILES": "False",
```

With `True` the bot **renames the original files on disk** as the title shown on the tracker, with dots instead of spaces, before creating the torrent: `movie.2021.1080p.web-dl.mkv` becomes `Spider-Man.No.Way.Home.2021.1080p.WEB-DL.DD+.5.1.ITA.ENG.H.264.mkv`. It works with `-u`, `-f`, `-scan` and `-watcher`, for movies and TV shows.

To decide upload by upload, leave `False` and add **`-rename`** when a file needs it (e.g. a file named only `Movie (2021)`); with `True`, **`-norename`** skips the rename in one run (e.g. a file already seeded elsewhere). The flag wins over the setting, for every file of the run.

For a folder, the folder takes the title; the video file of a movie folder takes it too, and in a season pack each episode takes the title with its own `SxxExx`. An episode keeps its episode title after the `SxxExx`: `Show S02E07 The Beginning 1080p HEVC.mkv` becomes `Show.S02E07.The.Beginning.1080p.WEB-DL…H.265.mkv`. A folder with more movies keeps the file names. Characters that are not valid in a file name (`:` `?` `*`…) are removed.

Before renaming, the bot **checks the current name** against what it should say (from the title and MediaInfo):

| Current name | What it does |
|---|---|
| Only the title (also with the year or the season), e.g. `Spider-Man (2021)` | Renames it as the title, with no other check |
| Resolution, year or video codec different from MediaInfo, or no resolution, video codec or audio codec | Renames it as the title |
| Complete but with no source, e.g. `Movie.2021.1080p.DDP5.1.H.264-GRP` | Adds the source of the title after the resolution, in the style of the name: `Movie.2021.1080p.WEB-DL.DDP5.1.H.264-GRP` (the source is [read from MediaInfo](../usage/tags.md#source-from-mediainfo) when the name has none) |
| Complete | Keeps it |

During the upload each decision is shown on screen and in the log, with its reason:

```text
[RENAME_FILES] Checking the names of 'movie.2021.1080p.ddp5.1.h.264-grp.mkv' against the title 'Movie.2021.1080p.WEB-DL.DD+.5.1.ITA.H.264'
[RENAME_FILES] 'movie.2021.1080p.ddp5.1.h.264-grp.mkv': added the source 'WEB-DL' missing from the name
Renamed 'movie.2021.1080p.ddp5.1.h.264-grp.mkv' -> 'movie.2021.1080p.WEB-DL.ddp5.1.h.264-grp.mkv'
```

!!! warning "Files seeded elsewhere"
    A renamed file is no longer found by the clients that were already seeding it with its old name.

## Default source

```json
"DEFAULT_SOURCE": "",
```

The source of the files whose name and MediaInfo don't tell it, e.g. `"WEB-DL"` on a seedbox that downloads only WEB-DL. Empty (the default), the bot guesses it from the codec written in the name, as described in [Source from MediaInfo](../usage/tags.md#source-from-mediainfo).

- The value is a source tag of the tags list, in any case: `WEB-DL`, `WEBRip`, `BluRay`, `HDTV`… The title writes it as the tags list does (`web-dl` and `WEB` become `WEB-DL`). Any other value stops the bot with `Please Fix 'DEFAULT_SOURCE'`.
- It is used **only** when neither the name nor MediaInfo tell the source: `WEBRip` in the name, a release name in the metadata or `Original source medium: Blu-ray` always win. When it is used, it wins over the guess from the codec (`x264` in the name is no longer taken as a `BluRay` encode).
- The title, the tracker type and [`RENAME_FILES`](#rename-the-files-as-the-title) take the same source: `movie.2021.1080p.ddp5.1.x264-grp.mkv` gets the title `... 1080p WEB-DL ... H.264` and, with `RENAME_FILES`, the name `movie.2021.1080p.WEB-DL.ddp5.1.x264-grp.mkv`.
- A video encoded at home (x264/x265 with CRF and no VBV) with `DEFAULT_SOURCE` `WEB-DL` still gets the warning `possible WEBRip` and the upload asks for moderation.

The log shows it: `Source not in the file name nor in MediaInfo: 'WEB-DL' from DEFAULT_SOURCE`.

## Corrupted files

```json
"CHECK_CORRUPTED": "True",
"CHECK_CORRUPTED_START": 10,
"CHECK_CORRUPTED_END": 90,
"CHECK_CORRUPTED_IGNORE_DV": "False",
```

Before the upload, `ffprobe` reads every video file (the file, or each video of a folder) and decodes a few frames at the start, middle and end of the range from `CHECK_CORRUPTED_START` to `CHECK_CORRUPTED_END` percent of the duration (10% and 90% by default). A file that can't be read, has damaged data or is truncated (e.g. a download that didn't finish) is not uploaded: the error is shown and the bot moves on to the next one. It takes less than a second per file. Set it to `False` to skip the check.

Only the video counts: the errors of the subtitle decoders (e.g. `Invalid palette id 0` of a Blu-ray PGS track) don't make the file corrupted, and a frame without timestamp after the seek (e.g. VC-1 in MKV) is placed by the timestamp of its packets.

The check needs ffprobe 5.1 or newer: ffprobe 4.4 (e.g. Ubuntu 22.04) decodes only the first of the frames, so every file would look truncated. With an older ffprobe the bot stops with `[FFMPEG-ffprobe too old]`.

`CHECK_CORRUPTED_IGNORE_DV` (`False` by default): some Dolby Vision files have malformed RPU metadata on a few frames, and ffmpeg logs it as an error (e.g. `RPU validation failed: 0 <= el_bit_depth_minus8 = 32 <= 8`) even though the video decodes fine. With `True` these Dolby Vision metadata errors don't make the file corrupted: the bot shows a warning and uploads it. Any other error still skips the file.

## Watcher

```json
"WATCHER_INTERVAL": 60,
"WATCHER_TIMEOUT": 3600,
"WATCHER_PATH": "no_path",
"WATCHER_DESTINATION_PATH": "no_path",
"WATCHER_QUARANTINE_PATH": "no_path",
"WATCHER_MAX_RETRIES": 5,
```

| Key | Effect |
|---|---|
| `WATCHER_INTERVAL` | How many **seconds** between watcher checks |
| `WATCHER_TIMEOUT` | Maximum **seconds** to process a single file or folder: if it's still running, it's stopped and skipped. `0` = no limit |
| `WATCHER_PATH` | Watched folder (e.g. where your client downloads) |
| `WATCHER_DESTINATION_PATH` | Folder where files are moved and then uploaded |
| `WATCHER_QUARANTINE_PATH` | Folder where the failed uploads are moved, with an `.error.txt` file that tells why ([Quarantine](../usage/watcher.md#quarantine)) |
| `WATCHER_MAX_RETRIES` | How many times an upload stopped by a temporary error (network, rate limit, tracker offline) is retried, with a wait that doubles from 1 minute to 1 hour. Then it is quarantined |

How it works: [Watcher](../usage/watcher.md).

## Paths

```json
"TORRENT_ARCHIVE_PATH": "no_path",
```

Folder where the bot archives the generated `.torrent` files, inside the `ITT` subfolder (`<archive>/ITT/...`). With `no_path` it uses the default inside `ittup_config`.

## YouTube

```json
"YOUTUBE_PREF_LANG": "IT",
"SKIP_YOUTUBE": "true",
"SKIP_TMDB": "false",
```

| Key | Effect |
|---|---|
| `YOUTUBE_PREF_LANG` | Country/language code (ISO 3166, e.g. `IT`) used to search trailers on YouTube |
| `SKIP_YOUTUBE` | Skips the YouTube trailer search entirely |
| `SKIP_TMDB` | Doesn't ask for the TMDB ID of a title TMDB doesn't find (not recommended for videos); the IDs typed in previous uploads are still used ([Titles not found on TMDB](../usage/upload.md#titles-not-found-on-tmdb)) |

## FAST_LOAD

```json
"FAST_LOAD": "0",
```

Limits how many items are processed per run (useful values: 1–150; `0` = no limit). Handy to test a `-scan` on a huge folder without processing all of it.

## Console colors (`console_options`)

```json
"console_options": {
    "NORMAL_COLOR": "blue bold",
    "ERROR_COLOR": "red bold",
    "WELCOME_MESSAGE": "https://itatorrents.xyz",
    "WELCOME_MESSAGE_COLOR": "blue",
    "WELCOME_MESSAGE_BORDER_COLOR": "yellow",
    "PANEL_MESSAGE_COLOR": "blue",
    "PANEL_MESSAGE_BORDER_COLOR": "yellow",
    "QUESTION_MESSAGE_COLOR": "yellow"
}
```

Customize the console text and colors. Allowed colors: `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`, plus the `bold` variant (e.g. `"cyan bold"`).
