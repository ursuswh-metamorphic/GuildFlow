param([switch]$ConfirmDiscardSyntheticReleaseOnly)
$ErrorActionPreference = 'Stop'
if (!$ConfirmDiscardSyntheticReleaseOnly) { throw 'Explicit synthetic release reset flag required.' }
$taskComposePath = Join-Path $PSScriptRoot '..\compose.release.yaml'
foreach ($taskVolumeName in @('guildflow-release-demo_database','guildflow-release-demo_chain','guildflow-release-demo_configuration')) {
    $taskVolume = & docker volume inspect $taskVolumeName | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or $taskVolume.Labels.'com.docker.compose.project' -ne 'guildflow-release-demo') {
        throw 'Volume ownership check failed; no reset performed.'
    }
}
$taskChain = Invoke-RestMethod -Uri 'http://127.0.0.1:8548' -Method Post -ContentType 'application/json' -Body '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}'
if ($taskChain.result -ne '0x7a69') { throw 'Local chain 31337 verification failed; no reset performed.' }
& docker compose --project-name guildflow-release-demo -f $taskComposePath down --volumes
if ($LASTEXITCODE -ne 0) { throw 'Synthetic release reset failed.' }
Write-Host 'Removed only the isolated guildflow-release-demo volumes. Original foundation state untouched.'
