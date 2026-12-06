Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$InstallRoot = Join-Path $ProjectRoot '.deepmosaics-windows-venv'
$EnvironmentPath = Join-Path $InstallRoot 'environment'
$OwnerMarker = Join-Path $InstallRoot '.deepmosaics-owner'
$OwnerToken = 'DeepMosaics Windows project environment v1'
$FfmpegPin = '3256173f3f8bffd7df12227c68adf68025edb1832273a9530688a7bb1ed8edec'
$FfprobePin = 'f0d36ecbbdd3bcfac3efa078c96c7271c2e68b3810595552ac3b7f17e9a65c52'

function Assert-Windows {
    $build = [Environment]::OSVersion.Version.Build
    if (-not $IsWindows -or [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64' -or $build -lt 22000) {
        throw 'Requires PowerShell 7.4 or later on Windows x64, Windows 11 or hosted Windows Server 2025.'
    }
    Assert-LocalPath $ProjectRoot
}

function Assert-LocalPath([string]$Path) {
    if ($Path -notmatch '^[A-Za-z]:[\\/]' -or $Path.Substring(2).Contains(':') -or
        ($Path -split '[\\/]') -contains '..') {
        throw "Expected an absolute local drive path: $Path"
    }
    $root = [IO.Path]::GetPathRoot($Path)
    if ([IO.DriveInfo]::new($root).DriveType -ne [IO.DriveType]::Fixed) {
        throw "Use a fixed local drive: $Path"
    }
    $current = $root
    foreach ($part in ($Path.Substring($root.Length) -split '[\\/]')) {
        if (-not $part) { continue }
        if ($part -match '[. ]$|^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)') {
            throw "Windows device names and ambiguous path components are disallowed: $Path"
        }
        $current = Join-Path $current $part
        try { $item = Get-Item -LiteralPath $current -Force -ErrorAction Stop }
        catch [System.Management.Automation.ItemNotFoundException] { continue }
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Links and reparse points are disallowed: $current"
        }
    }
}

function Get-Tool([string]$Name, [string]$Path, [string]$Expected, [string]$VersionArgument) {
    if (-not $Path) {
        if ($Name -eq 'python') {
            $registered = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
            if (Test-Path -LiteralPath $registered -PathType Leaf) { $Path = $registered }
        }
        if (-not $Path) {
            $command = Get-Command "$Name.exe" -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($command) { $Path = $command.Source }
        }
    }
    if (-not $Path) { throw "Missing $Name. Ask the owner to approve and install a reviewed prerequisite separately." }
    Assert-LocalPath $Path
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf) -or [IO.Path]::GetFileName($Path) -ine "$Name.exe") {
        throw "Expected a local $Name.exe file."
    }
    $hash = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($Expected -and $hash -ine $Expected) { throw "SHA-256 mismatch for $Name at $Path" }
    $version = (Get-Item -LiteralPath $Path).VersionInfo.ProductVersion
    if ($VersionArgument) {
        $version = @(Invoke-Tool $Path @($VersionArgument))[0]
        if ($Name -eq 'uv' -and $version -notmatch '^uv 0\.13\.9(\s|$)') { throw 'Expected uv 0.13.9.' }
        if ($Name -in @('ffmpeg', 'ffprobe') -and $version -notmatch "^$Name version \S+") {
            throw "Could not verify the reported version of $Name."
        }
    }
    [pscustomobject]@{ name = $Name; path = $Path; sha256 = $hash; version = $version }
}

function Invoke-Tool([string]$Path, [string[]]$Arguments) {
    Push-Location -LiteralPath (Split-Path -Parent $Path)
    try {
        & $Path @Arguments
        if ($LASTEXITCODE -ne 0) { throw "$([IO.Path]::GetFileName($Path)) exited with code $LASTEXITCODE." }
    } finally { Pop-Location }
}

function Assert-OwnedInstall {
    Assert-LocalPath $InstallRoot
    Assert-LocalPath $OwnerMarker
    Assert-LocalPath $EnvironmentPath
    if (-not (Test-Path -LiteralPath $OwnerMarker -PathType Leaf) -or
        (Get-Content -LiteralPath $OwnerMarker -Raw).Trim() -cne $OwnerToken) {
        throw "Installation ownership marker missing or invalid: $InstallRoot"
    }
}

function Get-MediaTools([string]$Ffmpeg, [string]$Ffprobe, [string]$FfmpegSha256, [string]$FfprobeSha256, [switch]$Run) {
    $flag = if ($Run) { '-version' } else { '' }
    Get-Tool 'ffmpeg' $Ffmpeg $FfmpegSha256 $flag
    Get-Tool 'ffprobe' $Ffprobe $FfprobeSha256 $flag
}

function Assert-OwnedTree([string]$Root) {
    Assert-LocalPath $Root
    foreach ($entry in Get-ChildItem -LiteralPath $Root -Force) {
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Unexpected link or reparse point: $($entry.FullName)"
        }
        if ($entry.PSIsContainer) { Assert-OwnedTree $entry.FullName }
    }
}
