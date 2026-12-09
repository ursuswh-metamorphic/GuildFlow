$ErrorActionPreference = 'Stop'
$stagePath = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209'
New-Item -ItemType Directory -Path $stagePath -Force | Out-Null
Start-Process -FilePath 'C:\Program Files\Docker\Docker\Docker Desktop.exe' -WindowStyle Hidden
$pythonPath = 'C:\Users\USER\AppData\Local\Programs\Python\Python312\python.exe'
$env:UV_LINK_MODE = 'copy'
$env:UV_PROJECT_ENVIRONMENT = Join-Path $stagePath 'venv'
& uv sync --frozen --project G:\GuildFlow\backend --python $pythonPath
if ($LASTEXITCODE -ne 0) { throw 'Dependency restore failed' }
