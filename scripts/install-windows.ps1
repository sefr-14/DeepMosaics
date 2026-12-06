#Requires -Version 7.2
[CmdletBinding()]
param(
    [switch]$Preflight,
    [switch]$Offline,
    [switch]$ApproveInstalledTools,
    [string]$Python,
    [string]$Uv,
    [string]$Ffmpeg = $env:DEEPMOSAICS_FFMPEG,
    [string]$Ffprobe = $env:DEEPMOSAICS_FFPROBE,
    [string]$FfmpegSha256,
    [string]$FfprobeSha256
)
. (Join-Path $PSScriptRoot 'windows-common.ps1')
try {
    Assert-Windows
    if ($FfmpegSha256 -eq '') { $FfmpegSha256 = $FfmpegPin }
    if ($FfprobeSha256 -eq '') { $FfprobeSha256 = $FfprobePin }
    $pythonTool = Get-Tool 'python' $Python '' ''
    $uvTool = Get-Tool 'uv' $Uv '' ''
    $media = @(Get-MediaTools $Ffmpeg $Ffprobe $FfmpegSha256 $FfprobeSha256)
    if (Test-Path -LiteralPath $InstallRoot) { Assert-OwnedInstall }
    @($pythonTool, $uvTool) + $media | Format-List | Out-Host
    Write-Host "Planned action: sync the existing lock to $EnvironmentPath (offline: $Offline)."
    Write-Host 'System prerequisites are discovered only. Review their hashes before running installation.'
    if ($Preflight) { exit 0 }

    if (-not $ApproveInstalledTools) { throw 'Review the preflight paths and hashes, then pass -ApproveInstalledTools.' }
    $version = Invoke-Tool $pythonTool.path @('-I', '-c', 'import struct,sys; print(f"{sys.version_info.major}.{sys.version_info.minor} {struct.calcsize(chr(80))*8}")')
    if ($version -ne '3.12 64') { throw "Expected Python 3.12 x64. Found $version." }
    $null = Get-Tool 'uv' $uvTool.path $uvTool.sha256 '--version'
    $null = Get-MediaTools $media[0].path $media[1].path $FfmpegSha256 $FfprobeSha256 -Run
    if (-not (Test-Path -LiteralPath $InstallRoot)) {
        $null = New-Item -ItemType Directory -Path $InstallRoot
        [IO.File]::WriteAllText($OwnerMarker, $OwnerToken)
    }
    Assert-OwnedInstall
    Assert-OwnedTree $InstallRoot
    $previous = $env:UV_PROJECT_ENVIRONMENT
    try {
        $env:UV_PROJECT_ENVIRONMENT = $EnvironmentPath
        $options = @('sync', '--project', $ProjectRoot, '--locked', '--python', $pythonTool.path, '--no-managed-python', '--no-python-downloads', '--link-mode', 'copy')
        if ($Offline) { $options += '--offline' }
        Invoke-Tool $uvTool.path $options
    } finally { $env:UV_PROJECT_ENVIRONMENT = $previous }
    Write-Host "Installed: $EnvironmentPath"
    exit 0
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
