$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$env:PYTHONPATH = (Join-Path $root 'src')
$env:PYTHONUNBUFFERED = '1'
py -m ic_harita.cli atlas
py -m ic_harita.cli report