# Windows installation and acceptance

Use Windows 11 x64, a standard user account, Python 3.12 x64 and an approved uv executable. Use a local NTFS checkout, scratch directory and output directory. Provide approved FFmpeg and FFprobe builds from a trusted distributor for video. Verify their provenance, file hashes and current security status separately. Package installation initially uses trusted indexes. The project venv keeps the existing user Python installations unchanged.

```powershell
uv sync --locked --python 3.12 --no-dev
$env:DEEPMOSAICS_FFMPEG = 'C:\Reviewed Tools\ffmpeg.exe'
$env:DEEPMOSAICS_FFPROBE = 'C:\Reviewed Tools\ffprobe.exe'
uv run --no-sync python deepmosaic.py --help
```

Run the README example using operator-approved Safetensors in a local private path. For fully offline installation, pre-populate the uv cache with the exact locked Windows artifacts on a connected Windows staging environment and transfer the reviewed cache. Use the same uv version and Python platform and run `uv sync --offline --locked --python 3.12 --no-dev` on the offline account. The offline cache transfer procedure still requires Windows acceptance. Use `uv run --no-sync` after setup.

## Manual acceptance

- [ ] Confirm a standard account, a fresh local checkout and the x64 Python 3.12 project interpreter. Record the Python, Torch, Torchvision, OpenCV and FFmpeg versions.
- [ ] Use reviewed FFmpeg and FFprobe from a path containing spaces. Set the two executable paths explicitly.
- [ ] Install dev tooling with `uv sync --locked`, then run `uv run --no-sync python -m pytest -q -ra`. The media tests fail if required tools are missing.
- [ ] Disconnect network access after syncing. Repeat the suite and inspect for attempted egress.
- [ ] Process synthetic Unicode filenames containing spaces and legal shell metacharacters, with and without audio. Check the output stream, original SHA-256 and scratch cleanup.
- [ ] Repeat against an existing result. Verify a nonzero exit and identical existing output hash. Test traversal, a junction and an alternate stream path in a disposable workspace.
- [ ] Check absence of runtime writes outside expected output and scratch locations. Inspect local debug diagnostics separately.
- [ ] Try malformed timing, an unsupported legacy weight filename, and an incorrect digest. Verify controlled refusal.
- [ ] Run optional OpenCV preview using a synthetic clip if preview is required. Validate the authorized pretrained model separately if one has since been approved.

Linux execution cannot establish Windows filesystem semantics, FFmpeg packaging, preview behavior or AMD compatibility.


## Hosted Windows test provenance

The Windows runner uses Gyan's 9.0.2 Essentials x64 release. FFmpeg's site lists Gyan as a Windows build distributor. The publisher's checksum, GitHub release asset digest, Microsoft's WinGet package manifest and the downloaded archive agreed on SHA-256 `60f467265b1e312373dbcd92200c2618a74850f98d3d078e94296bb3fa2047ba`. CI also pins the hashes of `ffmpeg.exe` and `ffprobe.exe` calculated from that archive and sets their absolute paths. It fails on missing tools, download errors, hash mismatch, or failed version commands. This is a CI pin for synthetic media. Physical acceptance still requires a reviewed installation and current security review. [FFmpeg distributors](https://ffmpeg.org/download.html) · [Gyan archive checksum](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.zip.sha256) · [Release metadata](https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2) · [WinGet manifest](https://github.com/microsoft/winget-pkgs/blob/master/manifests/g/Gyan/FFmpeg/Essentials/9.0.2/Gyan.FFmpeg.Essentials.installer.yaml)

## Project-scoped PowerShell installation

Use the [Windows acceptance quick start](WINDOWS_ACCEPTANCE.md) for PowerShell preflight, installation, online auditing, and offline runtime checks. The installer detects existing x64 Python 3.12 and uv 0.13.9, or accepts `-Python` and `-Uv` absolute paths. It reports metadata and hashes without executing candidates during preflight. Review prerequisite provenance and pass `-ApproveInstalledTools` for installation. Missing tools require the owner's separate approval and installation. The scripts never modify global PATH, registry, execution policy, Windows features or firewall rules. The separate project environment is `.deepmosaics-windows-venv/environment`. [Removal](UNINSTALLATION.md)
