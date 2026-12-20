param([ValidateSet("resume","recheck","intent")][string]$Action="resume")
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Security
$previous=$env:GEMINI_API_KEY
Push-Location "$PSScriptRoot/../ri5"
try {
 if (!$previous) {
   $path=Join-Path $env:LOCALAPPDATA 'GuildFlow-RI5/gemini.dpapi'
   $env:GEMINI_API_KEY=[Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes($path),$null,'CurrentUser'))
 }
 & ../../../.venv-ri5/Scripts/python.exe -B -X utf8 ../ri6/resume.py $Action
 if ($LASTEXITCODE) {throw "Provider stopped"}
} finally {Pop-Location; $env:GEMINI_API_KEY=$previous}
