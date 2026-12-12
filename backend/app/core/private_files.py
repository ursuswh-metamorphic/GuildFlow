"""Local private files; fixed ACL checks, no shell interpolation or secret output."""

import os
import stat
import subprocess
import tempfile
from pathlib import Path
from uuid import uuid4


class PrivateFileError(RuntimeError):
    pass


def operator_location(path):
    target = Path(path).resolve()
    repository = Path(__file__).resolve().parents[3]
    if target.is_relative_to(repository) or target.is_relative_to(
        Path(tempfile.gettempdir()).resolve()
    ):
        raise PrivateFileError("PERSISTENT_PRIVATE_LOCATION_REQUIRED")
    return target


def _windows_directory(path, create):
    # Path travels as a process environment value, never as executable source.
    source = r"""
    $ErrorActionPreference='Stop'
    $env:PSModulePath=[IO.Path]::Combine($PSHOME,'Modules')
    $module='Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1'
    Import-Module ([IO.Path]::Combine($PSHOME,$module))
    $p=$env:GUILDFLOW_PRIVATE_FILE_TARGET
    $format=([IO.DriveInfo]::new([IO.Path]::GetPathRoot($p))).DriveFormat
    if ($format -ne 'NTFS') { throw 'NTFS_REQUIRED' }
    $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    if ($env:GUILDFLOW_PRIVATE_FILE_CREATE -eq 'true') {
      $userRule='*'+$sid+':(OI)(CI)F'
      & icacls.exe $p /inheritance:r /grant:r $userRule '*S-1-5-18:(OI)(CI)F' | Out-Null
      if ($LASTEXITCODE -ne 0) { throw 'ACL_SETUP_FAILED' }
    }
    $acl=Get-Acl -LiteralPath $p
    if (!$acl.AreAccessRulesProtected) { throw 'PRIVATE_INHERITANCE_REQUIRED' }
    $seen=@()
    foreach($r in $acl.Access) {
      $who=$r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
      if ($who -notin @($sid,'S-1-5-18') -or $r.AccessControlType -ne 'Allow') {
        throw 'UNSAFE_RULE'
      }
      if (($r.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -ne
          [Security.AccessControl.FileSystemRights]::FullControl) { throw 'MISSING_CONTROL' }
      $ci=[Security.AccessControl.InheritanceFlags]::ContainerInherit
      $oi=[Security.AccessControl.InheritanceFlags]::ObjectInherit
      if (($r.InheritanceFlags -band $ci) -eq 0 -or ($r.InheritanceFlags -band $oi) -eq 0) {
        throw 'MISSING_INHERITANCE'
      }
      $seen+=$who
    }
    if ($sid -notin $seen -or 'S-1-5-18' -notin $seen) { throw 'MISSING_PRINCIPAL' }
    Write-Output 'PRIVATE_DIRECTORY_OK'
    """
    binary = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(binary), "-NoProfile", "-NonInteractive", "-Command", source],
        env={
            **os.environ,
            "GUILDFLOW_PRIVATE_FILE_TARGET": str(path),
            "GUILDFLOW_PRIVATE_FILE_CREATE": "true" if create else "false",
        },
        capture_output=True,
        text=True,
        timeout=20,
    )
    if result.returncode or result.stdout.strip() != "PRIVATE_DIRECTORY_OK":
        raise PrivateFileError("PRIVATE_DIRECTORY_ACL_REQUIRED")


def private_directory(path, *, create=False, operator=False):
    path = Path(path)
    if path.is_symlink():
        raise PrivateFileError("PRIVATE_PATH_SYMLINK")
    target = operator_location(path) if operator else path.resolve()
    created = False
    if not target.exists() and create:
        # Parent must already exist; never recursively change existing ownership/ACLs.
        target.mkdir(mode=0o700)
        created = True
    if not target.is_dir():
        raise PrivateFileError("PRIVATE_DIRECTORY_REQUIRED")
    if os.name == "nt":
        _windows_directory(target, created)
    else:
        info = target.stat()
        if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise PrivateFileError("PRIVATE_DIRECTORY_MODE_REQUIRED")
    return target


def private_file(path):
    target = Path(path)
    if target.is_symlink() or not target.is_file():
        raise PrivateFileError("PRIVATE_FILE_REQUIRED")
    if os.name == "nt":
        # New files inherit only the verified private directory's principals.
        # Reject a pre-existing explicit permissive file ACL too.
        script = r"""
        $ErrorActionPreference='Stop'
        $env:PSModulePath=[IO.Path]::Combine($PSHOME,'Modules')
        $module='Modules/Microsoft.PowerShell.Security/Microsoft.PowerShell.Security.psd1'
        Import-Module ([IO.Path]::Combine($PSHOME,$module))
        $sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
        foreach($r in (Get-Acl -LiteralPath $env:GUILDFLOW_PRIVATE_FILE_TARGET).Access) {
          $who=$r.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
          if ($who -notin @($sid,'S-1-5-18') -or $r.AccessControlType -ne 'Allow') {
            throw 'PRIVATE_FILE_ACL_REQUIRED'
          }
        }
        Write-Output 'PRIVATE_FILE_OK'
        """
        result = subprocess.run(
            [
                str(
                    Path(os.environ["SystemRoot"])
                    / "System32/WindowsPowerShell/v1.0/powershell.exe"
                ),
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
            ],
            env={**os.environ, "GUILDFLOW_PRIVATE_FILE_TARGET": str(target)},
            capture_output=True,
            text=True,
            timeout=20,
        )
        if result.returncode or result.stdout.strip() != "PRIVATE_FILE_OK":
            raise PrivateFileError("PRIVATE_FILE_ACL_REQUIRED")
    elif target.stat().st_uid != os.geteuid() or stat.S_IMODE(target.stat().st_mode) & 0o077:
        raise PrivateFileError("PRIVATE_FILE_MODE_REQUIRED")
    return target


def atomic_private_file(path, data):
    """Exclusive publication; never overwrite any existing backup, DB or key."""
    target = Path(path)
    temporary = target.with_name("." + target.name + "." + uuid4().hex + ".partial")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        # Atomic hard-link publication has exclusive-create semantics on NTFS/POSIX.
        os.link(temporary, target)
        if os.name != "nt":
            directory = os.open(target.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        temporary.unlink(missing_ok=True)
    return target
