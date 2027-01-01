param([string]$Path)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Foundation, ContentType=WindowsRuntime]

$tag = "zh-Hant-TW"
$lang = $null
$eng = $null
try {
    $lang = New-Object Windows.Globalization.Language $tag
    $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
} catch { $eng = $null }
if (-not $eng) {
    [Console]::Error.WriteLine("OCR_LANG_MISSING:" + $tag)
    exit 3
}

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await($op, $type) {
    $m = $asTaskGeneric.MakeGenericMethod($type)
    $t = $m.Invoke($null, @($op))
    $t.Wait(-1) | Out-Null
    $t.Result
}

$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Path)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$res = Await ($eng.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
$rows = @()
foreach ($ln in $res.Lines) {
    $x = 1e9; $y = 1e9; $r = 0; $b = 0; $t = ""
    foreach ($w in $ln.Words) {
        $rc = $w.BoundingRect
        if ($rc.X -lt $x) { $x = $rc.X }
        if ($rc.Y -lt $y) { $y = $rc.Y }
        if (($rc.X + $rc.Width) -gt $r) { $r = $rc.X + $rc.Width }
        if (($rc.Y + $rc.Height) -gt $b) { $b = $rc.Y + $rc.Height }
        $t += $w.Text
    }
    if ($t.Trim().Length -eq 0) { continue }
    $rows += [pscustomobject]@{
        lang = $tag; text = $t
        x = [int]$x; y = [int]$y
        w = [int]($r - $x); h = [int]($b - $y)
    }
}
Write-Output ("##JSON##" + (ConvertTo-Json -InputObject @($rows) -Compress -Depth 4))
