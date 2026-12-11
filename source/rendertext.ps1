param([string]$jobs, [string]$outdir)
# jobs: JSON list of {key, text, font, em}. Writes <outdir>\<key>.raw = int32 w, int32 h, then w*h alpha bytes.
Add-Type -AssemblyName System.Drawing
$list = Get-Content $jobs -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($j in $list) {
  $font = New-Object System.Drawing.Font($j.font, [single]$j.em, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
  $tmp = New-Object System.Drawing.Bitmap 8, 8
  $g0 = [System.Drawing.Graphics]::FromImage($tmp)
  $sz = $g0.MeasureString($j.text, $font, 100000, [System.Drawing.StringFormat]::GenericTypographic)
  $g0.Dispose(); $tmp.Dispose()
  $w = [int]($sz.Width + $j.em); $h = [int]($sz.Height + $j.em / 2)
  $bmp = New-Object System.Drawing.Bitmap $w, $h, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::Black)
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias
  $g.DrawString($j.text, $font, [System.Drawing.Brushes]::White, [single]($j.em / 4), [single]($j.em / 8), [System.Drawing.StringFormat]::GenericTypographic)
  $g.Dispose()
  $rect = New-Object System.Drawing.Rectangle 0, 0, $w, $h
  $bd = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, $bmp.PixelFormat)
  $n = $bd.Stride * $h; $buf = New-Object byte[] $n
  [System.Runtime.InteropServices.Marshal]::Copy($bd.Scan0, $buf, 0, $n)
  $bmp.UnlockBits($bd); $stride = $bd.Stride; $bmp.Dispose()
  $hdr = New-Object byte[] 12
  [BitConverter]::GetBytes([int]$w).CopyTo($hdr, 0); [BitConverter]::GetBytes([int]$h).CopyTo($hdr, 4); [BitConverter]::GetBytes([int]$stride).CopyTo($hdr, 8)
  [IO.File]::WriteAllBytes((Join-Path $outdir ($j.key + '.raw')), [byte[]]($hdr + $buf))
}
"done $($list.Count)"
