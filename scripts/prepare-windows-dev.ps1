param([string]$Destination = (Join-Path $env:TEMP 'GuildFlow-phase0-20261129'))
$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $PSScriptRoot
$resolvedSource = [IO.Path]::GetFullPath($source)
$resolvedDestination = [IO.Path]::GetFullPath($Destination)
if ($resolvedDestination -eq $resolvedSource -or $resolvedDestination.StartsWith($resolvedSource + '\')) {
    throw 'Choose an NTFS development directory outside the source workspace.'
}
if (Test-Path -LiteralPath $resolvedDestination) {
    Write-Output "Updating project files in $resolvedDestination; source synchronization deletes no project files."
} else {
    New-Item -ItemType Directory -Path $resolvedDestination | Out-Null
}
& robocopy $resolvedSource $resolvedDestination /E /XD .git node_modules .venv .next __pycache__ .pytest_cache .ruff_cache downloads /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -gt 7) { throw "Source copy failed: $LASTEXITCODE" }
Set-Location -LiteralPath $resolvedDestination
$gitBash = 'C:\Program Files\Git\bin\bash.exe'
if (!(Test-Path -LiteralPath $gitBash)) { throw 'Git Bash is needed for Foundry npm postinstall on Windows.' }
& npm ci --script-shell $gitBash
if ($LASTEXITCODE -ne 0) { throw 'npm ci failed' }
Push-Location backend
try {
    & uv sync --frozen
    if ($LASTEXITCODE -ne 0) { throw 'uv sync failed' }
} finally { Pop-Location }
Write-Output "Local development environment ready at $resolvedDestination"
Write-Output 'G: remains the source of record. Copy intentional source changes and QA artifacts back; do not copy dependencies.'
