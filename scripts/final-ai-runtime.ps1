param([ValidateSet('Build','Enable','Pause')][string]$Action = 'Pause')
$ErrorActionPreference = 'Stop'
$privateConfigPath = Join-Path $env:LOCALAPPDATA 'GuildFlow\ai\groq.env'
if (!(Test-Path -LiteralPath $privateConfigPath)) { throw 'Existing private Groq configuration required.' }
if (!(Test-Path -LiteralPath '.env.aevum-runtime')) { throw 'Existing Aevum runtime configuration required.' }
$composeArguments = @('compose','--env-file','.env.aevum-runtime','--env-file',$privateConfigPath,'-f','compose.yaml','-f','compose.ai-qa.yaml','--profile','ai-qa')
$taskPreviousEnvironment = @{}
foreach ($taskEnvName in @('GUILDFLOW_AI_ENABLED','GUILDFLOW_AI_MAX_REQUEST_BYTES','GUILDFLOW_AI_ESTIMATED_REQUEST_TOKEN_BUDGET')) {
    $taskPreviousEnvironment[$taskEnvName] = [Environment]::GetEnvironmentVariable($taskEnvName, 'Process')
}
try {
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
    foreach ($taskEnvName in @('GUILDFLOW_AI_ENABLED','GUILDFLOW_AI_MAX_REQUEST_BYTES','GUILDFLOW_AI_ESTIMATED_REQUEST_TOKEN_BUDGET')) {
        if ($null -eq $taskPreviousEnvironment[$taskEnvName]) {
            Remove-Item -LiteralPath ('Env:\' + $taskEnvName) -ErrorAction SilentlyContinue
        } else {
            Set-Item -LiteralPath ('Env:\' + $taskEnvName) -Value $taskPreviousEnvironment[$taskEnvName]
        }
    }
}
