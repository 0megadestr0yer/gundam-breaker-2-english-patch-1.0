# Gundam Breaker 2 (BLAS50770, update 1.03) English Patch - patcher for Windows
# Run patch.bat (double-click) or:
#   powershell -ExecutionPolicy Bypass -File patch.ps1 -Game <game folder> -Update <update folder> [-Out <folder>] [-Merged]
param(
  [string]$Game,
  [string]$Update,
  [string]$Out,
  [switch]$Merged
)
$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$XD = Join-Path $Here 'tools\xdelta3.exe'
$Manifest = Join-Path $Here 'manifest.txt'

function Ask($prompt) { (Read-Host $prompt).Trim().Trim('"') }

# Opens a File Explorer folder picker. If it is closed by accident, the user can open it again
# (press Enter) or paste a path instead. Falls back to typing the path if the picker can't open.
function PickFolder($title) {
  while ($true) {
    try {
      Add-Type -AssemblyName System.Windows.Forms
      $owner = New-Object System.Windows.Forms.Form -Property @{ TopMost = $true; ShowInTaskbar = $false; WindowState = 'Minimized' }
      $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
      $dlg.Description = $title
      $dlg.ShowNewFolderButton = $false
      $res = $dlg.ShowDialog($owner)
      $owner.Dispose()
      if ($res -eq [System.Windows.Forms.DialogResult]::OK -and $dlg.SelectedPath) { Write-Host "  -> $($dlg.SelectedPath)"; return $dlg.SelectedPath }
      $p = Ask "  No folder picked. Press Enter to open the folder picker again, or paste a folder path"
      if ($p) { return $p }
    } catch {
      Write-Host "  (folder picker not available)"
      while ($true) { $p = Ask "  Paste the folder path"; if ($p) { return $p } }
    }
  }
}

function GameOk($g) {
  if (-not $g) { return $false }
  if ((Split-Path -Leaf $g) -eq 'PS3_GAME') { $g = Split-Path -Parent $g }
  Test-Path -LiteralPath (Join-Path $g 'PS3_GAME\USRDIR')
}
function UpdateOk($u) {
  if (-not $u) { return $false }
  (Test-Path -LiteralPath (Join-Path $u 'USRDIR\GxArchivedFile004.dat')) -or (Test-Path -LiteralPath (Join-Path $u 'GxArchivedFile004.dat'))
}
function Sha1($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA1).Hash.ToLower() }

Write-Host "Gundam Breaker 2 English Patch" -ForegroundColor Cyan
Write-Host "Your original files are only read, never changed.`n"

$Interactive = -not $Game
if (-not $Game) {
  Write-Host "GAME folder = your decrypted disc dump, the folder that has PS3_GAME inside it."
  Write-Host "(In RPCS3: right-click the game > Open Game Folder, then go up one level if you're inside PS3_GAME.)"
  Write-Host "A folder picker will open. Select the GAME folder."
  $Game = PickFolder "Select the GAME folder (the one that contains PS3_GAME)"
  while (-not (GameOk $Game)) {
    Write-Host "  That folder has no PS3_GAME\USRDIR inside. Pick the folder that contains PS3_GAME." -ForegroundColor Yellow
    $Game = PickFolder "Select the GAME folder (the one that contains PS3_GAME)"
  }
}
if (-not $Update) {
  Write-Host "`nUPDATE folder = the installed 1.03 update: <RPCS3 folder>\dev_hdd0\game\BLAS50770"
  Write-Host "A folder picker will open. Select the UPDATE folder."
  $Update = PickFolder "Select the UPDATE folder: <RPCS3 folder>\dev_hdd0\game\BLAS50770"
  while (-not (UpdateOk $Update)) {
    Write-Host "  That folder has no USRDIR\GxArchivedFile004.dat. Pick <RPCS3 folder>\dev_hdd0\game\BLAS50770." -ForegroundColor Yellow
    $Update = PickFolder "Select the UPDATE folder: <RPCS3 folder>\dev_hdd0\game\BLAS50770"
  }
}
if (-not $Out) { $Out = Join-Path $Here 'GB2_English_Output' }
if ($Interactive -and -not $Merged) {
  $m = Ask "`nAlso build a complete ready-to-play game folder with update 1.03 merged in? Needs ~6 GB. (y/N)"
  $Merged = $m -match '^(y|yes)$'
}

if (Test-Path -LiteralPath (Join-Path $Game 'USRDIR')) { if ((Split-Path -Leaf $Game) -eq 'PS3_GAME') { $Game = Split-Path -Parent $Game } }
$DiscU = Join-Path $Game 'PS3_GAME\USRDIR'
if (-not (Test-Path -LiteralPath $DiscU)) { Write-Host "ERROR: '$Game' has no PS3_GAME\USRDIR inside. Point it at the folder that contains PS3_GAME." -ForegroundColor Red; exit 1 }
if (Test-Path -LiteralPath (Join-Path $Update 'USRDIR\GxArchivedFile004.dat')) { $UpdU = Join-Path $Update 'USRDIR' }
elseif (Test-Path -LiteralPath (Join-Path $Update 'GxArchivedFile004.dat')) { $UpdU = $Update }
else { Write-Host "ERROR: '$Update' does not look like the 1.03 update folder (no USRDIR\GxArchivedFile004.dat)." -ForegroundColor Red; exit 1 }

$MOut = Join-Path $Out 'Gundam Breaker 2 [BLAS50770] English v1.03'
if ($Merged) {
  Write-Host "`nCopying the game to $MOut (this takes a while)..."
  New-Item -ItemType Directory -Force -Path $MOut | Out-Null
  if (Get-Command robocopy -ErrorAction SilentlyContinue) {
    & robocopy $Game $MOut /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { Write-Host "ERROR: copying the game failed." -ForegroundColor Red; exit 1 }
  } else {
    Get-ChildItem -LiteralPath $Game -Force | Copy-Item -Destination $MOut -Recurse -Force
  }
}

$fail = $false
Write-Host ""
foreach ($line in Get-Content -LiteralPath $Manifest) {
  if ($line -match '^\s*(#|$)') { continue }
  $area, $rel, $patch, $ssha, $ssize, $dsha, $dsize = $line.Split('|')
  $relW = $rel -replace '/', '\'
  if ($area -eq 'disc') { $src = Join-Path $DiscU $relW; $dst = Join-Path $Out ("GAME\PS3_GAME\USRDIR\" + $relW) }
  else { $src = Join-Path $UpdU $relW; $dst = Join-Path $Out ("UPDATE_BLAS50770\USRDIR\" + $relW) }
  $name = Split-Path -Leaf $rel
  Write-Host ("{0,-28} " -f $name) -NoNewline
  if (-not (Test-Path -LiteralPath $src)) { Write-Host "MISSING ($src)" -ForegroundColor Red; $fail = $true; continue }
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
  $sz = (Get-Item -LiteralPath $src).Length
  if ($sz -eq [int64]$dsize -and (Sha1 $src) -eq $dsha) {
    Copy-Item -LiteralPath $src -Destination $dst -Force; Write-Host "already English, copied" -ForegroundColor Green
  } elseif ($sz -eq [int64]$ssize -and (Sha1 $src) -eq $ssha) {
    & $XD -d -f -s $src (Join-Path $Here $patch) $dst
    if ($LASTEXITCODE -eq 0 -and (Sha1 $dst) -eq $dsha) { Write-Host "patched OK" -ForegroundColor Green }
    else { Write-Host "FAILED while patching" -ForegroundColor Red; Remove-Item -LiteralPath $dst -ErrorAction SilentlyContinue; $fail = $true; continue }
  } else {
    Write-Host "WRONG FILE (not the original BLAS50770 1.03 file - modified, other region or bad dump)" -ForegroundColor Red; $fail = $true; continue
  }
  if ($Merged) {
    if ($area -eq 'disc') { Copy-Item -LiteralPath $dst -Destination (Join-Path $MOut ("PS3_GAME\USRDIR\" + $relW)) -Force }
    else { Copy-Item -LiteralPath $dst -Destination (Join-Path $MOut ("PS3_GAME\USRDIR\masterPS3\" + $relW)) -Force }
  }
}

if ($Merged -and -not $fail) {
  $eb = Join-Path $UpdU 'EBOOT.BIN'
  if ((Test-Path -LiteralPath $eb) -and (Sha1 $eb) -eq 'a7c1f0b1299e92133d856841fa82e1f62db70fcb') {
    Copy-Item -LiteralPath $eb -Destination (Join-Path $MOut 'PS3_GAME\USRDIR\EBOOT.BIN') -Force
    Write-Host ("{0,-28} official 1.03 copied" -f 'EBOOT.BIN') -ForegroundColor Green
  } else { Write-Host ("{0,-28} WRONG FILE (need the unmodified 1.03 update EBOOT.BIN)" -f 'EBOOT.BIN') -ForegroundColor Red; $fail = $true }
  $sfo = Join-Path $MOut 'PS3_GAME\PARAM.SFO'
  $b = [IO.File]::ReadAllBytes($sfo)
  if ([Text.Encoding]::ASCII.GetString($b, 396, 5) -eq '01.00') {
    $b[400] = 0x33; [IO.File]::WriteAllBytes($sfo, $b)
    Write-Host ("{0,-28} version set to 01.03" -f 'PARAM.SFO') -ForegroundColor Green
  } else { Write-Host ("{0,-28} unexpected version field, left as is" -f 'PARAM.SFO') -ForegroundColor Yellow }
}

Write-Host ""
if (-not $fail) {
  Write-Host "Done. English files are in: $Out" -ForegroundColor Green
  if ($Merged) { Write-Host "Merged game folder:          $MOut" -ForegroundColor Green }
  Write-Host "See README.md for where to put them."
} else {
  Write-Host "Some files could not be patched (see above). Nothing in your game folders was changed." -ForegroundColor Red
  exit 1
}
