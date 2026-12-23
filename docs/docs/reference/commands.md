# All commands

Synopsis:

```text
ittup [options]
```

Upload flags combine with each other (e.g. `-dup -u "<file>"`); search flags combine with the filters. Every flag also has a long form (`-u` / `--upload`).

## Configuration

| Flag | Argument | Description |
|---|---|---|
| `-check` | — | Checks the configuration files and the environment |
| `-upgrade`, `--upgrade` | `ask` (default), `wait`, `stop`, `force`, `check` | [Upgrades](../install/upgrade.md) ITTup, after asking what to do with the other ITTup processes running. `check` only checks: exit code 1 when a new version is out |

## Upload

| Flag | Argument | Description |
|---|---|---|
| `-u`, `--upload` | file path | Uploads a [single file](../usage/upload.md#-u-a-single-file) |
| `-f`, `--folder` | folder path | Uploads a [folder](../usage/upload.md#-f-a-folder) as a single torrent |
| `-scan` | path | Processes [everything](../usage/upload.md#-scan-everything-inside-a-path) inside the path |
| `-reseed` | — | [Reseed](../usage/reseed.md): downloads from the tracker the torrents of your local content |
| `-watcher` | — | Starts the [watcher](../usage/watcher.md) (monitored folder) |
| `-notitle` | "title" | [Manual title](../usage/tags.md#manual-title) for the TMDB search |
| `-tag` | name | [Release group](../usage/tags.md#release-group) at the end of the title, instead of the one in the file name or `RELEASER_SIGN` |
| `-force` | category | Forces the category: `movie`, `tv`, `game`, `edicola` (no argument: `movie`) |
| `-noseed` | — | Upload without handing the torrent to the client (no seeding) |
| `-noup` | — | Creates the `.torrent` in the archive only, no upload |
| `-dup`, `--duplicate` | — | Checks the tracker for duplicates before uploading |
| `-personal` | — | Marks as personal release |
| `-fl25` `-fl50` `-fl75` `-fl100` | — | Uploads as freeleech 25/50/75/100% (one at a time) |
| `-int`, `--internal` | — | Uploads as internal release |
| `-mod`, `--moderation` | — | Asks the tracker to [moderate](../usage/upload.md#moderation) the upload |
| `-fres`, `--force-resolution` | resolution | Uses this resolution (`720p`, `480p`, `altro`…) instead of the one read from MediaInfo, for every file of the run |
| `-rename`, `--rename` | — | [Renames the files](../config/options.md#rename-the-files-as-the-title) as the tracker title in this run, even with `RENAME_FILES` set to `False` |
| `-norename`, `--norename` | — | Doesn't rename the files in this run, even with `RENAME_FILES` set to `True` |
| `-ftp` | — | [Interactive FTP browser](../usage/ftp.md): download from the remote server and upload |

!!! note "Removed Unit3Dup flags"
    `-tracker` and `-mt` no longer exist: every upload goes to ItaTorrents, and passing them stops the bot with an error. `-b` is gone too: the title is always built automatically ([Tags and titles](../usage/tags.md)).

## Search

| Flag | Argument | Description |
|---|---|---|
| `-sch`, `--search` | "text" | [Searches](../usage/search.md) torrents by title |
| `-i`, `--info` | "text" | Like `-sch` with detailed information |
| `-dmp`, `--dump` | — | Full dump of the tracker titles (saved locally) |
| `-db`, `--dbsave` | — | Saves the search results to the local database |
| `-up`, `--uploader` | "name" | Torrents by uploader |
| `-d`, `--description` | "text" | Searches inside descriptions |
| `-bd`, `--bdinfo` | "text" | Shows the BDInfo of the results |
| `-m`, `--mediainfo` | "text" | Shows the MediaInfo of the results |

## Filters

| Flag | Argument | Description |
|---|---|---|
| `-st`, `--startyear` | year | From this year on |
| `-en`, `--endyear` | year | Up to this year |
| `-type` | type | Content type |
| `-res`, `--resolution` | resolution | Filter by resolution |
| `-file`, `--filename` | "name" | Filter by file name |
| `-se`, `--season` | number | Season |
| `-ep`, `--episode` | number | Episode |
| `-tmdb` | ID | By TMDB ID (with `-res`: title+resolution combo). With `-u` and `-f`: [the ID of the upload](../usage/upload.md#ids-in-the-command) |
| `-imdb` | ID | By IMDB ID. With `-u` and `-f`: [the ID of the upload](../usage/upload.md#ids-in-the-command) |
| `-tvdb` | ID | By TVDB ID. With `-u` and `-f`: [the ID of the upload](../usage/upload.md#ids-in-the-command) |
| `-mal` | ID | By MyAnimeList ID |
| `-playid` | ID | By playlist |
| `-coll` | ID | By collection |
| `-free` | percentage | By freeleech percentage |
| `-al`, `--alive` | — | Alive torrents only |
| `-dd`, `--dead` | — | Dead torrents only |
| `-dy`, `--dying` | — | Dying torrents only |

## Special views

| Flag | Description |
|---|---|
| `-du`, `--doubleup` | DoubleUp torrents |
| `-fe`, `--featured` | Featured torrents |
| `-re`, `--refundable` | Refundable torrents |
| `-str`, `--stream` | Stream-friendly torrents |
| `-sd`, `--standard` | SD torrents |
| `-hs`, `--highspeed` | Highspeed torrents |
| `-inter`, `--intern_r` | Internal releases |
| `-pr`, `--prelease` | Personal releases |
