param(
  [string]$DependencyRoot = (Join-Path $env:TEMP 'GuildFlow-phase0-20261129'),
  [string]$KeystoreDirectory = (Join-Path $env:LOCALAPPDATA 'GuildFlow/keystores/aevum'),
  [switch]$ValidateOnly
)
$ErrorActionPreference = 'Stop'
trap {
  $diagnostic = '{"status":"FAILED","line":' + $_.InvocationInfo.ScriptLineNumber +
    ',"type":"' + $_.Exception.GetType().Name + '"}'
  try { [IO.File]::WriteAllText([IO.Path]::Combine($env:LOCALAPPDATA,'GuildFlow/wallet-setup-diagnostic.json'),$diagnostic) } catch {}
  throw
}
# Desktop PowerShell launched from a PowerShell 7 host can inherit incompatible module paths.
# Restrict this child process to its own trusted built-in modules; do not change machine policy.
if ($PSVersionTable.PSEdition -eq 'Desktop') {
  $env:PSModulePath = [IO.Path]::Combine($PSHOME, 'Modules')
}
Import-Module ([IO.Path]::Combine($PSHOME, 'Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1')) -ErrorAction Stop
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$vaultPath = [IO.Path]::GetFullPath($KeystoreDirectory)
if ($vaultPath.StartsWith($repoRoot, [StringComparison]::OrdinalIgnoreCase)) {
  throw 'Keystores must be outside the Git repository.'
}
$launcher = Join-Path $DependencyRoot 'scripts/foundry.mjs'
if (!(Test-Path -LiteralPath $launcher)) { throw 'Install the pinned Foundry dependency checkout first.' }
$castBinary = Join-Path $DependencyRoot 'node_modules/@foundry-rs/cast-win32-amd64/bin/cast.exe'
if (!(Test-Path -LiteralPath $castBinary)) { throw 'Pinned native Windows Foundry cast is missing.' }
function Invoke-PublicCast([string[]]$CastArguments) {
  # Inherit console input/error directly so PowerShell pipelines cannot intercept the hidden prompt.
  $info = New-Object Diagnostics.ProcessStartInfo
  $info.FileName = $castBinary
  $info.UseShellExecute = $false
  $info.RedirectStandardOutput = $true
  $info.RedirectStandardError = $false
  $info.RedirectStandardInput = $false
  $info.Arguments = ($CastArguments | ForEach-Object { '"' + $_.Replace('"','\"') + '"' }) -join ' '
  $child = [Diagnostics.Process]::Start($info)
  $publicOutput = $child.StandardOutput.ReadToEnd()
  $child.WaitForExit()
  if ($child.ExitCode -ne 0) { throw 'Foundry command failed; encrypted keystores are preserved.' }
  $child.Dispose()
  return $publicOutput
}
New-Item -ItemType Directory -Path $vaultPath -Force | Out-Null
$volume = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($vaultPath))
if ($volume.DriveFormat -ne 'NTFS') { throw 'Keystore storage requires an NTFS volume with Windows ACLs.' }
$ownerSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$ownerGrant = '*' + $ownerSid + ':(OI)(CI)F'
& icacls.exe $vaultPath /inheritance:r /grant:r $ownerGrant '*S-1-5-18:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Could not restrict keystore directory permissions.' }
$permissions = Get-Acl -LiteralPath $vaultPath
if (!$permissions.AreAccessRulesProtected) { throw 'Keystore directory must block inherited access.' }
$allowedSids = @($ownerSid, 'S-1-5-18')
$rules = @($permissions.Access)
foreach ($rule in $rules) {
  $sid = $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
  if ($sid -notin $allowedSids -or $rule.AccessControlType -ne 'Allow') {
    throw 'Unexpected keystore directory access rule; inspect permissions before continuing.'
  }
}
foreach ($sid in $allowedSids) {
  $full = @($rules | Where-Object {
    $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $sid -and
    ($_.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -eq
       [Security.AccessControl.FileSystemRights]::FullControl -and
    ($_.InheritanceFlags -band [Security.AccessControl.InheritanceFlags]::ContainerInherit) -ne 0 -and
    ($_.InheritanceFlags -band [Security.AccessControl.InheritanceFlags]::ObjectInherit) -ne 0
  })
  if (!$full.Count) { throw 'Required private inheritable FullControl grant is missing.' }
}
$existingFiles = @(Get-ChildItem -LiteralPath $vaultPath -File)
Write-Host ('Verified NTFS, protected ACL, current user and SYSTEM only. Existing files: '+$existingFiles.Count)
foreach ($existing in $existingFiles) {
  foreach ($rule in (Get-Acl -LiteralPath $existing.FullName).Access) {
    if ($rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin $allowedSids -or
        $rule.AccessControlType -ne 'Allow') { throw 'Existing keystore has an unsafe access rule.' }
  }
}
if ($ValidateOnly) {
  $nativeHelp = Invoke-PublicCast -CastArguments @('wallet','address','--help')
  if ($nativeHelp -notmatch 'wallet address') { throw 'Native Foundry argument forwarding failed.' }
  Write-Host 'Native Foundry argument forwarding verified without unlocking a key.'
  return
}
$Host.UI.RawUI.WindowTitle = 'GuildFlow | Aevum encrypted wallet setup | NO BROADCAST'
# Passwords are entered only into Foundry's hidden terminal prompt. Never put them in arguments/env.
Remove-Item Env:CAST_PASSWORD -ErrorAction SilentlyContinue
foreach ($name in @('ETH_PRIVATE_KEY','PRIVATE_KEY','ETH_KEYSTORE','ETH_KEYSTORE_ACCOUNT','ETH_FROM','ETH_PASSWORD','ETH_PASSWORD_FILE')) {
  Remove-Item -LiteralPath ('Env:'+$name) -ErrorAction SilentlyContinue
}
$roles = @('deployer','client','contributor-1-lead','contributor-2','contributor-3','resolver')
$wallets = @()
$cachePath = Join-Path $vaultPath 'public-addresses.json'
$cache = @()
if (Test-Path -LiteralPath $cachePath) {
  # PS 5.1 can return a JSON array as one pipeline object; avoid wrapping it in another array.
  $cache = ConvertFrom-Json -InputObject ([IO.File]::ReadAllText($cachePath))
}
Push-Location $DependencyRoot
$setupLock = $null
try {
  $setupLock = [IO.File]::Open((Join-Path $vaultPath '.wallet-setup.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
  foreach ($role in $roles) {
    $keyFile = Join-Path $vaultPath $role
    $nativeOutput = @()
    if (!(Test-Path -LiteralPath $keyFile)) {
      Write-Host "Create encrypted testnet wallet: $role. Enter a strong encryption password locally."
      $nativeOutput = @(Invoke-PublicCast -CastArguments @('wallet','new',$vaultPath,$role))
    }
    $encrypted = [IO.File]::ReadAllText($keyFile) | ConvertFrom-Json
    if (!$encrypted.crypto -or !$encrypted.crypto.ciphertext -or $encrypted.version -ne 3) {
      throw "Expected an encrypted V3 keystore for $role."
    }
    $fileDigest = (Get-FileHash -LiteralPath $keyFile -Algorithm SHA256).Hash
    $cached = @($cache | Where-Object { $_.role -eq $role -and $_.keystoreSha256 -eq $fileDigest })
    $address = [regex]::Match(($nativeOutput -join "`n"),'(?<![0-9a-fA-F])0x[0-9a-fA-F]{40}(?![0-9a-fA-F])').Value
    if (!$address -and $cached.Count -eq 1) { $address = $cached[0].address }
    if (!$address -and $encrypted.address -match '^(0x)?[0-9a-fA-F]{40}$') {
      $address = '0x' + ($encrypted.address -replace '^0x','')
    }
    if (!$address) {
      Write-Host "Unlock existing encrypted $role keystore to derive its PUBLIC address only. Do not enter a private key."
      $derived = @(Invoke-PublicCast -CastArguments @('wallet','address','--keystore',$keyFile))
      $address = [regex]::Match(($derived -join "`n"),'(?<![0-9a-fA-F])0x[0-9a-fA-F]{40}(?![0-9a-fA-F])').Value
      $derived = $null
    }
    if ($address -notmatch '^0x[0-9a-fA-F]{40}$') { throw 'Could not verify the public address; no wallet was replaced.' }
    $address = $address.ToLowerInvariant()
    $wallets += [pscustomobject][ordered]@{ role=$role; address=$address }
    $cache = @($cache | Where-Object { $_.role -ne $role }) + @([ordered]@{role=$role;address=$address;keystoreSha256=$fileDigest})
    [IO.File]::WriteAllText($cachePath,($cache | ConvertTo-Json -Depth 4)+"`n",[Text.UTF8Encoding]::new($false))
    Write-Host ("Public address verified for "+$role+": "+$address)
    $nativeOutput = $null
    $encrypted = $null
  }
} finally { if ($setupLock) { $setupLock.Dispose() }; Pop-Location }
# Arrays expose an Address() method: enumerate records explicitly rather than $wallets.address.
if (@($wallets | ForEach-Object { $_.address } | Sort-Object -Unique).Count -ne 6) {
  throw 'Wallet roles must be distinct.'
}
$publicPath = Join-Path $repoRoot 'deployments/aevum/wallets.public.json'
New-Item -ItemType Directory -Path (Split-Path $publicPath) -Force | Out-Null
$public = [ordered]@{ kind='AEVUM_PUBLIC_TEST_WALLETS'; chainId=44005; wallets=$wallets; transactions=@() }
[IO.File]::WriteAllText($publicPath,($public | ConvertTo-Json -Depth 5)+"`n",[Text.UTF8Encoding]::new($false))
$wallets | Format-Table role,address
Write-Host 'Public addresses saved. No public transaction was signed or broadcast.'
