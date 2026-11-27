$ErrorActionPreference = 'Stop'

$parts = Get-ChildItem -LiteralPath $PSScriptRoot -Filter 'CodexRivals-Source.tar.gz.b64.*' |
    Sort-Object -Property Name

if ($parts.Count -ne 4) {
    throw "Expected 4 source archive parts, found $($parts.Count). Make sure you downloaded the complete repository ZIP."
}

$encoded = ($parts | ForEach-Object { (Get-Content -LiteralPath $_.FullName -Raw).Trim() }) -join ''
$bytes = [Convert]::FromBase64String($encoded)
$archive = Join-Path $PSScriptRoot 'CodexRivals-Source.tar.gz'
[IO.File]::WriteAllBytes($archive, $bytes)

$projectRoot = Join-Path $PSScriptRoot 'CodexRivals'
New-Item -ItemType Directory -Path $projectRoot -Force | Out-Null
tar -xzf $archive -C $PSScriptRoot

if (-not (Test-Path (Join-Path $projectRoot 'project.godot'))) {
    throw 'The source archive was unpacked, but project.godot was not found.'
}
Write-Host "Source restored to: $projectRoot" -ForegroundColor Green
