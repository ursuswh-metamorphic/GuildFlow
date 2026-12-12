param([ValidateSet('Build','Enable','Pause')][string]$Action = 'Pause')
$ErrorActionPreference = 'Stop'
$privateConfigPath = Join-Path $env:LOCALAPPDATA 'GuildFlow\ai\groq.env'
if (!(Test-Path -LiteralPath $privateConfigPath)) { throw 'Existing private Groq configuration required.' }
if (!(Test-Path -LiteralPath '.env.aevum-runtime')) { throw 'Existing Aevum runtime configuration required.' }
$composeArguments = @('compose','--env-file','.env.aevum-runtime','--env-file',$privateConfigPath,'-f','compose.yaml','-f','compose.ai-qa.yaml','--profile','ai-qa')
$taskPreviousEnvironment = @{}
foreach ($taskEnvName in @('GUILDFLOW_AI_ENABLED','GUILDFLOW_AI_MAX_REQUEST_BYTES','GUILDFLOW_AI_ESTIMATED_REQUEST_TOKEN_BUDGET','GUILDFLOW_EVIDENCE_ENCRYPTION_KEY')) {
    $taskPreviousEnvironment[$taskEnvName] = [Environment]::GetEnvironmentVariable($taskEnvName, 'Process')
}
try {
    # Load only the existing evidence key, never chain settings from local Anvil
    # env files. Compose --env-file disables its implicit root .env fallback.
    if (-not $env:GUILDFLOW_EVIDENCE_ENCRYPTION_KEY) {
        $taskEvidencePath = Join-Path $PSScriptRoot '..\.env.local-evidence'
        if (Test-Path -LiteralPath $taskEvidencePath) {
            $taskEvidenceLines = @(Get-Content -LiteralPath $taskEvidencePath | Where-Object {
                $_ -match '^GUILDFLOW_EVIDENCE_ENCRYPTION_KEY='
            })
            if ($taskEvidenceLines.Count -ne 1) { throw 'Existing evidence key configuration is ambiguous.' }
            $taskEvidenceKey = $taskEvidenceLines[0].Substring('GUILDFLOW_EVIDENCE_ENCRYPTION_KEY='.Length).Trim().Trim('"').Trim("'")
            if ($taskEvidenceKey -notmatch '^[A-Za-z0-9+/]{43}=$') { throw 'Existing evidence key format is invalid.' }
            $env:GUILDFLOW_EVIDENCE_ENCRYPTION_KEY = $taskEvidenceKey
        }
    }
    # Reviewed Groq Free account: 8K TPM on 12 Dec 2026. These are conservative
    # operator limits, not a tokenizer guarantee or a provider body-size claim.
    $env:GUILDFLOW_AI_MAX_REQUEST_BYTES = '24576'
    $env:GUILDFLOW_AI_ESTIMATED_REQUEST_TOKEN_BUDGET = '7200'
    if ($Action -eq 'Build') {
        & docker @composeArguments build api-ai-qa worker web-ai-qa
    } else {
        $env:GUILDFLOW_AI_ENABLED = if ($Action -eq 'Enable') { 'true' } else { 'false' }
        & docker @composeArguments up -d --no-deps api-ai-qa worker web-ai-qa
    }
    if ($LASTEXITCODE -ne 0) { throw 'Bounded QA runtime operation failed.' }
} finally {
    $taskEvidenceKey = $null
    $taskEvidenceLines = $null
    foreach ($taskEnvName in @('GUILDFLOW_AI_ENABLED','GUILDFLOW_AI_MAX_REQUEST_BYTES','GUILDFLOW_AI_ESTIMATED_REQUEST_TOKEN_BUDGET')) {
        if ($null -eq $taskPreviousEnvironment[$taskEnvName]) {
            Remove-Item -LiteralPath ('Env:\' + $taskEnvName) -ErrorAction SilentlyContinue
        } else {
            Set-Item -LiteralPath ('Env:\' + $taskEnvName) -Value $taskPreviousEnvironment[$taskEnvName]
        }
    }
}
