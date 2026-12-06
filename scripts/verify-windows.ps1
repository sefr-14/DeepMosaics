#Requires -Version 7.2
[CmdletBinding()]
param(
    [ValidateSet('Runtime', 'Audit')][string]$Mode = 'Runtime',
    [string]$Ffmpeg = $env:DEEPMOSAICS_FFMPEG,
    [string]$Ffprobe = $env:DEEPMOSAICS_FFPROBE,
    [string]$FfmpegSha256,
    [string]$FfprobeSha256,
    [string]$ReportRoot
)
. (Join-Path $PSScriptRoot 'windows-common.ps1')
$report = [ordered]@{
    mode = $Mode
    time_utc = [DateTime]::UtcNow.ToString('o')
    environment = if ($env:GITHUB_ACTIONS -eq 'true') { 'hosted-ci' } else { 'operator-run' }
    os = [Environment]::OSVersion.VersionString
    architecture = [Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString()
    project_environment = $EnvironmentPath
    packages = $null
    tools = @()
    checks = [Collections.Generic.List[object]]::new()
    result = 'failed'
}
function Add-Check([string]$Name, [string]$Status, [string]$Detail) {
    $report.checks.Add([pscustomobject]@{name = $Name; status = $Status; detail = $Detail})
}

$destination = $null
$exitCode = 1
try {
    Assert-Windows
    if (-not $ReportRoot) { $ReportRoot = Join-Path $ProjectRoot 'windows-acceptance-reports' }
    Assert-LocalPath $ReportRoot
    $null = New-Item -Path $ReportRoot -ItemType Directory -Force
    $candidate = Join-Path $ReportRoot ("$Mode-" + [guid]::NewGuid().ToString('N'))
    $null = New-Item -Path $candidate -ItemType Directory
    $destination = $candidate

    Add-Check 'Windows x64' 'passed' $report.os
    Assert-OwnedInstall
    $pythonExe = Join-Path $EnvironmentPath 'Scripts\python.exe'
    Assert-LocalPath $pythonExe
    $metadata = @'
import importlib.metadata as md
import json
from pathlib import Path
import struct
import sys
assert sys.version_info[:2] == (3, 12) and struct.calcsize("P") == 8, "Expected Python 3.12 x64"
assert sys.prefix != sys.base_prefix and Path(sys.prefix).samefile(Path(sys.argv[1])), "Wrong virtual environment"
packages = {name: md.version(name) for name in ("torch", "torchvision", "opencv-python", "safetensors")}
packages["python"] = sys.version.split()[0]
print(json.dumps(packages))
'@
    $report.packages = (Invoke-Tool $pythonExe @('-I', '-c', $metadata, $EnvironmentPath)) | ConvertFrom-Json
    Add-Check 'Python and project virtual environment' 'passed' $report.packages.python

    if ($Mode -eq 'Audit') {
        Add-Check 'Synthetic runtime' 'skipped' 'Run Runtime separately with network isolation.'
        Invoke-Tool $pythonExe @('-I', '-m', 'pip_audit', '--strict', '--vulnerability-service', 'osv', '--format', 'json', '--output', (Join-Path $destination 'dependency-audit.json'))
        Add-Check 'Online dependency audit' 'passed' 'See dependency-audit.json.'
    } else {
        Add-Check 'Online dependency audit' 'skipped' 'Run Audit separately on a connected system.'
        Add-Check 'OS egress isolation' 'unverified' 'Record guest network isolation separately. Runtime does not change or attest OS settings.'
        if (-not $FfmpegSha256) { $FfmpegSha256 = $FfmpegPin }
        if (-not $FfprobeSha256) { $FfprobeSha256 = $FfprobePin }
        $report.tools = @(Get-MediaTools $Ffmpeg $Ffprobe $FfmpegSha256 $FfprobeSha256 -Run)
        Add-Check 'FFmpeg and FFprobe provenance hashes' 'passed' 'Matches expected executable digests.'
        $xmlPath = Join-Path $destination 'pytest.xml'
        $previous = @($env:DEEPMOSAICS_FFMPEG, $env:DEEPMOSAICS_FFPROBE)
        Push-Location -LiteralPath $ProjectRoot
        try {
            $env:DEEPMOSAICS_FFMPEG = $report.tools[0].path
            $env:DEEPMOSAICS_FFPROBE = $report.tools[1].path
            & $pythonExe -m pytest -q -ra -p no:cacheprovider "--junitxml=$xmlPath"
            $testExit = $LASTEXITCODE
        } finally {
            Pop-Location
            $env:DEEPMOSAICS_FFMPEG = $previous[0]
            $env:DEEPMOSAICS_FFPROBE = $previous[1]
        }
        if (Test-Path -LiteralPath $xmlPath) {
            [xml]$suite = Get-Content -LiteralPath $xmlPath -Raw
            foreach ($case in $suite.SelectNodes('//testcase')) {
                $status = 'passed'
                $detail = ''
                if ($node = $case.SelectSingleNode('./failure|./error')) {
                    $status = 'failed'
                    $detail = $node.GetAttribute('message')
                } elseif ($node = $case.SelectSingleNode('./skipped')) {
                    $status = 'skipped'
                    $detail = $node.GetAttribute('message')
                }
                Add-Check $case.GetAttribute('name') $status $detail
            }
        }
        if ($testExit -ne 0) { throw "Mandatory regression suite failed (pytest exit $testExit)." }
        Add-Check 'Regression suite' 'passed' 'See pytest.xml for cases and skips.'
    }
    Add-Check 'Physical Windows 11 acceptance' 'unverified' 'Complete the documented physical-host checklist.'
    $report.result = 'passed'
    $exitCode = 0
} catch {
    Add-Check 'Acceptance failure' 'failed' $_.Exception.Message
    [Console]::Error.WriteLine($_.Exception.Message)
} finally {
    if ($destination) {
        $report | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $destination 'acceptance.json') -Encoding utf8
        $lines = @("DeepMosaics $Mode acceptance: $($report.result)", "OS: $($report.os)", "Architecture: $($report.architecture)", "Environment: $($report.project_environment)")
        if ($report.packages) { $lines += ($report.packages | Format-List | Out-String).Trim() }
        foreach ($tool in $report.tools) { $lines += "$($tool.version) | $($tool.path) | SHA-256 $($tool.sha256)" }
        foreach ($check in $report.checks) { $lines += "[$($check.status)] $($check.name) $($check.detail)" }
        $lines | Set-Content -LiteralPath (Join-Path $destination 'acceptance.txt') -Encoding utf8
        $lines | Write-Host
        Write-Host "Reports: $destination"
    }
}
exit $exitCode
