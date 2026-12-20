param([ValidateSet('list','smoke','pilot','followup','dialogue','endpoint','causal','recovery','verify')][string]$Action='list')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Security
$path=Join-Path $env:LOCALAPPDATA 'GuildFlow-RI5/gemini.dpapi'
$previous=$env:GEMINI_API_KEY
try {
 if (!$previous) {
   $env:GEMINI_API_KEY=[Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes($path),$null,'CurrentUser'))
 }
 Push-Location $PSScriptRoot
 try {
   if ($Action -eq 'verify') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B verify_live.py }
   elseif ($Action -eq 'recovery') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B causal_endpoint.py }
   elseif ($Action -eq 'causal') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B causal.py }
   elseif ($Action -eq 'endpoint') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B dialogue_extension.py }
   elseif ($Action -eq 'dialogue') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B dialogue.py }
   elseif ($Action -eq 'followup') { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B followup.py }
   else { & ../../../.venv-ri5/Scripts/python.exe -X utf8 -B gemini.py $Action }
 if($LASTEXITCODE){throw 'Provider stopped'} } finally { Pop-Location }
} finally { $env:GEMINI_API_KEY=$previous }
