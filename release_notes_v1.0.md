# Gundam Breaker 2 – English Patch

**PS3 | BLAS50770 | Update 1.03 | Version 1.0**

A fan-made English translation for the Asian PS3 release of **Gundam Breaker 2**.

Designed for RPCS3, but also compatible with real PS3 consoles running CFW or HEN.

**This repository does not contain any game files.** It only contains the English translation patches, scripts, and optional RPCS3 patch. You must provide your own legally dumped copy of the game and the official 1.03 update.

## Table of Contents

1. [Screenshots](#user-content-screenshots)
2. [What's Translated](#user-content-translated)
3. [What You'll Need](#user-content-requirements)
4. [Step 1 – Download the Patch](#user-content-step1)
5. [Step 2 – Generate the English Files](#user-content-step2)
6. [Step 3 – Install the Translation](#user-content-step3)
   - [Option A – Merged Game Folder (Recommended)](#user-content-option-a)
   - [Option B – Existing Installation](#user-content-option-b)
7. [Optional – English Startup Prompt](#user-content-startup-prompt)
8. [Troubleshooting](#user-content-troubleshooting)
9. [Checking the Files](#user-content-checking)
10. [Sharing and Redistribution](#user-content-sharing)
11. [Notes](#user-content-notes)
12. [Credits](#user-content-credits)
13. [Legal](#user-content-legal)

---

<a name="screenshots"></a>

## Screenshots

| | |
|:---:|:---:|
| ![Assemble menu: head part stats](https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/screenshots/assemble_head.png) | ![Hangar shop](https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/screenshots/shop.png) |
| **Assemble:** part stats and labels | **Shop:** kit names and info |
| ![Assemble menu: weapon effects](https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/screenshots/assemble_weapon.png) | ![Battle with English HUD and subtitles](https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/screenshots/battle.png) |
| **Assemble:** weapon effects | **Battle:** HUD, objectives and dialogue |

<p align="center"><img src="https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/screenshots/startup_prompt.png" alt="English startup prompt" width="60%"><br><b>Optional English startup prompt</b> (RPCS3 patch)</p>

### Picture labels, before and after

![UI before and after](https://raw.githubusercontent.com/0megadestr0yer/gundam-breaker-2-english-patch-1.0/main/docs/ui_before_after_1.png)

---

<a name="translated"></a>

## What's Translated?

The patch translates most of the game's content, including:

- **Menus and UI:** Menus, system messages, shop, hangar, and options.
- **Parts and Equipment:** Part names, weapon names, kit names, descriptions, stats, abilities, EX actions, and option parts.
- **Items:** Materials, medals, and emblems.
- **Missions:** Mission titles, briefings, and objectives.
- **Story:** Story dialogue, cutscenes, battle chatter, and radio conversations.
- **Movies:** English subtitles for all 16 story movies, plus the advertisement movie.
- **Graphics:** 110 redrawn English labels, including stat labels, READY buttons, hangar menus, paint tabs, controller diagrams, and mission banners.

**Not translated yet:**
- Tutorial help pages.

### Translation Sources

Where possible, text is taken from the official English script of Gundam Breaker 3 Break Edition (Vita).

Text that doesn't have a matching English equivalent is translated manually from Gundam Breaker 2's Japanese text.

---

<a name="requirements"></a>

## What You'll Need

Before starting, make sure you have the following:

| Requirement | Details |
|---|---|
| Game | Gundam Breaker 2 (Asia) – **BLAS50770** |
| Game format | Decrypted PS3 disc dump (folder containing `PS3_GAME`, or an ISO extracted into a folder) |
| Update | Official update **1.03** |
| Emulator | RPCS3 (or a real PS3 with CFW/HEN) |
| Disk space | ~3.5 GB for patched files, or ~9 GB with the merged game folder |

### Important Compatibility Information

- Only the Asian release **BLAS50770** is supported.
- Japanese release **BLJS10286** and other versions are NOT supported.
- You must have the official 1.03 update installed.
- The patcher checks your original files before modifying anything. Incorrect files will be rejected.

### Getting Update 1.03

Install your official 1.03 update `.pkg` in RPCS3 with **File → Install Packages/Raps/Edats**. The game list should then show version 01.03.

---

<a name="step1"></a>

## Step 1 – Download the Patch

1. Scroll down to **Assets** at the bottom of this release.
2. Download `GB2_English_Patch_v1.0.zip`.
3. Extract the downloaded ZIP somewhere convenient.

You should now have the patch scripts and supporting files in a folder.

---

<a name="step2"></a>

## Step 2 – Generate the English Files

The patcher creates the English files using your own game dump and update.

**It does not modify your original game files.** Everything is written to a separate output folder called `GB2_English_Output`.

### Windows

1. Open the extracted patch folder.
2. Double-click `patch.bat`.
3. A File Explorer window opens. Select your game folder.
4. A second window opens. Select your update folder.

   If you close a window by accident, press **Enter** to open it again, or paste the folder path. If you pick the wrong folder, the patcher tells you and asks again.

5. When asked to build a complete ready-to-play game folder, type **Y** if you want Option A (recommended), or **N** for Option B.
6. Wait for the patcher to finish.

**Where to find your folders:**

| Prompt | Folder to select |
|---|---|
| GAME folder | The folder containing `PS3_GAME` |
| UPDATE folder | `dev_hdd0/game/BLAS50770` |

In RPCS3:

- To find your game folder, right-click Gundam Breaker 2 → **Open Game Folder**.
- To find your update folder, right-click Gundam Breaker 2 → **Open Install Folder**.

### Linux / Steam Deck / macOS

Open a terminal in the extracted patch folder.

For English files only:

```bash
./patch.sh "<game folder>" "<update folder>"
```

For a complete ready-to-play game folder:

```bash
./patch.sh "<game folder>" "<update folder>" --merged
```

**macOS users:** Install xdelta3 first:

```bash
brew install xdelta
```

### Where Are the Patched Files?

Once the patcher finishes, you'll find:

```text
GB2_English_Output/
│
├── GAME/
│   └── PS3_GAME/
│       └── USRDIR/
│           ├── masterPS3/
│           │   └── GxArchivedFile000.dat
│           │
│           └── finalizedPS3/
│               └── GP/movie/
│                   └── *.usm (17 movies)
│
├── UPDATE_BLAS50770/
│   └── USRDIR/
│       ├── GxArchivedFile004.dat
│       └── GxArchivedFile005.dat
│
└── Gundam Breaker 2 [BLAS50770] English v1.03/
    (only with the merged option: Y on Windows, --merged on Linux/macOS)
```

**You're now ready to install the translation!**

---

<a name="step3"></a>

## Step 3 – Install the Translation

There are two ways to install the English patch.

**Choose ONE of the following methods:**

- **Option A – Merged Game Folder:** Recommended. Creates a complete game folder with the official 1.03 update and English files already applied.
- **Option B – Existing Installation:** Manually copies the English files into your existing RPCS3 installation.

If you're unsure, use **Option A**.

<a name="option-a"></a>

### Option A – Use the Ready-to-Play Game Folder (Recommended)

This method uses the merged folder generated earlier (answering **Y** on Windows, or `--merged` on Linux/macOS).

The merged folder already contains:

- The original game files.
- Official update 1.03.
- English translation files.
- The official 1.03 EBOOT.
- The correct game version information.

#### Installation

1. Open RPCS3.
2. Select **File → Add Games**.
3. Navigate to `GB2_English_Output`.
4. Select the folder:

   `Gundam Breaker 2 [BLAS50770] English v1.03`

5. Add the game to RPCS3.

#### Important: Prevent RPCS3 from Loading an Older Installation

If you already have another installation of Gundam Breaker 2, RPCS3 may load its files instead of the merged version.

To prevent this:

1. Navigate to your RPCS3 installation folder.
2. Open `dev_hdd0/game/`.
3. Look for these folders:
   - `BLAS50770`
   - `BLJS10286`
4. If either exists, rename it by adding `_off` to the folder name.

For example:

`BLAS50770` → `BLAS50770_off`

Your save data is preserved.

#### Optional: Real PS3 Installation

You can also convert the merged folder into an ISO using a PS3 ISO tool such as makeps3iso.

The resulting ISO can be used on:

- RPCS3.
- Real PS3 consoles running CFW/HEN through tools such as webMAN or multiMAN.

**Important:** Do not have the official 1.03 update separately installed on your PS3 when using the merged ISO.

---

<a name="option-b"></a>

### Option B – Patch Your Existing Installation

Use this method if you want to keep your existing RPCS3 installation.

**Before starting:**

- Close RPCS3 completely.
- Back up every file you're about to replace.

Open `GB2_English_Output`.

You'll need to copy the generated files into two locations.

#### Part 1 – Copy the GAME Files

1. Open:

   `GB2_English_Output/GAME/`

2. Copy the contents into your original game folder.
3. Allow the files to overwrite their existing counterparts.

The files should end up in these locations:

```text
Your Game Folder/
└── PS3_GAME/
    └── USRDIR/
        ├── masterPS3/
        │   └── GxArchivedFile000.dat
        │
        └── finalizedPS3/
            └── GP/movie/
                └── *.usm
```

#### Part 2 – Copy the UPDATE Files

1. Open:

   `GB2_English_Output/UPDATE_BLAS50770/USRDIR/`

2. Copy its contents.
3. Navigate to your RPCS3 installation:

   `dev_hdd0/game/BLAS50770/USRDIR/`

4. Paste the files and allow them to overwrite the existing ones.

#### Part 3 – Important: Copy the Runtime Data

**Do not skip this step!**

Gundam Breaker 2 copies its game data into another folder on its first boot.

Even though you're using the Asian release (BLAS50770), the game uses a folder named:

`dev_hdd0/game/BLJS10286/USRDIR/`

If this folder already exists, you must also copy the English files there.

**Copy the following:**

| Source | Destination |
|---|---|
| `GxArchivedFile000.dat` | `dev_hdd0/game/BLJS10286/USRDIR/` |
| All `.usm` movies | `dev_hdd0/game/BLJS10286/USRDIR/GP/movie/` |

**Why is this necessary?**

The game reads its runtime data from this second folder. If you skip this step, you may still see Chinese menus, pictures, and movies even though you copied the English files correctly.

Once you've copied everything, your existing installation should be patched.

---

<a name="startup-prompt"></a>

## Optional – English Startup Prompt (RPCS3 Only)

When launching the game, you'll normally see a prompt asking which Chinese text style to use.

Without this optional patch, simply press **Square** to select English.

If you'd rather have an English startup prompt, follow these instructions.

1. Open the repository's `rpcs3` folder.
2. Copy `imported_patch.yml`.
3. Paste it into:

   `<RPCS3 folder>/patches/`

   If `imported_patch.yml` already exists, add the new entry to the existing file instead of overwriting it.

4. Open RPCS3.
5. Navigate to **Manage → Game Patches**.
6. Find Gundam Breaker 2.
7. Enable **English startup prompt**.

**Important:** This patch only works with the unmodified official 1.03 EBOOT.

The expected EBOOT hash is:

`PPU-2eca05b2a2373cd7d53454ecce75b24d6e3a9f46`

You can check this in `RPCS3.log`.

At the startup prompt, press **Square** (This is English).

---

<a name="troubleshooting"></a>

## Troubleshooting

| Problem | Solution |
|---|---|
| `WRONG FILE` | Your file doesn't match the original BLAS50770 / 1.03 version. Re-dump your game or reinstall the official update PKG. Already-patched English files are detected and accepted. |
| Some text is English, but menus and movies are Chinese | RPCS3 may be loading a different copy. Check Step 3, Option B, Part 3, and verify the game path. |
| Game version differs / Please update | The game isn't running update 1.03. Restore the official update's EBOOT.BIN. |
| White boxes appear instead of text | Files from different patch versions may be mixed. Run the patcher again and copy all generated files. |

### Still Having Problems?

Open a GitHub issue and include:

- Which installation method you used (A or B).
- A description of the problem.
- A screenshot if applicable.
- `RPCS3.log` if the game crashes.

Bug reports and translation feedback are welcome!

---

<a name="checking"></a>

## Checking the Files

The repository includes `manifest.txt`.

It contains the SHA-1 hashes and file sizes of:

- Original game files.
- Patched English files.

This lets you verify that the files match the expected versions.

---

<a name="sharing"></a>

## Sharing and Redistribution

You're welcome to share this patch!

You may:

- Repost or mirror the patch.
- Share it on forums, Discord, or other communities.
- Include it in guides and videos.
- Build upon it with your own translation fixes.

Credit or a link back to this repository is appreciated, but not required.

**Please only distribute the patch itself. Never share the original game files or ISOs.**

---

<a name="notes"></a>

## Notes

- This is version 1.0.
- Tutorial help pages are still in Chinese.
- Translation quality varies. Some lines use the official Gundam Breaker 3 English script, while others are fan-translated.
- If you find an awkward or incorrect translation, please open an issue with a screenshot.
- The patch has been tested on RPCS3.
- Real PS3 compatibility (CFW/HEN) is expected to work through the merged folder or an ISO, but has received less testing.

---

<a name="credits"></a>

## Credits

- **0megadestr0yer** – Project lead, direction, translation review, in-game testing, and screenshots.
- **Claude** (Anthropic's AI, via Claude Code) – A major part of the work, done together with 0megadestr0yer: reverse engineering of the game's archive, text table, texture and EBOOT formats; matching the Gundam Breaker 3 English script and hand-translating the rest of GB2's Japanese text; redrawing the 110 picture labels; English movie subtitles; the startup prompt patch; and the xdelta patcher and packaging.
- **Translation reference:** Gundam Breaker 3 Break Edition (Vita) English script.
- **[xdelta3](https://github.com/jmacd/xdelta)** – Joshua MacDonald (GPL v2; see `tools/xdelta3-LICENSE.txt`).
- **[RPCS3](https://rpcs3.net)** – RPCS3 development team.

The `source/` directory contains the scripts used to build the patch, including:

- Text table rewriting.
- Texture redrawing.
- Movie subtitles.
- EBOOT patching.

---

<a name="legal"></a>

## Legal

This is an unofficial, non-commercial fan project.

It is not affiliated with Bandai Namco, Sunrise, or Sony.

Gundam Breaker and all related names are trademarks of their respective owners.

This repository does not distribute copyrighted game data. Please purchase and dump your own copy of the game.
