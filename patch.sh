#!/usr/bin/env bash
# Gundam Breaker 2 (BLAS50770, update 1.03) English Patch - patcher for Linux / macOS / Steam Deck
#
# Usage:
#   ./patch.sh <game folder> <update folder> [output folder] [--merged]
#
#   <game folder>    your own decrypted disc dump: the folder that has PS3_GAME inside it
#   <update folder>  the installed 1.03 update, e.g. ~/.config/rpcs3/dev_hdd0/game/BLAS50770
#   [output folder]  where the English files go (default: ./GB2_English_Output). Your originals are never changed.
#   --merged         also build a complete, ready-to-play game folder with update 1.03 merged in
#                    (copies the whole game, needs about 6 GB free)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
MANIFEST="$HERE/manifest.txt"
MERGED=0
ARGS=()
for a in "$@"; do
  case "$a" in
    --merged) MERGED=1 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) ARGS+=("$a") ;;
  esac
done
if [ ${#ARGS[@]} -lt 2 ]; then sed -n '2,13p' "$0"; exit 1; fi
GAME="${ARGS[0]%/}"
UPD="${ARGS[1]%/}"
OUT="${ARGS[2]:-$PWD/GB2_English_Output}"

# --- tools -------------------------------------------------------------------
if [ "$(uname -s)" = "Linux" ] && [ "$(uname -m)" = "x86_64" ]; then
  XD="$HERE/tools/xdelta3-linux-x64"; chmod +x "$XD" 2>/dev/null || true
elif command -v xdelta3 >/dev/null; then
  XD="$(command -v xdelta3)"
else
  echo "xdelta3 not found. macOS: brew install xdelta   Linux (non-x86): install the xdelta3 package"; exit 1
fi
if command -v sha1sum >/dev/null; then sha1() { sha1sum < "$1" | cut -c1-40; }
else sha1() { shasum -a 1 < "$1" | cut -c1-40; }; fi
fsize() { wc -c < "$1" | tr -d ' '; }

# --- locate folders ----------------------------------------------------------
[ -d "$GAME/PS3_GAME/USRDIR" ] || { echo "ERROR: '$GAME' has no PS3_GAME/USRDIR. Point it at the folder that contains PS3_GAME."; exit 1; }
if [ -d "$UPD/USRDIR" ]; then UPDU="$UPD/USRDIR"
elif [ -f "$UPD/GxArchivedFile004.dat" ]; then UPDU="$UPD"
else echo "ERROR: '$UPD' does not look like the 1.03 update folder (no USRDIR/GxArchivedFile004.dat)."; exit 1; fi
DISCU="$GAME/PS3_GAME/USRDIR"

if [ $MERGED = 1 ]; then
  MOUT="$OUT/Gundam Breaker 2 [BLAS50770] English v1.03"
  echo "Copying the game to $MOUT (this takes a while)..."
  mkdir -p "$MOUT"
  cp -R "$GAME/." "$MOUT/"
  chmod -R u+w "$MOUT"
fi

FAIL=0
while IFS='|' read -r area rel patch ssha ssize dsha dsize; do
  case "$area" in ''|\#*) continue ;; esac
  if [ "$area" = disc ]; then src="$DISCU/$rel"; dst="$OUT/GAME/PS3_GAME/USRDIR/$rel"
  else src="$UPDU/$rel"; dst="$OUT/UPDATE_BLAS50770/USRDIR/$rel"; fi
  name="$(basename "$rel")"
  printf '%-28s ' "$name"
  if [ ! -f "$src" ]; then echo "MISSING ($src)"; FAIL=1; continue; fi
  mkdir -p "$(dirname "$dst")"
  sz="$(fsize "$src")"
  if [ "$sz" = "$dsize" ] && [ "$(sha1 "$src")" = "$dsha" ]; then
    cp "$src" "$dst"; echo "already English, copied"
  elif [ "$sz" = "$ssize" ] && [ "$(sha1 "$src")" = "$ssha" ]; then
    if "$XD" -d -f -s "$src" "$HERE/$patch" "$dst" && [ "$(sha1 "$dst")" = "$dsha" ]; then echo "patched OK"
    else echo "FAILED while patching"; rm -f "$dst"; FAIL=1; continue; fi
  else
    echo "WRONG FILE (not the original BLAS50770 1.03 file - modified, other region or bad dump)"; FAIL=1; continue
  fi
  if [ $MERGED = 1 ]; then
    if [ "$area" = disc ]; then cp "$dst" "$MOUT/PS3_GAME/USRDIR/$rel"
    else cp "$dst" "$MOUT/PS3_GAME/USRDIR/masterPS3/$rel"; fi
  fi
done < "$MANIFEST"

if [ $MERGED = 1 ] && [ $FAIL = 0 ]; then
  # official 1.03 program (unmodified, signed) + APP_VER 01.00 -> 01.03
  EB="$UPDU/EBOOT.BIN"; EBSHA=a7c1f0b1299e92133d856841fa82e1f62db70fcb
  if [ -f "$EB" ] && [ "$(sha1 "$EB")" = "$EBSHA" ]; then cp "$EB" "$MOUT/PS3_GAME/USRDIR/EBOOT.BIN"; echo "EBOOT.BIN                    official 1.03 copied"
  else echo "EBOOT.BIN                    WRONG FILE (need the unmodified 1.03 update EBOOT.BIN)"; FAIL=1; fi
  SFO="$MOUT/PS3_GAME/PARAM.SFO"
  if [ "$(dd if="$SFO" bs=1 skip=396 count=5 2>/dev/null)" = "01.00" ]; then
    printf '3' | dd of="$SFO" bs=1 seek=400 conv=notrunc 2>/dev/null; echo "PARAM.SFO                    version set to 01.03"
  else echo "PARAM.SFO                    unexpected version field, left as is"; fi
fi

echo
if [ $FAIL = 0 ]; then
  echo "Done. English files are in: $OUT"
  [ $MERGED = 1 ] && echo "Merged game folder:          $MOUT"
  echo "See README.md for where to put them."
else
  echo "Some files could not be patched (see above). Nothing in your game folders was changed."; exit 1
fi
