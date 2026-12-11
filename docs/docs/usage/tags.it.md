# Tag e titoli

Il titolo del torrent è composto dal **titolo del media** più una serie di **tag** ricavati dall'analisi del file: risoluzione, sorgente, codec audio/video, lingua, HDR…

Tag generabili: `version`, `resolution`, `uhd`, `platform`, `source`, `remux`, `multi`, `acodec`, `channels`, `flag`, `subtitle`, `vcodec`, `hdr`.

`video_encoder` è ancora accettato in `TAGS_POSITION_*` e in `ban_list.json`, così le configurazioni esistenti continuano a funzionare, ma non aggiunge più nulla: l'encoder fa parte di `vcodec`.

## Come viene costruito il titolo

Per ogni film e serie il bot **costruisce da zero** titolo e tag a partire dall'analisi tecnica del media (MediaInfo) e dal nome del file, nell'ordine definito da `TAGS_POSITION_MOVIE` / `TAGS_POSITION_SERIE` ([Opzioni avanzate](../config/options.md#posizione-dei-tag-nel-titolo)). Succede a ogni upload: non c'è un flag da attivare (il vecchio flag `-b` di Unit3Dup non esiste più).

Quando TMDB trova il film o la serie, il titolo è il **titolo italiano di TMDB**, con la sua punteggiatura (`Spider-Man: No Way Home`), anche quando il nome del file è in inglese. Senza traduzione italiana, o se la ricerca su TMDB viene saltata, il titolo viene dal nome.

Il titolo ricavato dal nome mantiene i caratteri speciali scritti nel nome: `Spider-Man.No.Way.Home.2021` diventa `Spider-Man No Way Home`, `Mission: Impossible - Dead Reckoning (2023)` mantiene i due punti e il trattino.

## Pack di stagioni ed episodi

Un pack di stagione si scrive `S04`, un pack di episodi `S04E01-06`, anche quando nel nome c'è uno spazio o un punto tra stagione ed episodi (`S04 E01-06`, `S04.E01-06`). Sul tracker entrambi hanno numero episodio `0` (pack). Quando il pack contiene tutti gli episodi di una stagione conclusa su TMDB (`S04E01-10` di una stagione da 10 episodi), il titolo riporta solo `S04`.

**Non rinomina il tuo file**: costruisce solo il titolo del torrent mostrato sulla pagina del tracker, a meno che non attivi [`RENAME_FILES`](../config/options.md#rinomina-i-file-come-il-titolo).

## Risoluzione

La risoluzione (tag `resolution`, tag `uhd` e risoluzione sul tracker) viene letta dalla larghezza e dall'altezza nel MediaInfo, non dal nome del file. Un video non 16:9 è ridotto su un solo lato, quindi la risoluzione è la più alta raggiunta da uno dei due: un film scope 1920×800 e un 4:3 o anamorfico 1440×1080 sono entrambi `1080p`.

| Risoluzione | `uhd` | Larghezza ≥ | o altezza ≥ |
|---|---|---|---|
| `2160p` | UHD | 3200 | 1800 |
| `1080p` | FullHD | 1600 | 900 |
| `720p` | HD | 1100 | 600 |
| `576p` | SD | 960 | 540 |

Sotto il `576p` la risoluzione è l'altezza (`720×480` → `480p`).

Un video interlacciato (*Scan type* del MediaInfo `Interlaced`, `MBAFF` o `PAFF`) è `1080i`, `576i` o `480i`, le risoluzioni interlacciate del tracker: `2160p` e `720p` restano progressive.

## Codec video

La famiglia del codec (264, 265 o altro) viene letta dal nome del file (`x264`, `x265`, `H264`, `H.265`, `AVC`, `HEVC`…) o, se manca, dal MediaInfo. Se i due non concordano vince il MediaInfo e il bot mostra un avviso.

Il tipo di release, letto dai tag source/remux del nome del file, decide come si scrive il codec:

| Tipo di release | Tag | Codec |
|---|---|---|
| Untouched | `REMUX`, `BDREMUX`, `BDMUX`, `VU`, `UNTOUCHED`, `DVDMUX`, `FULL DISC` | `AVC` / `HEVC` |
| WEB-DL | `WEB-DL`, `WEB`, `WEBDL`, `WEB-DLMUX`, `WEBMUX`, `DLMUX`, `HDTV` | `H.264` / `H.265` |
| Encode | `ENCODE`, `WEBRIP`, `BDRIP`, `BRRIP`, `DVDRIP`, `UHDRIP`, `FHDRIP`, `WEB-DLRIP` | `x264` / `x265` |

Con `BLURAY` da solo, o senza tipo di release nel nome, il bot guarda l'encoder scritto nel MediaInfo: `x264` / `x265` se trova la firma x264/x265, altrimenti `H.264` / `H.265`. Su una release untouched la firma x264/x265 non cambia il titolo: mostra un avviso di "possibile falso REMUX" e manda l'upload in [moderazione](upload.md#moderazione). Su un WEB-DL (o DLMux, WEBMux) il bot legge le impostazioni di encoding: x264/x265 con CRF e senza limite VBV, oppure con ABR/2-pass e senza limite VBV o con un limite più di 4 volte il bitrate medio, vuol dire che il video è stato ricodificato, perché un servizio di streaming limita sempre il bitrate vicino al valore medio. Il titolo non cambia, compare un avviso di "possibile WEBRip" e l'upload va in moderazione. La sola firma x264 va bene: alcuni servizi codificano con x264. Gli altri codec (AV1, VP9, VC-1, MPEG-2, XviD…) vengono scritti così come sono.

## Sorgente e tipo sul tracker

La sorgente scritta nel nome (`WEB-DL`, `WEBRip`, `REMUX`, `DLMux`…) decide anche il **tipo** del torrent sul tracker: vince su codec e tag generici scritti prima (`HEVC`, `FullHD`, `BluRay`), quindi `Film.2020.1080p.HEVC.WEB-DL` è un WEB-DL e `Film.2020.1080p.BluRay.REMUX` un Remux. Il bot guarda prima il nome della cartella, poi quello del file video. Senza sorgente nel nome, un codec (`x264`, `HEVC`…) vale Encode.

La sorgente può stare tra punti, underscore, trattini o parentesi (`Film_2020_BDRip_1080p`, `Film.2020.(WEB-DL).1080p`). Senza anno o stagione nel nome viene letta anche prima della risoluzione (`Film_BDRip_1080p`), ma solo per le sorgenti che non possono essere una parola del titolo: `Charlotte's Web 1080p` non è un WEB-DL.

I rip delle piattaforme streaming vengono divisi in piattaforma e sorgente: `NFRip` diventa `NF WEBRip` (vale per tutte le piattaforme di `tags_list.json`, es. `AMZNRip` → `AMZN WEBRip`).

### Sorgente dal MediaInfo

Se il nome del file non ha una sorgente, il bot prova a leggerla dal MediaInfo e la scrive nel titolo e nel tipo del tracker:

- il nome della release che molti file conservano nel titolo dei metadati (es. `Film.2020.1080p.WEB-DL.H.264-GRP` → `WEB-DL`). Un titolo semplice, senza anno, stagione o risoluzione, viene ignorato
- il disco da cui è stato rippato il video (`Original source medium` scritto da MakeMKV e simili): `Blu-ray` con la traccia video copiata così com'è diventa `BluRay REMUX`, ricodificata con x264/x265 `BluRay`; un DVD ricodificato diventa `DVDRip`

Se nemmeno il MediaInfo dice la sorgente, un video H.264/H.265 segue come il releaser ha scritto il codec nel nome:

- `H264`, `H.264`, `H265` o `H.265`, senza la firma x264/x265 nella traccia video: lo stream di un servizio, `WEB-DL H.264` / `WEB-DL H.265` e il tipo WEB-DL
- `x264`, `x265`, `AVC` o `HEVC`, oppure la firma x264/x265 nella traccia video (qualunque cosa dica il nome): un encode, `BluRay x264` / `BluRay x265` e il tipo Encode
- nessun codec nel nome e nessuna firma: il titolo resta senza sorgente (`H.264` / `H.265`)

Un video AV1 o VP9, oppure codificato con HandBrake, SVT-AV1, libaom, rav1e o libvpx (`Writing application` del file o `Writing library` della traccia video), è sempre un encode: HandBrake ricodifica il video, e questi codec sono quelli degli encode fatti in casa. Con l'H.264 di HandBrake, `H264` nel nome non lo rende un WEB-DL.

Un encode con una traccia audio E-AC-3 (Dolby Digital Plus, anche Atmos) è un `WEBRip` e prende il tipo WEBRip: l'E-AC-3 è l'audio dei servizi di streaming, quasi mai l'audio principale di un Blu-ray (`A casa tutti bene (2018) 1080p AV1 EAC3 ITA` codificato con HandBrake → `WEBRip AV1`). Senza E-AC-3 l'encode resta `BluRay` con il tipo Encode (`BluRay x264`, `BluRay AV1`).

Nel log trovi da dove arriva la sorgente (`Source not in the file name: '...' from MediaInfo`, oppure `Source not in the file name nor in MediaInfo: '...'` con il motivo).

## Codec audio

Il titolo tiene al massimo due codec audio: il **miglior codec ITA** e il **miglior codec ENG** (senza italiano né inglese, il miglior codec della lingua scritta). Se resta posto, viene riempito con le migliori tracce senza lingua. Codec dal migliore: `TrueHD`, `DTS-HD MA`, `FLAC`, `PCM`, `DTS-ES`, `DTS`, `DD+`, `DD`, `AAC`, `HE-AAC`, `Opus`, `MPEG`. A parità di codec vincono Atmos e poi più canali. Lo stesso codec viene scritto una volta sola. Dopo il codec vengono scritti i canali letti dal MediaInfo: `1.0`, `2.0`, `5.1` o `7.1`.

Dopo i codec vengono le lingue: con una o due lingue audio sono scritte tutte, prima `ITA` (es. `DD+ 5.1 ITA ENG`, `DD 5.1 DTS-HD MA 5.1 ITA JPN`). Con tre o più lingue sono scritte solo `ITA` e `ENG`, o solo quella delle due presente nel file, e le altre diventano il tag `multi` (`MULTI`), es. `MULTI DD 5.1 DD+ 5.1 ITA ENG`; un file senza italiano né inglese ha la bandiera della sua prima lingua.

## I tre file di personalizzazione

Stanno nella cartella di configurazione (`ittup_config`) e vengono creati al primo avvio con valori di default. Sono JSON modificabili con un editor di testo.

### `tags_list.json` — tag personalizzati

Mappa **parola → tipo di tag**: insegna al bot a riconoscere parole nei nomi dei file e classificarle.

```json
{
    "REMUX": "remux",
    "WEB-DL": "source",
    "AMZN": "platform"
}
```

Usato nella costruzione del titolo: se nel nome del file compare la parola, il valore corrispondente finisce nel tag giusto del titolo. Puoi aggiungere le tue voci (es. sigle di release group o sorgenti particolari).

La parola viene trovata con qualunque combinazione di maiuscole e minuscole, e il titolo la scrive come la chiave di `tags_list.json`: `Movie.2020.Repack…` e `Movie.2020.repack…` danno entrambi `REPACK`, `Remux` dà `REMUX`, `Amzn` dà `AMZN`. Alcune sorgenti hanno una grafia fissa: `BluRay`, `WEB-DL`, `WEBRip`, `BDRip`, `UHDRip`, `WEBMux`.

!!! warning "File richiesto"
    Se `tags_list.json` manca, il bot lo segnala all'avvio.

### `ban_list.json` — tag da escludere dall'autobuild

Esclude interi **tipi di tag** dalla ricostruzione del titolo: un tag elencato qui non finisce mai nel titolo costruito dal bot. Le chiavi sono i nomi dei tag (gli stessi usati in `TAGS_POSITION_*`); il valore è solo un segnaposto.

Esempio — mai includere il codec video nel titolo:

```json
{
    "vcodec": "banned"
}
```

### `sign_list.json` — firme releaser

Lista delle firme riconosciute come **release group**. Insieme a `RELEASER_SIGN` ([Opzioni avanzate](../config/options.md#lingua-anonimato-e-firma)) gestisce la firma in coda al titolo (max 20 caratteri, caratteri speciali rimossi).

## Titolo manuale

Quando il nome del file è troppo sporco per ricavarne il titolo (capita con i pack di stagioni senza titolo):

```bash
ittup -u "/percorso/S01.pack.1080p.mkv" -notitle "Nome Della Serie"
```

`-notitle` forza il titolo usato per la **ricerca su TMDB**, senza toccare i tag tecnici.
