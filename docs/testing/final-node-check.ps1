param([ValidateSet('test','test:contracts','test:design','audit')][string]$Task = 'test')
$ErrorActionPreference = 'Stop'
$taskStagePath = Join-Path $env:LOCALAPPDATA 'Temp\GuildFlow-phase4-20261209\node'
$taskOutputPath = Join-Path 'G:\GuildFlow\docs\testing' ('final-' + $Task.Replace(':','-') + '.txt')
Push-Location $taskStagePath
try {
    # Windows PowerShell 5.1 represents native stderr warnings as ErrorRecord.
    # Record them and use the actual process exit code, not stderr presence.
    $ErrorActionPreference = 'Continue'
    if ($Task -eq 'audit') { $taskResult = & npm.cmd audit --audit-level=moderate 2>&1 }
    else { $taskResult = & npm.cmd run $Task 2>&1 }
    $taskExitCode = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    $taskResult | Set-Content -LiteralPath $taskOutputPath -Encoding UTF8
    $taskResult | Select-Object -Last 45
    if ($taskExitCode -ne 0) { throw "Final Node check failed: $Task" }
} finally { Pop-Location }
