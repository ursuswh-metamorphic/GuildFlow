param([ValidateSet('Build','Enable','Pause')][string]$Action = 'Pause')
$ErrorActionPreference = 'Stop'
$privateConfigPath = Join-Path $env:LOCALAPPDATA 'GuildFlow\ai\groq.env'
if (!(Test-Path -LiteralPath $privateConfigPath)) { throw 'Existing private Groq configuration required.' }
if (!(Test-Path -LiteralPath '.env.aevum-runtime')) { throw 'Existing Aevum runtime configuration required.' }
$composeArguments = @('compose','--env-file','.env.aevum-runtime','--env-file',$privateConfigPath,'-f','compose.yaml','-f','compose.ai-qa.yaml','--profile','ai-qa')
try {
    if ($Action -eq 'Build') {
        & docker @composeArguments build api-ai-qa worker web-ai-qa
    } else {
        $env:GUILDFLOW_AI_ENABLED = if ($Action -eq 'Enable') { 'true' } else { 'false' }
        & docker @composeArguments up -d --no-deps api-ai-qa worker web-ai-qa
    }
    if ($LASTEXITCODE -ne 0) { throw 'Bounded QA runtime operation failed.' }
} finally { Remove-Item Env:\GUILDFLOW_AI_ENABLED -ErrorAction SilentlyContinue }
