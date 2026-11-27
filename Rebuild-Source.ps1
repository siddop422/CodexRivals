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

$patchScript = Join-Path $PSScriptRoot 'Apply-Stability-Fixes.ps1'
if (-not (Test-Path -LiteralPath $patchScript)) {
    throw "Stability patch script was not found: $patchScript"
}
& $patchScript -ProjectPath $projectRoot

$gamePatchScript = Join-Path $PSScriptRoot 'Apply-Gameplay-Upgrade.py'
if (-not (Test-Path -LiteralPath $gamePatchScript)) {
    throw "Gameplay/model patch script was not found: $gamePatchScript"
}

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCommand) {
    & $pythonCommand.Source $gamePatchScript $projectRoot
} else {
    $pyCommand = Get-Command py -ErrorAction SilentlyContinue
    if (-not $pyCommand) {
        throw 'Python 3 is required to apply the gameplay/model update. Install Python 3 or use the already-patched v0.1.2 source ZIP.'
    }
    & $pyCommand.Source -3 $gamePatchScript $projectRoot
}
if ($LASTEXITCODE -ne 0) {
    throw "Gameplay/model patch failed with exit code $LASTEXITCODE"
}

Write-Host "Source restored with v0.1.1 stability and v0.1.2 combat/model fixes: $projectRoot" -ForegroundColor Green
