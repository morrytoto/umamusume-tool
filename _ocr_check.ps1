param([switch]$Check)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$langs = @()
try {
    $langs = [Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | ForEach-Object { $_.LanguageTag }
} catch { }
if ($langs -contains "zh-Hant-TW") {
    Write-Output ("OK zh-Hant-TW")
    exit 0
}
[Console]::Error.WriteLine("OCR_LANG_MISSING:zh-Hant-TW")
Write-Output ("MISSING " + ($langs -join ","))
exit 3
