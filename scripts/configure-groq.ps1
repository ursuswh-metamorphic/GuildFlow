param([switch]$ValidateOnly)
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -eq 'Desktop') {
    $env:PSModulePath = [IO.Path]::Combine($PSHOME, 'Modules')
}
Import-Module ([IO.Path]::Combine($PSHOME, 'Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1')) -ErrorAction Stop
$privatePath = [IO.Path]::GetFullPath((Join-Path $env:LOCALAPPDATA 'GuildFlow\ai'))
$repositoryPath = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ($privatePath.StartsWith($repositoryPath, [StringComparison]::OrdinalIgnoreCase)) { throw 'AI secrets must be outside Git.' }
if ([IO.DriveInfo]::new([IO.Path]::GetPathRoot($privatePath)).DriveFormat -ne 'NTFS') { throw 'Private AI configuration requires NTFS.' }
New-Item -ItemType Directory -Path $privatePath -Force | Out-Null
$ownerSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
& icacls.exe $privatePath /inheritance:r /grant:r ('*' + $ownerSid + ':(OI)(CI)F') '*S-1-5-18:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Private ACL setup failed.' }
$allowedSids = @($ownerSid, 'S-1-5-18')
$acl = Get-Acl -LiteralPath $privatePath
if (!$acl.AreAccessRulesProtected) { throw 'Inherited directory access must be blocked.' }
foreach ($rule in $acl.Access) {
    if ($rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin $allowedSids -or $rule.AccessControlType -ne 'Allow') { throw 'Unexpected AI directory access rule.' }
}
foreach ($sid in $allowedSids) {
    $grants = @($acl.Access | Where-Object {
        $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $sid -and
        ($_.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -eq [Security.AccessControl.FileSystemRights]::FullControl -and
        ($_.InheritanceFlags -band [Security.AccessControl.InheritanceFlags]::ObjectInherit) -ne 0
    })
    if (!$grants.Count) { throw 'Required private inheritable grant is missing.' }
}
$configPath = Join-Path $privatePath 'groq.env'
if (Test-Path -LiteralPath $configPath) {
    foreach ($rule in (Get-Acl -LiteralPath $configPath).Access) {
        if ($rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin $allowedSids -or $rule.AccessControlType -ne 'Allow') { throw 'Existing AI configuration has an unsafe access rule.' }
    }
    Write-Host 'Existing private Groq configuration preserved; no key was printed or replaced.'
    return
}
Write-Host 'Verified NTFS and protected ACL: current Windows user and SYSTEM only.'
if ($ValidateOnly) { return }
Write-Host 'GuildFlow Groq setup only. No API request, payment, wallet unlock or blockchain transaction.'
Write-Host 'Use a Groq API key from https://console.groq.com/keys . Never enter a wallet key or seed.'
$secret = Read-Host 'Groq API key (hidden)' -AsSecureString
$pointer = [IntPtr]::Zero
$plain = $null
try {
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
    if ($plain -notmatch '^gsk_[A-Za-z0-9_-]{20,296}$') { throw 'Unexpected Groq API key format; nothing saved.' }
    $content = "GUILDFLOW_AI_ENABLED=true`nGUILDFLOW_AI_ENDPOINT=https://api.groq.com/openai/v1`nGUILDFLOW_AI_MODEL=openai/gpt-oss-120b`nGUILDFLOW_AI_API_KEY=" + $plain + "`nGUILDFLOW_AI_MAX_INPUT_TOKENS=24000`nGUILDFLOW_AI_MAX_OUTPUT_TOKENS=2000`nGUILDFLOW_AI_DAILY_JOBS_PER_USER=4`nGUILDFLOW_AI_REQUEST_INTERVAL_SECONDS=65`nGUILDFLOW_AI_REASONING_EFFORT=low`n"
    $stream = [IO.File]::Open($configPath, 'CreateNew', 'Write', 'None')
    try {
        $writer = [IO.StreamWriter]::new($stream, [Text.UTF8Encoding]::new($false))
        try { $writer.Write($content) } finally { $writer.Dispose() }
    } finally { $stream.Dispose() }
    Write-Host 'Groq configuration saved privately outside Git. No API requests were made.'
} finally {
    $plain = $null
    $content = $null
    if ($pointer -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer) }
    if ($secret) { $secret.Dispose() }
}
