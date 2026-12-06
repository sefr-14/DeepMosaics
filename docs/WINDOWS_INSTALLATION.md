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
- [ ] Install dev tooling with `uv sync --locked`, set `$env:DEEPMOSAICS_REQUIRE_FFMPEG = '1'`, then run `uv run --no-sync python -m pytest -q`.
- [ ] Disconnect network access after syncing. Repeat the suite and inspect for attempted egress.
- [ ] Process synthetic Unicode filenames containing spaces and legal shell metacharacters, with and without audio. Check the output stream, original SHA-256 and scratch cleanup.
- [ ] Repeat against an existing result. Verify a nonzero exit and identical existing output hash. Test traversal, a junction and an alternate stream path in a disposable workspace.
- [ ] Check absence of runtime writes outside expected output and scratch locations. Inspect local debug diagnostics separately.
- [ ] Try malformed timing, an unsupported legacy weight filename, and an incorrect digest. Verify controlled refusal.
- [ ] Run optional OpenCV preview using a synthetic clip if preview is required. Validate the authorized pretrained model separately if one has since been approved.

Linux execution cannot establish Windows filesystem semantics, FFmpeg packaging, preview behavior or AMD compatibility.
