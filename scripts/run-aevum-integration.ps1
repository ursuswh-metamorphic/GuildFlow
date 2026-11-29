# Owner starts this directly from Win+R; Python uses hidden native console password input.
$ErrorActionPreference = 'Stop'
$dependencyRoot = Join-Path $env:TEMP 'GuildFlow-phase0-20261129'
$python = Join-Path $dependencyRoot 'backend/.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) { throw 'Pinned Python environment is missing.' }
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$Host.UI.RawUI.WindowTitle = 'GuildFlow | Authorized Aevum TESTNET integration'
Write-Host 'Aevum 44005 ONLY. Existing six encrypted wallets; no key/password export.'
Write-Host 'Planned gas distribution: 0.02 tQDAY to each of five roles; client receives 2 tUSD8.'
Write-Host 'Deploy three contracts; execute fixed 2 tUSD8 settlement. Global fee cap: 0.05 tQDAY.'
Write-Host 'Enter encryption passwords only at the hidden Python prompts below.'
Push-Location (Join-Path $repoRoot 'backend')
try {
  & $python -u -m scripts.aevum_operator --authorized-testnet --dependencies $dependencyRoot
  if ($LASTEXITCODE -ne 0) { throw 'Operator stopped. Public receipts are preserved for safe resume.' }
} finally { Pop-Location }
