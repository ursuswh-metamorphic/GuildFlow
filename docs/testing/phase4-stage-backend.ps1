$ErrorActionPreference = 'Stop'
$stagePath = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209\node'
& robocopy G:\GuildFlow\backend (Join-Path $stagePath 'backend') /E /XD .venv __pycache__ .pytest_cache .ruff_cache /NFL /NDL /NJH /NJS
if ($LASTEXITCODE -ge 8) { throw 'Backend staging failed' }
& robocopy G:\GuildFlow\docs\testing (Join-Path $stagePath 'docs\testing') /E /NFL /NDL /NJH /NJS
if ($LASTEXITCODE -ge 8) { throw 'Test fixture staging failed' }
$taskAiFixtureDirectory = Join-Path $stagePath 'docs\ai'
New-Item -ItemType Directory -Path $taskAiFixtureDirectory -Force | Out-Null
foreach ($taskAiFixture in @('benchmark-v2.json','benchmark-v2-freeze.json','benchmark-v3.json','benchmark-v3-freeze.json','evaluation-cases.json','evaluation-partitions.json')) {
    Copy-Item -LiteralPath (Join-Path 'G:\GuildFlow\docs\ai' $taskAiFixture) -Destination $taskAiFixtureDirectory -Force
}
foreach ($name in @('README.md','AGENTS.md','DESIGN.md','.env.example')) {
    Copy-Item -LiteralPath (Join-Path 'G:\GuildFlow' $name) -Destination $stagePath -Force
}
$trackedDeployments = & git -c safe.directory=G:/GuildFlow -C G:\GuildFlow ls-files -- deployments
foreach ($relativePath in $trackedDeployments) {
    $destinationPath = Join-Path $stagePath $relativePath
    New-Item -ItemType Directory -Path (Split-Path -Parent $destinationPath) -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path 'G:\GuildFlow' $relativePath) -Destination $destinationPath -Force
}
