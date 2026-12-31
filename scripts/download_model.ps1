param(
    [string]$ModelId = 'dbmdz/distilbert-base-turkish-cased',
    [string]$Dest = 'models/distilbert-tr'
)
$base = "https://huggingface.co/$ModelId/resolve/main"
[IO.Directory]::CreateDirectory($Dest) | Out-Null
$files = @('config.json','tokenizer_config.json','tokenizer.json','vocab.txt','special_tokens_map.json','added_tokens.json','pytorch_model.bin')
$wc = New-Object System.Net.WebClient
foreach ($f in $files) {
    $target = Join-Path $Dest $f
    if ((Test-Path $target) -and ((Get-Item $target).Length -gt 200)) { Write-Output "atlandi: $f"; continue }
    Write-Output "indiriliyor: $f"
    try { $wc.DownloadFile("$base/$f", $target) } catch { Write-Output ("HATA " + $f + ": " + $_.Exception.Message) }
}
Get-ChildItem $Dest | ForEach-Object { Write-Output ($_.Name + ':' + [Math]::Round($_.Length/1KB) + 'KB') }