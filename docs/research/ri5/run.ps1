param([ValidateSet('list','smoke','pilot')][string]$Action='list')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Security
$path=Join-Path $env:LOCALAPPDATA 'GuildFlow-RI5/gemini.dpapi'
$previous=$env:GEMINI_API_KEY
try {
 if (!$previous) {
   $env:GEMINI_API_KEY=[Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes($path),$null,'CurrentUser'))
 }
 Push-Location $PSScriptRoot
 try { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B gemini.py $Action
 if($LASTEXITCODE){throw 'Provider stopped'} } finally { Pop-Location }
} finally { $env:GEMINI_API_KEY=$previous }
