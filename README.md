# DeepMosaics

DeepMosaics applies mosaics, estimates replacements for mosaicked areas, and transfers image styles. This source build targets offline CPU use with authorized, non-sensitive media. Restoration generates estimates and cannot authenticate original content. The application requires operator-approved Safetensors weights and a trusted SHA-256 for each model. No pretrained weights are included.

## Install and run

Use Python 3.12 x64 and uv. Run from the repository root in a standard user account.

```text
uv sync --locked --python 3.12 --no-dev
uv run --no-sync python deepmosaic.py --help
```

Example command with an operator-approved segmentation model. Substitute the hash from its provenance record.

```text
uv run --no-sync python deepmosaic.py --mode add --no_preview --media_path "reference image.png" --model_path "add-approved.safetensors" --model_sha256 SHA256_FROM_PROVENANCE --result_dir "evaluation results"
```

For video, set `DEEPMOSAICS_FFMPEG` and `DEEPMOSAICS_FFPROBE` to the absolute paths of reviewed system executables. Follow the installation guide for offline operation and use local, user-owned folders on a filesystem that supports hard links. [Windows installation and acceptance checks](docs/WINDOWS_INSTALLATION.md)

For clean mode provide `--mosaic_position_model_path` and `--mosaic_position_sha256`. For learned cleaning, also provide the generator and its hash and select `--netG` as needed. Traditional cleaning only requires the detector. Style mode uses the supplied style weights. Use `--help` for the current options.

Run the synthetic verification suite with `uv sync --locked` and `uv run --no-sync python -m pytest -q`. Upstream release instructions, translated instructions and GUI screenshots are historical. Use the current branch instructions for setup. [Test evidence](docs/TEST_REPORT.md) · [Known limitations](docs/KNOWN_LIMITATIONS.md) · [Security policy](SECURITY.md)

## License

This branch is based on HypoX64's DeepMosaics. See the upstream attribution below and the repository license. [Upstream project](https://github.com/HypoX64/DeepMosaics) · [GPL version 3 license](LICENSE)

## Acknowledgements

This code borrows heavily from [[pytorch-CycleGAN-and-pix2pix]](https://github.com/junyanz/pytorch-CycleGAN-and-pix2pix) [[Pytorch-UNet]](https://github.com/milesial/Pytorch-UNet) [[pix2pixHD]](https://github.com/NVIDIA/pix2pixHD) [[BiSeNet]](https://github.com/ooooverflow/BiSeNet) [[DFDNet]](https://github.com/csxmli2016/DFDNet) [[GFRNet_pytorch_new]](https://github.com/sonack/GFRNet_pytorch_new).

## Windows quick start

Run `pwsh -NoProfile -File scripts/install-windows.ps1 -Preflight` from the checkout after configuring reviewed FFmpeg and FFprobe paths. After reviewing tool hashes, run the installer with `-ApproveInstalledTools`. Run verification in Audit mode while connected, then Runtime mode inside the offline guest. [Commands and reports](docs/WINDOWS_ACCEPTANCE.md) · [Isolation](docs/WINDOWS_ISOLATION.md) · [Uninstall](docs/UNINSTALLATION.md)
