$ErrorActionPreference = 'Stop'
$dependencyRoot = Join-Path $env:LOCALAPPDATA 'Temp/GuildFlow-phase0-20261129'
$python = Join-Path $dependencyRoot 'backend/.venv/Scripts/python.exe'
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
Write-Host 'Aevum 44005 only: one scoped evidence anchor, no deployment or token transfer.'
Write-Host 'Uses only the existing lead encrypted keystore. Fee cap: 0.001 tQDAY.'
Write-Host 'Enter the existing encryption password only at the hidden local prompt.'
Push-Location (Join-Path $repoRoot 'backend')
try {
  & $python -u -m scripts.aevum_github_anchor --dependencies $dependencyRoot --broadcast-authorized-testnet
  Write-Host ('Anchor operator exit code: ' + $LASTEXITCODE)
  if ($LASTEXITCODE -ne 0) { throw 'Stopped safely. Preserve the public journal for resume.' }
} finally { Pop-Location }
