param([string]$CheckoutPath = (Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-release-20261209'))
$ErrorActionPreference = 'Stop'
$checkoutFullPath = [IO.Path]::GetFullPath($CheckoutPath)
if ($checkoutFullPath -ne [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-release-20261209'))) { throw 'Unexpected fresh checkout path.' }
if (!(Test-Path -LiteralPath (Join-Path $checkoutFullPath '.git'))) { throw 'Fresh Git checkout is required.' }
if (Test-Path -LiteralPath (Join-Path $checkoutFullPath 'node_modules')) { throw 'Dependencies already present; do not claim a fresh install.' }
$env:NPM_CONFIG_SCRIPT_SHELL = Join-Path $env:ProgramFiles 'Git\bin\bash.exe'
$env:UV_LINK_MODE = 'copy'
$pythonPath = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
Push-Location $checkoutFullPath
try {
    & npm.cmd ci
    if ($LASTEXITCODE -ne 0) { throw 'Fresh locked Node installation failed.' }
    & uv sync --frozen --project backend --python $pythonPath
    if ($LASTEXITCODE -ne 0) { throw 'Fresh locked Python installation failed.' }
} finally { Pop-Location }
