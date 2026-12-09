param([switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
$stagePath = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209\node'
New-Item -ItemType Directory -Path $stagePath -Force | Out-Null
foreach ($name in @('package.json','package-lock.json','.npmrc','.nvmrc','tsconfig.json','playwright.config.mjs')) {
    Copy-Item -LiteralPath (Join-Path 'G:\GuildFlow' $name) -Destination $stagePath -Force
}
foreach ($name in @('apps','packages','scripts','contracts','tests')) {
    & robocopy (Join-Path 'G:\GuildFlow' $name) (Join-Path $stagePath $name) /E /XD node_modules .next out cache /NFL /NDL /NJH /NJS
    if ($LASTEXITCODE -ge 8) { throw "Staging $name failed" }
}
& robocopy G:\GuildFlow\docs\design (Join-Path $stagePath 'docs\design') /E /XD production phase4 /NFL /NDL /NJH /NJS
if ($LASTEXITCODE -ge 8) { throw 'Design fixture staging failed' }
Push-Location $stagePath
try { if (-not $SkipInstall) { & npm.cmd ci --ignore-scripts; if ($LASTEXITCODE -ne 0) { throw 'Node restore failed' } } }
finally { Pop-Location }
