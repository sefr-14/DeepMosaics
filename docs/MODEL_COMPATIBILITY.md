# Checkpoint compatibility and CPU measurements

Baseline master was `13be032cbf40397c312e3a8c8e757a9e74a88fac`, the PR #2 merge commit. The workspace used Linux x86-64, Python 3.12.14, Torch 2.15.0+cpu and one intra-op thread on a shared AMD EPYC 9V45 host. The owner separately reported the physical Windows 11 baseline with Python 3.12.10, Torch 2.15.0 CPU, Torchvision 0.29.1 CPU, OpenCV 5.1.0, Safetensors 0.8.0 and FFmpeg 9.1. That baseline had 28 passes, one symbolic-link privilege skip, zero failures, and no known dependency vulnerabilities. It predates these checkpoint round trips.

## Loader requirements

- A local `.safetensors` file must have an independently approved 64-digit SHA-256 digest. The verifier reads a bounded buffer, checks its digest before parsing, caps the header at 4 MiB, and caps file size relative to the target architecture's tensor bytes. It checks exact state-dict keys, shapes, dtypes and finite floating-point values before strict loading. Symlinks and reparse points are rejected by the local-path checks. The detector and generator each require their own approval.
- Supply the state dict for the exact constructor, using plain tensor keys. Wrapper objects, historical DataParallel prefixes and obsolete normalization-state keys are not accepted. BiSeNet exposes shared-storage aliases in its state dict, so the synthetic writer clones entries to preserve the full expected key set. No assumptions were made about the actual keys of any legacy release.
- The ROI and mosaic detector roles use the same BiSeNet architecture with one output class and ResNet-18 context. They use different weight paths and digest flags. An unsupported role now raises before constructing a random model.
- For clean mode, select `--netG HD`, `resnet_9blocks`, `unet_128`, `unet_256` or `video` for the approved generator. The per-frame runner processes a square ROI at 512, 128, 128 or 256 pixels respectively. The video runner uses five RGB frames at 256×256 and a previous prediction. Style mode uses the separate instance-normalized ResNet-9 constructor. RGB style is three-channel. Grayscale edge style needs one input channel and the corresponding `--preprocess edges` configuration.
- Approved hashes establish an artifact's identity. Rights, publisher, semantics and lineage remain external evidence. Parser limits constrain file loading. Applications still need memory, CPU and decoder isolation for adversarial inputs. [Provenance](MODEL_PROVENANCE.md)

## Measured synthetic round trips

Each case runs in a fresh Python process using deterministic locally initialized weights. It saves fresh Safetensors, hashes the file, loads via the actual application constructor, compares the reloaded forward tensor values exactly with the original in-memory model, and checks shape and finiteness. Reported loader time includes architecture initialization and digest/schema verification. Forward timing is the median of three tensor-only forwards after warm-up. Linux peak RSS is the process high-water mark from `os.wait4` and includes imports, synthetic model creation, serialization and inference. These are fixture measurements and exclude CLI, decoding, clips, simultaneous models and OS overhead.

| Case | Input | Weight bytes | Load s | Median forward s | Peak RSS MiB | Exit |
|---|---|---:|---:|---:|---:|---:|
| ROI BiSeNet | 1×3×360×360 | 94,426,880 | 0.1792 | 0.0791 | 575 | 0 |
| Mosaic BiSeNet | 1×3×360×360 | 94,426,880 | 0.1765 | 0.0690 | 576 | 0 |
| U-Net-128 | 1×3×128×128 | 167,355,436 | 0.4374 | 0.0491 | 873 | 0 |
| U-Net-256 | 1×3×256×256 | 217,705,212 | 0.6061 | 0.1040 | 1,017 | 0 |
| ResNet-9 clean | 1×3×128×128 | 45,589,196 | 0.1706 | 0.1122 | 465 | 0 |
| pix2pixHD | 1×3×512×512 | 729,778,460 | 2.3708 | 2.4825 | 2,494 | 0 |
| RGB style | 1×3×512×512 | 45,517,260 | 0.1174 | 2.2555 | 615 | 0 |
| Edge style | 1×1×512×512 | 45,492,172 | 0.1141 | 2.2442 | 610 | 0 |
| BVDNet | 1×3×5×256×256 plus prior | 106,863,684 | 0.5589 | 0.7881 | 783 | 0 |

Reproduce a selected row with `python -m pytest -qs "tests/test_model_compatibility.py::test_synthetic_checkpoint_roundtrip[HD]"`. On Linux wrap each separate invocation with a peak RSS measuring process, such as GNU time where installed. All nine measured subprocesses exited 0. The test suite also rejects an unsupported BiSeNet checkpoint role. For planning, allow more than the measured 2.44 GiB process peak for the HD round trip alone and additional memory for the detector, decoded media, OS and concurrent activity. HD's fixture requires about 696 MiB of temporary disk space for its checkpoint. The original catalogue's RAM claim applies to its historical setup. Measure peak working set and total media latency again on the intended Windows machine before selecting operational limits.
