#Requires -Version 7.4
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param([switch]$RemoveProjectEnvironment)
. (Join-Path $PSScriptRoot 'windows-common.ps1')

try {
    Assert-Windows
    Assert-LocalPath $InstallRoot
    if (-not (Test-Path -LiteralPath $InstallRoot)) {
        Write-Host 'No project-owned Windows environment found.'
        exit 0
    }
    Assert-OwnedInstall
    foreach ($entry in Get-ChildItem -LiteralPath $InstallRoot -Force) {
        if (($entry.Name -ceq 'environment' -and $entry.PSIsContainer) -or
            ($entry.Name -ceq '.deepmosaics-owner' -and -not $entry.PSIsContainer)) { continue }
        throw "Unexpected installation entry: $($entry.FullName)"
    }
    if (Test-Path -LiteralPath $EnvironmentPath) {
        $allowed = @('Scripts', 'Lib', 'Include', 'share', 'pyvenv.cfg', 'CACHEDIR.TAG', '.gitignore', '.lock', '.uv')
        foreach ($entry in Get-ChildItem -LiteralPath $EnvironmentPath -Force) {
            if ($entry.Name -notin $allowed) { throw "Unexpected virtual environment entry: $($entry.FullName)" }
        }
    }
    Assert-OwnedTree $InstallRoot
    Write-Host "Proposed removal: $InstallRoot"
    if (-not $RemoveProjectEnvironment) {
        Write-Host 'Preview only. Use -RemoveProjectEnvironment to request removal.'
        exit 0
    }
    if ($PSCmdlet.ShouldProcess($InstallRoot, 'Remove only the validated project environment')) {
        Assert-OwnedTree $InstallRoot
        Remove-Item -LiteralPath $InstallRoot -Recurse -Force -Confirm:$false
    }
    exit 0
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
