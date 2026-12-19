# Changelog

## [1.14.0](https://github.com/TehMaat/ittup/compare/1.13.0...1.14.0) (2026-12-19)


### Features

* -fres/--force-resolution and 'altro' for resolutions unknown to the tracker ([f6092fb](https://github.com/TehMaat/ittup/commit/f6092fb0ff63911d2276554decea6b89a3392bf2)), closes [#108](https://github.com/TehMaat/ittup/issues/108)
* add -rename and -norename to override RENAME_FILES for one run ([#197](https://github.com/TehMaat/ittup/issues/197)) ([3e28452](https://github.com/TehMaat/ittup/commit/3e28452349fd8b3d982d2f84fde6357a5be12c28))
* add DEFAULT_SOURCE, the source of the files whose name and MediaInfo don't tell it ([ade4a8c](https://github.com/TehMaat/ittup/commit/ade4a8cd92637e3e8a22c096fcf3cb7868aba335))
* add DEFAULT_SOURCE, the source of the files whose name and MediaInfo don't tell it ([fa6e9dc](https://github.com/TehMaat/ittup/commit/fa6e9dc243bd803da7800ca534903a8777773b1b)), closes [#187](https://github.com/TehMaat/ittup/issues/187)
* add the Steam system requirements and Italian description to PC games ([5713971](https://github.com/TehMaat/ittup/commit/571397114c7729773b8792e5f0b7cb36e2f9f3f7)), closes [#151](https://github.com/TehMaat/ittup/issues/151)
* build the game description in sections, with cover and screenshots on the image hosts ([fbd7143](https://github.com/TehMaat/ittup/commit/fbd7143aea55a14b34a62bdd668b5f6c317b6c9d)), closes [#150](https://github.com/TehMaat/ittup/issues/150)
* flag a WEB-DL encoded with ABR/2-pass and no real VBV cap ([ec9b89c](https://github.com/TehMaat/ittup/commit/ec9b89c108663c7fcd784b476c572a9c192cfa1a)), closes [#168](https://github.com/TehMaat/ittup/issues/168)
* get every IGDB game field in a single query, filter on game_type, keep one trailer ([b2242c9](https://github.com/TehMaat/ittup/commit/b2242c94510edb9f81c6c243c676f30bef31ba77)), closes [#149](https://github.com/TehMaat/ittup/issues/149)
* remember the TMDB IDs typed by hand so the same title is not asked again ([3f34eab](https://github.com/TehMaat/ittup/commit/3f34eab17a5049a3e13398ba4718dd3398692370))
* send a possible fake REMUX to moderation instead of only warning ([2ddea70](https://github.com/TehMaat/ittup/commit/2ddea705691cba6488c0e6d357dfa64162831bec)), closes [#138](https://github.com/TehMaat/ittup/issues/138)
* send suspicious uploads (fake REMUX, possible WEBRip) to moderation ([e110a69](https://github.com/TehMaat/ittup/commit/e110a699a5f34e02bfe4a1385e6d77cb6f760e62))
* send the NFO of scene movies and series to the tracker ([00be854](https://github.com/TehMaat/ittup/commit/00be8545b9005024b8f2e94c942482ee4898842e))
* warn and ask for moderation on a WEB-DL encoded with CRF and no VBV ([6de93bb](https://github.com/TehMaat/ittup/commit/6de93bbb2dd765037d2403b0bd09a6697d6c2a2e)), closes [#137](https://github.com/TehMaat/ittup/issues/137)


### Bug Fixes

* don't take a BDMux or DVDMux as a REMUX: the video track decides x264 or AVC ([0f33eed](https://github.com/TehMaat/ittup/commit/0f33eedf6bb7f15b6ec7c4f9771ef7a4a42ca6ef)), closes [#202](https://github.com/TehMaat/ittup/issues/202)
* don't take HDR tags at the end of the name as the release group ([e0ac8d8](https://github.com/TehMaat/ittup/commit/e0ac8d8ae5e0af2154282abc682718676bd8f15c)), closes [#199](https://github.com/TehMaat/ittup/issues/199)
* duplicate check counts the size of symlinked files and folders ([69b29ac](https://github.com/TehMaat/ittup/commit/69b29ac9323c17c32da9e3fb549dd2dd32deee2e))
* duplicate check counts the size of symlinked files and folders ([0091cbe](https://github.com/TehMaat/ittup/commit/0091cbe06b677cf3839b666edc62d9c4861b23ee)), closes [#165](https://github.com/TehMaat/ittup/issues/165)
* ignore the errors of the subtitle decoders in the corrupted files check ([b00f568](https://github.com/TehMaat/ittup/commit/b00f568fa9ec8f3b188a91d814ecb26af563cc24)), closes [#192](https://github.com/TehMaat/ittup/issues/192)
* keep the dash before the releaser in the title of a game ([5d6bb92](https://github.com/TehMaat/ittup/commit/5d6bb92922b76156b300a8c134d1fded0392cc17))
* keep the episode title when RENAME_FILES renames an episode ([762d71a](https://github.com/TehMaat/ittup/commit/762d71aec59106d053c6aa659519cd2c5fe1067d)), closes [#198](https://github.com/TehMaat/ittup/issues/198)
* keep the full release sign when its words are joined by a different separator ([7aa795e](https://github.com/TehMaat/ittup/commit/7aa795e6f924e1f5e94d5c7bb826e3501c5646ca))
* keep the year of a date in the file name for the TMDB search ([4a04934](https://github.com/TehMaat/ittup/commit/4a04934c1034f12af7b54c9af4721f681553e80e)), closes [#183](https://github.com/TehMaat/ittup/issues/183)
* open the tracker cache database only at the first save, not at every duplicate check ([e8bf602](https://github.com/TehMaat/ittup/commit/e8bf60234f999473964b78bde1db5286cc44d4bd))
* place the frames without timestamp by their packets and re-enable the corrupted files check ([ae35517](https://github.com/TehMaat/ittup/commit/ae35517c191e1d0abab02edf6c720db64f2f015b)), closes [#128](https://github.com/TehMaat/ittup/issues/128)
* re-enable the corrupted files check without the VC-1 and PGS false positives ([ed71cab](https://github.com/TehMaat/ittup/commit/ed71cabb1c58450fa6a5dbb06dccd48f621b5567))
* replace the ImgFI image host with OnlyImage (onlyimage.org) ([2e237c2](https://github.com/TehMaat/ittup/commit/2e237c22cb68d2bf65fe282bd6c41cae3a23ef0d)), closes [#143](https://github.com/TehMaat/ittup/issues/143)
* split a series with a folder for each season in -scan and stop -f on it ([4e02ed0](https://github.com/TehMaat/ittup/commit/4e02ed00a66925265a6cf89128ef22c74854d18b))
* split a series with a folder for each season in -scan and stop -f on it ([536c600](https://github.com/TehMaat/ittup/commit/536c6007a16db4107ec059ecec96e708ec1d6cea)), closes [#116](https://github.com/TehMaat/ittup/issues/116)
* tag HLG videos without HDR format as HLG instead of SDR ([297cdea](https://github.com/TehMaat/ittup/commit/297cdea1216e632216fe7d7f6bf73ff298af8202)), closes [#181](https://github.com/TehMaat/ittup/issues/181)
* upload a .iso without video as a game, with the NFO of its folder ([453df30](https://github.com/TehMaat/ittup/commit/453df30a1f052bc0ca329146b0c19451613b178b)), closes [#170](https://github.com/TehMaat/ittup/issues/170)
* upload a game without a platform in the name as Windows, not Full Disc ([c7f9efa](https://github.com/TehMaat/ittup/commit/c7f9efa2067be8440f76aa5574acdb89173e6758)), closes [#175](https://github.com/TehMaat/ittup/issues/175)
* upload an AV1/HandBrake encode without source as WEBRip when its audio is E-AC-3 ([7d17b91](https://github.com/TehMaat/ittup/commit/7d17b91a40e7a9af66666b6ca5e09339621ed8ac))
* upload an AV1/HandBrake encode without source as WEBRip when its audio is E-AC-3 ([2fc90d3](https://github.com/TehMaat/ittup/commit/2fc90d35b80b88760beee818eb17f64d58300058)), closes [#189](https://github.com/TehMaat/ittup/issues/189)
* upload as WEB-DL H.264 a video without source and signature with H264 in the name ([768c10d](https://github.com/TehMaat/ittup/commit/768c10dd1411b80286299d2e9d66c48344869088)), closes [#185](https://github.com/TehMaat/ittup/issues/185)
* use ONLYIMAGE_KEY in the code merged from dev ([f1ae6be](https://github.com/TehMaat/ittup/commit/f1ae6be9c33b36afaa9a88bdad593eb42ad016f6)), closes [#143](https://github.com/TehMaat/ittup/issues/143)
* use the IGDB result chosen by the user instead of always the first one ([8a89fff](https://github.com/TehMaat/ittup/commit/8a89fffe94087b00f03ea0a1202effc769b4f76c))
* write BDMux, DLMux and the other *Mux sources once in the title, without REMUX ([141d619](https://github.com/TehMaat/ittup/commit/141d619f3ea04285a5ffe546b7d1795d7e3292e1))
* write BDMux, DLMux and the other *Mux sources once in the title, without REMUX ([1e59e2a](https://github.com/TehMaat/ittup/commit/1e59e2a866a398f95cb61b9f4305c61ef1008213)), closes [#202](https://github.com/TehMaat/ittup/issues/202)
* write BluRay and x264/x265 for an encode without source ([9caff15](https://github.com/TehMaat/ittup/commit/9caff1508c0b4f679e11540422ba0a6b8a43e897)), closes [#141](https://github.com/TehMaat/ittup/issues/141) [#144](https://github.com/TehMaat/ittup/issues/144)
* write DLMux in the title instead of DLMUX ([78b3b7d](https://github.com/TehMaat/ittup/commit/78b3b7d53d16f859108574af7a03849d2918cb2a))
* write DLMux in the title instead of DLMUX ([e3e8c48](https://github.com/TehMaat/ittup/commit/e3e8c48ef41324312f1d85a9d5ce7f6c1e70a4e2))
* write the tags of the file name in the title as the tags list does ([f771140](https://github.com/TehMaat/ittup/commit/f7711407136d885129c671fbc1e3487df5b8a59b)), closes [#177](https://github.com/TehMaat/ittup/issues/177)
* write x264/x265 from the file name for a BluRay with no encoder signature ([eea1faf](https://github.com/TehMaat/ittup/commit/eea1faf5c2d10a95aa06d00914816a94f3612c53))
* write x264/x265 from the file name for a BluRay with no encoder signature ([8f517fd](https://github.com/TehMaat/ittup/commit/8f517fd376a39e22b28b193763bade7026cf278f))


### Documentation

* describe the ABR/2-pass check of a possible WEBRip ([5dbd7ff](https://github.com/TehMaat/ittup/commit/5dbd7ff7aeb61e2d68d528184e194b9a187f2261)), closes [#168](https://github.com/TehMaat/ittup/issues/168)
* explain how -f and -scan handle a series with a folder for each season ([b8d3c6b](https://github.com/TehMaat/ittup/commit/b8d3c6be79f382300fbf4726d4777ab5aed399e8)), closes [#116](https://github.com/TehMaat/ittup/issues/116)
* list the spelling of the *Mux sources in the title ([8612180](https://github.com/TehMaat/ittup/commit/86121802ef3827688229b7f030f0ba7068d2d07a)), closes [#202](https://github.com/TehMaat/ittup/issues/202)
* say that the title writes the tags as tags_list.json does ([2607748](https://github.com/TehMaat/ittup/commit/2607748ff06fd94c3494b10dc6a20c810aa3ac25))
* say which type a game without a platform in the name gets ([5198046](https://github.com/TehMaat/ittup/commit/51980467755709115bdd899991d38bf6ad2247ed))

## [1.13.0](https://github.com/TehMaat/ittup/compare/1.12.1...1.13.0) (2026-11-11)


### Features

* don't upload a content without all its screenshots on the image hosts ([5b03ac5](https://github.com/TehMaat/ittup/commit/5b03ac5ac81de45ade2a84cae9c28dbc49985880))
* don't upload a content without all its screenshots on the image hosts ([7471a17](https://github.com/TehMaat/ittup/commit/7471a17da476a46e6a63577e43a03a7db9c70950)), closes [#76](https://github.com/TehMaat/ittup/issues/76)
* ittup --upgrade upgrades with the same pip, asking what to do with the processes running ([9e1cb3b](https://github.com/TehMaat/ittup/commit/9e1cb3bbbf3b2152118c5da5d94d0c5507059ed3)), closes [#103](https://github.com/TehMaat/ittup/issues/103)
* ittup --upgrade, with the ITTup processes running listed and handled ([6f6ce3e](https://github.com/TehMaat/ittup/commit/6f6ce3e7013953fb3c3c1733e3d59468342dba32))
* register the running watchers, scans and uploads, stop the watcher cleanly on SIGTERM ([ff93fee](https://github.com/TehMaat/ittup/commit/ff93feedfb4353d66a3eb7cbe6dd16f70dca7538)), closes [#103](https://github.com/TehMaat/ittup/issues/103)
* write only ITA and the original language in the title, MULTI for the other audio languages ([aa164e6](https://github.com/TehMaat/ittup/commit/aa164e6b8e1529d0245ec263b2c88aacd49e1c96))
* write only ITA and the original language in the title, MULTI for the other audio languages ([39e28d3](https://github.com/TehMaat/ittup/commit/39e28d39bd30c6b66b12bc2acb94828e6a7dc931)), closes [#104](https://github.com/TehMaat/ittup/issues/104)


### Bug Fixes

* a video below 576p is 480p, not its height ([6d5830a](https://github.com/TehMaat/ittup/commit/6d5830a04d11e3ccf138581950096f1faa051a87))
* a video below 576p is 480p, not its height ([ec4bd9c](https://github.com/TehMaat/ittup/commit/ec4bd9c80c26df8b3e69a743ef7ff8fdf494d8df))
* annotate the tags of TRACKData.match_tags for mypy ([1f48cde](https://github.com/TehMaat/ittup/commit/1f48cde3a98779d24c41b8ad3e0b01eb2305d268)), closes [#58](https://github.com/TehMaat/ittup/issues/58)
* disable the corrupted files check until [#128](https://github.com/TehMaat/ittup/issues/128) is fixed ([25240ca](https://github.com/TehMaat/ittup/commit/25240caec79c585d826d0ecd09e3345f901e0bf5))
* disable the corrupted files check until [#128](https://github.com/TehMaat/ittup/issues/128) is fixed ([6acb5e9](https://github.com/TehMaat/ittup/commit/6acb5e92db1538afab2db716d8f2aed00ed34e16))
* keep a single episode followed by v2, '-' or '_' out of the season pack ([b89f8c8](https://github.com/TehMaat/ittup/commit/b89f8c815047b9e578b0cafb1611e73fb8a53fa1)), closes [#114](https://github.com/TehMaat/ittup/issues/114)
* keep the order of the remux tags of the file name ([7e8df05](https://github.com/TehMaat/ittup/commit/7e8df05b5bb1668dc43fe2a280fad6fabccda99a))
* match only SXX or SXXEXX between spaces, dots, dashes or underscores ([42a51af](https://github.com/TehMaat/ittup/commit/42a51afd18b10e5a94d8c8cc4838d82a635371f5)), closes [#114](https://github.com/TehMaat/ittup/issues/114)
* pick the tracker type from a source written before the resolution ([978b00a](https://github.com/TehMaat/ittup/commit/978b00aab617f043c8521c8264cf3f387d879881))
* pick the tracker type from a source written before the resolution ([bf14aab](https://github.com/TehMaat/ittup/commit/bf14aab128dab3817bf19095173c5b060888224c)), closes [#58](https://github.com/TehMaat/ittup/issues/58)
* recognize a season pack when an 'E' and a number are inside a word ([a7fa673](https://github.com/TehMaat/ittup/commit/a7fa67356c6ed61822720996e6f60bdbba406812))
* recognize a season pack when an 'E' and a number are inside a word ([3730330](https://github.com/TehMaat/ittup/commit/3730330886d3cf2a7f3b1ad92b3e9b7412461aff)), closes [#114](https://github.com/TehMaat/ittup/issues/114)
* show the update notice of the release to an rc installed with --pre ([13b70f9](https://github.com/TehMaat/ittup/commit/13b70f9968de7c0f3b418e6498c810d4589ea700)), closes [#120](https://github.com/TehMaat/ittup/issues/120)
* tag DV HDR10+ instead of *HDR for Dolby Vision with HDR10+ and no HDR10 metadata ([16bbe6d](https://github.com/TehMaat/ittup/commit/16bbe6dff55c8c1b95e9b4e9ad4ff3322836f6aa))
* tag DV HDR10+ instead of *HDR for Dolby Vision with HDR10+ and no HDR10 metadata ([58e7c4b](https://github.com/TehMaat/ittup/commit/58e7c4b24eb89ec8afc96215b9a9bdcd128d21ea)), closes [#135](https://github.com/TehMaat/ittup/issues/135)
* the remux type is always 'VU REMUX' ([a65e12e](https://github.com/TehMaat/ittup/commit/a65e12e511bf2a55ed87f263405f144095e82a2c))
* the remux type is always 'VU REMUX', never 'REMUX VU' ([2f6c42b](https://github.com/TehMaat/ittup/commit/2f6c42b06321a8f97d083780095040f4c353269d))
* update pillow to 12.3.0 for PYSEC-2026-3493, PYSEC-2026-3494 and PYSEC-2026-3496 ([#110](https://github.com/TehMaat/ittup/issues/110)) ([662f8fe](https://github.com/TehMaat/ittup/commit/662f8fea638e8fdd13f6bb3268b18697f2382f77)), closes [#109](https://github.com/TehMaat/ittup/issues/109)
* update Pillow to 13.0.0 and ignore the unfixed diskcache advisory ([a1a6250](https://github.com/TehMaat/ittup/commit/a1a6250d5e9cdb74f9a43107d521744312a4875d))
* update Pillow to 13.0.0 and ignore the unfixed diskcache advisory ([315805c](https://github.com/TehMaat/ittup/commit/315805c6bf68e897c48e63bf0ec9b3a3f9e74403)), closes [#117](https://github.com/TehMaat/ittup/issues/117)
* write ITA and ENG with MULTI for more than two audio languages ([0736bbb](https://github.com/TehMaat/ittup/commit/0736bbb244ddca23635de2379d9545c01c857d35))
* write ITA and ENG with MULTI for more than two audio languages ([d312d3c](https://github.com/TehMaat/ittup/commit/d312d3cd1fc58d051568833b3f6d5b587c991066))


### Documentation

* install with pip or pip in a virtualenv, and a release candidate page ([483a997](https://github.com/TehMaat/ittup/commit/483a9974a6b772b07d88b97dd7e9f7421481eb8b)), closes [#121](https://github.com/TehMaat/ittup/issues/121)
* the tracker type from a source next to special characters or before the resolution ([808f09e](https://github.com/TehMaat/ittup/commit/808f09e71be0f0eaceafe06561dea4dc94823f2b)), closes [#58](https://github.com/TehMaat/ittup/issues/58)

## [1.12.1](https://github.com/TehMaat/ittup/compare/1.12.0...1.12.1) (2026-10-17)


### Bug Fixes

* screenshots lost on a temporary image host error ([102b7a3](https://github.com/TehMaat/ittup/commit/102b7a3816b4f8d8e5cb5e46615c208c4f016b4b))
* screenshots lost on a temporary image host error ([6e4d004](https://github.com/TehMaat/ittup/commit/6e4d00473fda5f54c85ca859cf647a3f775af1a9))

## [1.12.0](https://github.com/TehMaat/ittup/compare/1.11.0...1.12.0) (2026-10-16)


### Features

* HDR screenshot tone mapping off by default ([b2ed030](https://github.com/TehMaat/ittup/commit/b2ed030aa2f70eab64a6fb971272d255f8ab07a2))
* TONEMAP_SCSHOT to turn off the HDR screenshot tone mapping ([519804f](https://github.com/TehMaat/ittup/commit/519804fb208bbd9bfeb90351e60ede913fe2a9b7))
* TONEMAP_SCSHOT to turn off the HDR screenshot tone mapping ([91b8ae9](https://github.com/TehMaat/ittup/commit/91b8ae9320e494030c9e297edbfbd447609d68da))

## [1.11.0](https://github.com/TehMaat/ittup/compare/1.10.1...1.11.0) (2026-10-16)


### Features

* configurable screenshot timeout and zscale instead of software Vulkan ([c7de421](https://github.com/TehMaat/ittup/commit/c7de42160bfaaf4f31b3fa3d2567d5f0b99dac2b))
* configurable screenshot timeout and zscale instead of software Vulkan ([1ab2ba4](https://github.com/TehMaat/ittup/commit/1ab2ba4bc2c33a62220393311691bd7397d80a79))

## [1.10.1](https://github.com/TehMaat/ittup/compare/1.10.0...1.10.1) (2026-10-16)


### Bug Fixes

* duplicate check shows the content size in its own unit, titles aligned ([d1d8433](https://github.com/TehMaat/ittup/commit/d1d8433c5a8bf33d0be0e73e75b7690a76dcb3c8))
* duplicate check shows the content size in its own unit, titles aligned ([0ffac25](https://github.com/TehMaat/ittup/commit/0ffac25c4428f4ede5844ef4d8b21a0519ae378b)), closes [#78](https://github.com/TehMaat/ittup/issues/78)
* require ffprobe 5.1 for the corrupted files check ([0301cd5](https://github.com/TehMaat/ittup/commit/0301cd5369a07dbf71c9e0a4fa28a693377a60ad))
* require ffprobe 5.1 for the corrupted files check ([c7a57ef](https://github.com/TehMaat/ittup/commit/c7a57ef7b28a46bbf13ab432309bde7792b0976f)), closes [#79](https://github.com/TehMaat/ittup/issues/79)

## [1.10.0](https://github.com/TehMaat/ittup/compare/1.9.0...1.10.0) (2026-10-16)


### Features

* interlaced resolutions 1080i, 576i and 480i from the MediaInfo scan type ([aed3844](https://github.com/TehMaat/ittup/commit/aed3844d29a633e28d72c4506414af1359da596e))
* interlaced resolutions 1080i, 576i and 480i from the MediaInfo scan type ([15faf6a](https://github.com/TehMaat/ittup/commit/15faf6a6a4e38d4df84529d61920261121664675))

## [1.9.0](https://github.com/TehMaat/ittup/compare/1.8.1...1.9.0) (2026-10-16)


### Features

* show when a newer version is on PyPI at startup ([8f69256](https://github.com/TehMaat/ittup/commit/8f69256d5f38a01d0899d05bd4966c5a52252025))

## [1.8.1](https://github.com/TehMaat/ittup/compare/1.8.0...1.8.1) (2026-10-16)


### Bug Fixes

* read the resolution from the width and the height, not from the width only ([fcd01cd](https://github.com/TehMaat/ittup/commit/fcd01cdde81e6ff4b4b0f88f9a8a67159686f370))
* read the resolution from the width and the height, not from the width only ([34ed272](https://github.com/TehMaat/ittup/commit/34ed272e4855b9bbf824906af880e3d081321972)), closes [#84](https://github.com/TehMaat/ittup/issues/84)
* rebuild the config file at every upgrade with the user's values and the defaults for the new attributes ([9d55c1f](https://github.com/TehMaat/ittup/commit/9d55c1fd3fcf6553bff4bd5cb9d507cdbd36ee6f))
* rebuild the config file at every upgrade with the user's values and the defaults for the new attributes ([18e2d37](https://github.com/TehMaat/ittup/commit/18e2d37a8ecf5ea7ea81f931ce8acb9f4cddf4ce))

## [1.8.0](https://github.com/TehMaat/ittup/compare/1.7.0...1.8.0) (2026-10-16)


### Features

* configurable range for the corrupted file check and option to ignore Dolby Vision RPU errors ([1cc140a](https://github.com/TehMaat/ittup/commit/1cc140a30f75f4d055daeb31ad9c03c296b5b7f9))
* configurable range for the corrupted file check and option to ignore Dolby Vision RPU errors ([51dd6b0](https://github.com/TehMaat/ittup/commit/51dd6b024afe9fc28a0d0d74d4deac4d5efcf4c8))

## [1.7.0](https://github.com/TehMaat/ittup/compare/1.6.1...1.7.0) (2026-10-16)


### Features

* accept a hostname, a FQDN or a reverse proxy URL in QBIT_HOST ([3c934b8](https://github.com/TehMaat/ittup/commit/3c934b828ebf087f2def2238dc0d557da515ce7d))
* accept a hostname, a FQDN or a reverse proxy URL in QBIT_HOST ([a05aaf9](https://github.com/TehMaat/ittup/commit/a05aaf9459051df490059b07149b79b5c5e71ff4)), closes [#77](https://github.com/TehMaat/ittup/issues/77)


### Bug Fixes

* move the discarded watcher entries to the quarantine folder ([1dcc276](https://github.com/TehMaat/ittup/commit/1dcc2760ff15a8e1504c64feb593b4944cc55d15))
* move the discarded watcher entries to the quarantine folder ([0abef53](https://github.com/TehMaat/ittup/commit/0abef5345f6e64b7194f8e6e0a3a6cd81a461f95)), closes [#75](https://github.com/TehMaat/ittup/issues/75)

## [1.6.1](https://github.com/TehMaat/ittup/compare/1.6.0...1.6.1) (2026-10-15)


### Bug Fixes

* rename the DbOnline search cache to stop clashing with MyHttp.cache ([670e4a0](https://github.com/TehMaat/ittup/commit/670e4a06eb9b181408d2251698acaece8427d7ac))

## [1.6.0](https://github.com/TehMaat/ittup/compare/1.5.2...1.6.0) (2026-10-15)


### Features

* cache the TMDB, TVDB and IGDB lookups on disk with CACHE_DBONLINE ([#43](https://github.com/TehMaat/ittup/issues/43)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))
* check the original names before RENAME_FILES renames them ([#53](https://github.com/TehMaat/ittup/issues/53)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))
* persistent watcher queue with retries, and a quarantine for the failed uploads ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64)), closes [#46](https://github.com/TehMaat/ittup/issues/46) [#51](https://github.com/TehMaat/ittup/issues/51)
* read the source from MediaInfo when the file name has none ([#63](https://github.com/TehMaat/ittup/issues/63)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))
* write the 1.0 channels of mono audio tracks in the title ([#60](https://github.com/TehMaat/ittup/issues/60)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))


### Bug Fixes

* find duplicates by TMDB ID and skip the ones with another resolution ([#45](https://github.com/TehMaat/ittup/issues/45)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))
* read the source in the title when it is next to underscores or brackets ([#58](https://github.com/TehMaat/ittup/issues/58)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))
* send -int for every upload and warn when the tracker ignores -int or the freeleech ([#52](https://github.com/TehMaat/ittup/issues/52)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))


### Documentation

* install and upgrade ITTup from PyPI ([#54](https://github.com/TehMaat/ittup/issues/54)) ([dc8a0cc](https://github.com/TehMaat/ittup/commit/dc8a0cc95327554d2cbab787545722eee7804e64))

## [1.5.2](https://github.com/TehMaat/ittup/compare/1.5.1...1.5.2) (2026-10-15)


### Documentation

* list the new features in the README, the home page, the config folder and the FAQ ([f6abe1b](https://github.com/TehMaat/ittup/commit/f6abe1b7ff816613f0ceb352bd0455938dc26436))
* list the new features in the README, the home page, the config folder and the FAQ ([be8c568](https://github.com/TehMaat/ittup/commit/be8c5680bbaf3d132c8664fffee1f2592210490b))

## [1.5.1](https://github.com/TehMaat/ittup/compare/1.5.0...1.5.1) (2026-10-15)


### Bug Fixes

* tone map Dolby Vision screenshots with libplacebo ([4005484](https://github.com/TehMaat/ittup/commit/4005484cf84dd4966ca2bcec0fb1af0fdb1cf876))
* tone map Dolby Vision screenshots with libplacebo ([a127f48](https://github.com/TehMaat/ittup/commit/a127f489962aaa91cd192a0f2da5d769e0c5ee49))

## [1.5.0](https://github.com/TehMaat/ittup/compare/1.4.0...1.5.0) (2026-10-15)


### Features

* add QBIT_ENABLED option to turn qBittorrent off ([fc57607](https://github.com/TehMaat/ittup/commit/fc5760700dd5496df8284b08258864bc5c088146))
* add QBIT_ENABLED option to turn qBittorrent off ([a322306](https://github.com/TehMaat/ittup/commit/a322306e16bc3c0557a61405b93589c80d5a8537))
* check every content for duplicates before starting the uploads ([98e0b45](https://github.com/TehMaat/ittup/commit/98e0b458101aff0f4cdc0d43d3cdbdae27f2d01c))
* extract and upload the screenshots concurrently ([c40c9a6](https://github.com/TehMaat/ittup/commit/c40c9a6a89039d2e3fd06c44403f6c3f79e08cbd))
* extract and upload the screenshots concurrently ([c4a8e7c](https://github.com/TehMaat/ittup/commit/c4a8e7cfbfd536e44c86cb193a97a2c88d54d356)), closes [#49](https://github.com/TehMaat/ittup/issues/49)
* skip corrupted video files, checked with ffprobe ([e664d49](https://github.com/TehMaat/ittup/commit/e664d49806cf668fd3dc7baa6bf4eef58248f7f9))
* tone map HDR screenshots and skip dark frames ([dc8867c](https://github.com/TehMaat/ittup/commit/dc8867c991c8890d392d26eafd175fc1dcedfc47))


### Bug Fixes

* run ffmpeg and ffprobe without stdin so the terminal keeps working ([88c2597](https://github.com/TehMaat/ittup/commit/88c259710ff168d637d5bc51e7db99571da03b74))
* show --help without loading the config file ([65ab3fe](https://github.com/TehMaat/ittup/commit/65ab3fed948b7f6f4d87b1e298695be7eb98c938))
* show --help without loading the config file ([afd66d2](https://github.com/TehMaat/ittup/commit/afd66d24bc87d59598c4f931a5d3c1896000c613))
* skip image hosts without an API key ([f6d3f77](https://github.com/TehMaat/ittup/commit/f6d3f775bdc1cb9bd79e084117279132f2add2cb))

## [1.4.0](https://github.com/TehMaat/ittup/compare/1.3.0...1.4.0) (2026-10-14)


### Features

* add RENAME_FILES to rename the original files as the tracker title ([968cbfe](https://github.com/TehMaat/ittup/commit/968cbfeff442ab8399bca7324b6c2a0e62b64d45)), closes [#38](https://github.com/TehMaat/ittup/issues/38)
* add the -fl25, -fl50, -fl75 and -fl100 freeleech upload flags ([7f90807](https://github.com/TehMaat/ittup/commit/7f908073c85f37556d3dafa067a667098db23131)), closes [#42](https://github.com/TehMaat/ittup/issues/42)
* Italian TMDB titles, freeleech flags, file renaming and title/type fixes ([1915578](https://github.com/TehMaat/ittup/commit/1915578a45af746d468da7452eaa7552cb3df125))
* print the generated display name on a single line ([6ef5001](https://github.com/TehMaat/ittup/commit/6ef50018c591d0dc246b9c34436699d0198ac138)), closes [#37](https://github.com/TehMaat/ittup/issues/37)
* upload the -scan and -watcher contents in alphanumeric order ([66a9392](https://github.com/TehMaat/ittup/commit/66a93929c703a3cb4e9dd2f491f55cce5fe3a56c)), closes [#33](https://github.com/TehMaat/ittup/issues/33)
* write NFRip and the other platform rips as the platform plus WEBRip ([325e92f](https://github.com/TehMaat/ittup/commit/325e92f7fa141063c8e90c21157dd00bef03ef06)), closes [#34](https://github.com/TehMaat/ittup/issues/34)
* write the Italian title from TMDB in the torrent name ([e300216](https://github.com/TehMaat/ittup/commit/e30021690e15a9f59ca0c3a0b3bdd2609f0b1b8b)), closes [#31](https://github.com/TehMaat/ittup/issues/31)


### Bug Fixes

* find the TMDB ID of the titles with brackets and of more ID formats ([c52b1ce](https://github.com/TehMaat/ittup/commit/c52b1ce78f5ce6ba27f8ecea3fe94109a1fa6e58)), closes [#35](https://github.com/TehMaat/ittup/issues/35)
* keep the special characters of the title written in the name ([6e9eaee](https://github.com/TehMaat/ittup/commit/6e9eaee4cb24cc04fb4961d39cf4e51e802eceaa)), closes [#40](https://github.com/TehMaat/ittup/issues/40)
* pick the tracker type from the source written in the release name ([f8e77ba](https://github.com/TehMaat/ittup/commit/f8e77ba624c104e903c8afdd6c115a172c86e5a6)), closes [#36](https://github.com/TehMaat/ittup/issues/36)
* read the episode packs written as Sxx Exx-xx ([593be56](https://github.com/TehMaat/ittup/commit/593be56f9183523e8ff3cf12cbc6ce9d350107eb)), closes [#32](https://github.com/TehMaat/ittup/issues/32)
* read the lower case season packs and not DTS5.1 as a season ([0cb3b01](https://github.com/TehMaat/ittup/commit/0cb3b01f0ead36ad2dbbc2ba0596167ab50eb96a)), closes [#32](https://github.com/TehMaat/ittup/issues/32)
* rename the files with characters refused by the tracker before the upload ([e6a963b](https://github.com/TehMaat/ittup/commit/e6a963b0166b9531f0110f6a1f04ef4d62f10374)), closes [#41](https://github.com/TehMaat/ittup/issues/41)


### Documentation

* install with pipx on Linux ([a3fdeab](https://github.com/TehMaat/ittup/commit/a3fdeab10e707231413d3fb95970cefa3fe36f4f))
* install with pipx on Linux ([a415c36](https://github.com/TehMaat/ittup/commit/a415c364031ae088b70df76eda15c2ce770e9632))

## [1.3.0](https://github.com/TehMaat/ittup/compare/1.2.3...1.3.0) (2026-10-12)


### Features

* keep only the two best ITA/ENG audio codecs in the title ([6d77b9b](https://github.com/TehMaat/ittup/commit/6d77b9b659d3d5f49f368a5a28d72b74fa021f18))
* write only the ITA and original language audio codecs in the title ([cd9e0bd](https://github.com/TehMaat/ittup/commit/cd9e0bdf20cd59d0e274d42347ed9ea1924b9e80))
* write the best ITA and the best ENG audio codec in the title ([b8b5f06](https://github.com/TehMaat/ittup/commit/b8b5f06cdab43f31b5c8956c6ce78ac67a264fc2))
* write the ITA and original language audio codecs, other languages only as flags ([ac2a71f](https://github.com/TehMaat/ittup/commit/ac2a71f81db8c958e70870bddf3cc53c0bd7188a))

## [1.2.3](https://github.com/TehMaat/ittup/compare/1.2.2...1.2.3) (2026-10-12)


### Bug Fixes

* check for duplicates before creating the torrent file ([cc42a5c](https://github.com/TehMaat/ittup/commit/cc42a5cb27f18cd0cac3c0b99d0b141df1fb113c))
* check for duplicates before creating the torrent file ([81421aa](https://github.com/TehMaat/ittup/commit/81421aa976d284a1a530877bfe498792cf14d5bb))
* stop the watcher from uploading each file twice and crashing on Python 3.14 ([7a3951c](https://github.com/TehMaat/ittup/commit/7a3951cf06117b978af266b68fe14ce7b6af0482))
* stop the watcher from uploading each file twice and crashing on Python 3.14 ([5624470](https://github.com/TehMaat/ittup/commit/5624470f19de375010de0bc4db9889ae2f44e0aa))

## [1.2.2](https://github.com/TehMaat/ittup/compare/1.2.1...1.2.2) (2026-10-12)


### Bug Fixes

* remove leftover separator line from MY_TEXT_H in the default config ([315822c](https://github.com/TehMaat/ittup/commit/315822c76371904fb6d4fd88c24707d42ec31fa8))
* remove leftover separator line from MY_TEXT_H in the default config ([66f67ac](https://github.com/TehMaat/ittup/commit/66f67ac7664eea9b9e8b44305a4d7b0fa75de7ca))
* write the video codec from the release type in the title ([25d455d](https://github.com/TehMaat/ittup/commit/25d455df41601132675fceebbab3503cb73da288))
* write the video codec from the release type in the title ([a1b9fc1](https://github.com/TehMaat/ittup/commit/a1b9fc13af405c2c3caaf2c8af7ca967dbff274e))

## [1.2.1](https://github.com/TehMaat/ittup/compare/1.2.0...1.2.1) (2026-10-12)


### Bug Fixes

* repair broken merge of the immediate-seeding change ([bb1ef2d](https://github.com/TehMaat/ittup/commit/bb1ef2dd02339703b4adeaa55be61e85e0e43970))

## [1.2.0](https://github.com/TehMaat/ittup/compare/1.1.0...1.2.0) (2026-10-12)


### Features

* send each torrent to the client right after its upload ([c93ad5c](https://github.com/TehMaat/ittup/commit/c93ad5c54da7257c34e464d0d61c6e9441463ed6))
* send each torrent to the client right after its upload ([57003eb](https://github.com/TehMaat/ittup/commit/57003eb49cb5d2f389d30aacefdd15508d5f771e))
* send each torrent to the client right after its upload in scan and watcher ([3f14056](https://github.com/TehMaat/ittup/commit/3f14056f6c77ce255db3a9c635313aa3b54e3421))
* send each torrent to the client right after its upload in scan and watcher ([375ac1f](https://github.com/TehMaat/ittup/commit/375ac1f83e6fac980a3e044bf4ca575d4bd875f5))
* skip files that hang or crash in the watcher and keep going ([a89c183](https://github.com/TehMaat/ittup/commit/a89c183247bb1ceb6211e29e774c7a97b6b5d778))
* skip files that hang or crash in the watcher and keep going ([129e16a](https://github.com/TehMaat/ittup/commit/129e16ad99abe53f1a708c3762723e8d30e1f702))


### Bug Fixes

* install on ultra.cc with uv instead of compiling sqlite3 by hand ([48aaf1d](https://github.com/TehMaat/ittup/commit/48aaf1d8657db4f583a01efd998fe5b568cc5ae9))
* install on ultra.cc with uv instead of compiling sqlite3 by hand ([36b2221](https://github.com/TehMaat/ittup/commit/36b222141baffd7678ef5bac8f1231d61446feb8))
* stop the watcher countdown from writing one log line per second ([16c51d6](https://github.com/TehMaat/ittup/commit/16c51d671dc4f7e102f564c6ac00d110ab06e8f6))
* stop the watcher countdown from writing one log line per second ([b05f2d2](https://github.com/TehMaat/ittup/commit/b05f2d2f16ec6079c76ade5a7fc8288fe83cc59e))
* use the IMDb ID when looking up and uploading media ([2e6d244](https://github.com/TehMaat/ittup/commit/2e6d2445331a244cd7b441013c33b4d552fdffc6))
* use the IMDb ID when looking up and uploading media ([cddaf91](https://github.com/TehMaat/ittup/commit/cddaf91c4f2ceb10d464dfe87214af9789529645))
