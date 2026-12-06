# Windows acceptance

Use PowerShell 7.2+ from the project checkout on Windows 11 x64. Review prerequisite binaries before executing them. The scripts detect Python 3.12 and uv 0.13.9 or accept absolute executable paths. Gyan FFmpeg 9.0.2 Essentials is pinned by default. For another reviewed build, supply its independently approved `-FfmpegSha256` and `-FfprobeSha256` to installation and runtime verification. Preflight hashes files and reports version metadata where available without running the candidate executables.

```powershell
$env:DEEPMOSAICS_FFMPEG = 'C:\Reviewed Tools\FFmpeg\bin\ffmpeg.exe'
$env:DEEPMOSAICS_FFPROBE = 'C:\Reviewed Tools\FFmpeg\bin\ffprobe.exe'
pwsh -NoProfile -File scripts/install-windows.ps1 -Preflight
pwsh -NoProfile -File scripts/install-windows.ps1 -ApproveInstalledTools
pwsh -NoProfile -File scripts/verify-windows.ps1 -Mode Audit
```

After disabling guest networking as described in the isolation guide, run the runtime phase from the guest checkout. To install using an already staged approved uv cache, add `-Offline` to the installation command.

```powershell
pwsh -NoProfile -File scripts/verify-windows.ps1 -Mode Runtime
```

Each phase exits 0 when its required checks pass and 1 on validation, scan, or test failure. It writes `acceptance.txt` and `acceptance.json` in a unique directory under `windows-acceptance-reports`. Runtime includes `pytest.xml`. Audit includes the scanner's JSON when available. An early failure before report storage is established is reported on stderr. The report identifies the phase, platform, environment, versions, relevant hashes and each case's status. A skip for unavailable symlink or junction privileges is visible. FFmpeg-dependent cases are mandatory. The runtime records OS network isolation and physical acceptance as unverified because a test process cannot attest either.

## Physical Windows 11 checks

1. Confirm the exact OS build, standard-account context and isolated guest settings. Check that no personal folders, credentials, integrations, or unrelated host drives are accessible. Record the approved tool source and hashes from preflight.
2. Install in the guest and run the connected audit phase. Disconnect the guest network, run Runtime, and retain both reports. Re-run installation using an approved prepopulated cache with `-Offline` if offline installation is part of acceptance.
3. The runtime covers synthetic image and video add-mode processing, stream types, spaces, Unicode and shell metacharacters, overwrite refusal, original byte preservation, cleanup, checkpoint restrictions, and link/junction rejection where permitted. Record any privilege-related skips. If desktop preview is required, assess it separately with synthetic data in the isolated guest.
4. Run uninstall preview and confirm its scope. When the environment is no longer needed, exercise the documented confirmation and check that input, results and reports remain available.

Hosted Windows Server runner evidence verifies automation against a controlled x64 fixture environment. The steps above require the project owner's physical Windows 11 system or an isolated guest running on it. [Isolation](WINDOWS_ISOLATION.md) · [Uninstallation](UNINSTALLATION.md)
