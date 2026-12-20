$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Security
$vault = Join-Path $env:LOCALAPPDATA 'GuildFlow-RI5'
[void][IO.Directory]::CreateDirectory($vault)
if (([IO.File]::GetAttributes($vault) -band [IO.FileAttributes]::ReparsePoint)) {throw 'Unexpected path'}
$path = Join-Path $vault 'gemini.dpapi'
if ([IO.File]::Exists($path)) {throw 'A saved credential already exists'}
$secret = Read-Host 'Paste Gemini key here (hidden), press Enter' -AsSecureString
try {
    if ($secret.Length -lt 16) {throw 'Empty or incomplete input'}
    $blob = [Security.Cryptography.ProtectedData]::Protect([Text.Encoding]::UTF8.GetBytes([Net.NetworkCredential]::new('', $secret).Password), $null, 'CurrentUser')
    $out = [IO.File]::Open($path,'CreateNew','Write','None')
    try {$out.Write($blob,0,$blob.Length)} finally {$out.Dispose()}
    Write-Host 'Saved encrypted credential. Close this window.'
} finally {$secret.Dispose()}

