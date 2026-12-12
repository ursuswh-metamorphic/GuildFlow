param([ValidateSet('check:generated','build','typecheck','test:design','format:check')][string]$Task = 'check:generated')
$ErrorActionPreference = 'Stop'
$stagePath = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209\node'
if (-not $env:UV_PROJECT_ENVIRONMENT) {
    $env:UV_PROJECT_ENVIRONMENT = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209\venv'
}
$env:UV_LINK_MODE = 'copy'
$env:GUILDFLOW_AI_ENABLED = 'false'
Push-Location $stagePath
try { & npm.cmd run $Task; if ($LASTEXITCODE -ne 0) { throw "Check failed: $Task" } }
finally { Pop-Location }
