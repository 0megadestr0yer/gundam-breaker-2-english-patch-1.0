# Gundam Breaker 2 English Patch (PS3, BLAS50770, update 1.03)

A fan translation patch for the Asian PS3 release of **Gundam Breaker 2** (BLAS50770) with official update **1.03**. Made for RPCS3, also works on a real PS3 with custom firmware or HEN.

**This repository contains no game files.** It holds only difference patches (xdelta), an RPCS3 patch file and scripts. You need your own legally dumped copy of the game and the official 1.03 update. Do not ask for ISOs or game files.

![UI before and after](docs/ui_before_after_1.png)

## What is translated

- Menus, system messages, shop, hangar, part/weapon/kit names, part info, stats, abilities, EX actions, option parts, materials, medals, emblems
- Missions: titles, briefings, objectives
- Story, cutscene dialogue, battle chatter, radio chat, loading tips
- English subtitles in the 16 story movies (plus the advertise movie)
- 110 picture labels redrawn in English (stat labels, READY button, hangar Set Up menu, paint tabs, options, controller diagrams, mission banners)
- Optional RPCS3 patch: English startup prompt

**Not translated yet:** tutorial help pages.

Text comes from the English Gundam Breaker 3 (Vita) script where the lines match, and from hand translation of GB2's Japanese text everywhere else.

## What you need

| | |
|---|---|
| Game | Gundam Breaker 2, Asia, **BLAS50770**, decrypted disc dump (a folder with `PS3_GAME` inside, or an ISO you extract to a folder) |
| Update | Official update **1.03**, installed in RPCS3 (`dev_hdd0/game/BLAS50770`) |
| Disk space | about 2.5 GB for the patched files, or about 8 GB with the merged game folder option |

Other versions (Japan BLJS10286, etc.) are **not** supported. The patcher checks every file before touching it and tells you if a file is not the right one.

## Step 1: Make the English files

Download this repository (green **Code** button > **Download ZIP**) and unzip it.

**Windows:** double-click `patch.bat`. A File Explorer folder picker opens twice. Select these two folders (if you cancel, you can paste the path instead):

- **GAME folder**: the folder that contains `PS3_GAME` (RPCS3: right-click the game > Open Game Folder)
- **UPDATE folder**: `<RPCS3 folder>\dev_hdd0\game\BLAS50770` (RPCS3: right-click the game > Open Install Folder)

**Linux / Steam Deck / macOS:**

```sh
./patch.sh "<game folder>" "<update folder>"            # English files only
./patch.sh "<game folder>" "<update folder>" --merged   # plus a complete ready-to-play game folder
```

macOS needs xdelta3 first: `brew install xdelta`.

The patcher only reads your files. It writes everything into `GB2_English_Output`:

```
GB2_English_Output/
  GAME/PS3_GAME/USRDIR/masterPS3/GxArchivedFile000.dat
  GAME/PS3_GAME/USRDIR/finalizedPS3/GP/movie/*.usm      (17 movies)
  UPDATE_BLAS50770/USRDIR/GxArchivedFile004.dat
  UPDATE_BLAS50770/USRDIR/GxArchivedFile005.dat
  Gundam Breaker 2 [BLAS50770] English v1.03/          (only with the merged option)
```

## Step 2: Install

Pick **A** (simplest) or **B**.

### A. Merged game folder (no update needed)

The merged option builds a full game folder with update 1.03 and the English files already inside (official 1.03 EBOOT, version set to 01.03).

1. In RPCS3, **File > Add Games** and pick `Gundam Breaker 2 [BLAS50770] English v1.03`.
2. Make sure RPCS3 doesn't load the Chinese update or an old install over it: rename `dev_hdd0/game/BLAS50770` and `dev_hdd0/game/BLJS10286` if they exist (e.g. add `_off`). Your save data is kept.
3. Optional: turn the folder into an ISO with a PS3 ISO tool such as makeps3iso, for RPCS3 or a CFW/HEN PS3 (webMAN/multiMAN). Don't have the official 1.03 update installed on that PS3.

### B. Copy into your existing install

Close RPCS3 and **back up every file you replace**.

1. `GAME/PS3_GAME/...` files go into your game folder at the same paths (`PS3_GAME/USRDIR/masterPS3/` and `PS3_GAME/USRDIR/finalizedPS3/GP/movie/`).
2. `UPDATE_BLAS50770/USRDIR/` files go into `dev_hdd0/game/BLAS50770/USRDIR/`.
3. **Important:** the game copies its data to `dev_hdd0/game/BLJS10286/USRDIR/` on first boot and plays from that copy (it says BLJS10286 even for BLAS50770). If that folder exists, also copy:
   - `GxArchivedFile000.dat` into `dev_hdd0/game/BLJS10286/USRDIR/`
   - the `.usm` movies into `dev_hdd0/game/BLJS10286/USRDIR/GP/movie/`

   Skip this and menus, pictures and movies stay Chinese.

### English startup prompt (RPCS3, optional)

At boot the game asks which Chinese text style to use. Without this patch just press **Square**. For an English prompt:

1. Copy `rpcs3/imported_patch.yml` into `<RPCS3 folder>/patches/` (if that file already exists, paste this entry into it instead of overwriting).
2. RPCS3 > **Manage > Game Patches** > Gundam Breaker 2 > tick **English startup prompt**.

It only applies to the unmodified 1.03 EBOOT (`PPU-2eca05b2a2373cd7d53454ecce75b24d6e3a9f46` in RPCS3.log).

At the prompt press **Square** ("This is English").

## Troubleshooting

- **"WRONG FILE"**: that file isn't the original BLAS50770 / 1.03 file. Re-dump the game or reinstall the update .pkg. Already-patched English files are detected and accepted.
- **Some text is English but menus/movies are Chinese**: RPCS3 is reading a different copy (see Step 2B.3, or check the game's path in RPCS3).
- **"Game version differs / please update"**: the game isn't running 1.03. Restore the official update EBOOT.BIN.
- **White boxes instead of text**: files from different patch versions are mixed. Re-run the patcher and copy all of them.

## Checking the files

`manifest.txt` lists the SHA-1 and size of every original file and every patched result.

## Sharing

You're welcome to share this patch. Repost it, mirror it, link it on forums or Discord, include it in guides or videos, or build on it for your own translation fixes. A credit or a link back here is appreciated but not required. Please share only the patch itself, never the game files or ISOs.

## Notes

- This is version 1.0. Tutorial help pages are still in Chinese. Fixes and better translations may come in later versions.
- Translation quality varies: lines taken from Gundam Breaker 3 are official English, the rest is a fan translation. If a line reads oddly, open an issue with a screenshot.
- Tested on RPCS3. A real PS3 (CFW/HEN) should work the same way with the merged folder or an ISO made from it, but it has had less testing.
- Bug reports are welcome: open an issue, say which install option you used (A or B), and attach `RPCS3.log` if the game crashes.

## Credits

- **Tyrese**: project lead, translation, testing
- Translation reference: the English script of Gundam Breaker 3 Break Edition (Vita)
- [xdelta3](https://github.com/jmacd/xdelta) by Joshua MacDonald (GPL v2, see `tools/xdelta3-LICENSE.txt`, source at the link)
- [RPCS3](https://rpcs3.net) team

`source/` has the scripts used to build the patch (text table rewriting, texture redrawing, movie subtitles, EBOOT patch).

## Legal

This is an unofficial, non-commercial fan project and is not affiliated with Bandai Namco, Sunrise, or Sony. Gundam Breaker and all related names are trademarks of their owners. This repository distributes no copyrighted game data. Buy and dump your own copy.
