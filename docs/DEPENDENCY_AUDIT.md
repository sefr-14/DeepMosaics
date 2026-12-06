# Dependency audit

Reviewed 2026-12-05. Python is constrained to 3.12. `uv.lock` resolves 65 packages including the project across Windows AMD64 and Linux x86-64. It records source indexes, versions and artifact SHA-256 hashes. CPU Torch and Torchvision resolve exclusively from the official PyTorch CPU index. Remaining distributions resolve from PyPI. This record includes runtime, optional training, developer tooling and platform-specific transitives.

| Previous dependency | Selected version | Role and rationale |
|---|---|---|
| PyTorch 1.7.1 | 2.15.0+cpu | Supported Python 3.12 CPU wheels. Compatible Torchvision wheel was resolved and imported with it. |
| Torchvision 0.8.2 | 0.29.1+cpu | Transforms and VGG19 architecture. Index metadata requires the selected Torch version. |
| NumPy 1.19.3 | 2.5.5 | Tensor and image arrays. Synthetic tests ran on this version. |
| OpenCV 4.5.1.48 | 5.1.0.95 | Image decoding and encoding, processing, optional local previews. |
| No prior equivalent | Safetensors 0.8.0 | Bounded, typed checkpoint format without invoking pickle. |
| Matplotlib 3.3.2 | 3.11.2, training extra | Training plots. |
| TensorboardX 2.2 | 2.6.5, training extra | Local training logs. |
| Scikit-image 0.17.2 | 0.26.0, training extra | Training similarity metric updated to the channel-axis API. |
| No prior equivalent | Bandit 1.9.4, pip-audit 2.10.1, Pytest 9.2.0, Ruff 0.17.6 | Development group only. Semgrep 1.188.0 ran in a separate tool environment. |

PyTorch transitives supply locking, templates, numerical/symbolic helpers, packaging and filesystem abstractions. Torchvision also uses Pillow. Training pulls imaging, plotting and protobuf packages. Development tooling pulls HTTP, certificate, audit metadata and pytest infrastructure. Exact platform selectors, dependencies and artifact hashes are in `uv.lock`. No legacy pins or Flask package are required.

PyTorch advisories checked against published affected ranges include CVE-2025-32434 (2.5.1 and earlier), CVE-2026-24747 (2.9.1 and earlier), and GHSA-v32g-mr63-3j83 (2.14.x issue, advisory lists 2.15.0 as patched). The evaluator never calls PyTorch checkpoint deserialization. [CVE-2025-32434](https://github.com/pytorch/pytorch/security/advisories/GHSA-53q9-r3pm-6pq6) · [CVE-2026-24747](https://github.com/pytorch/pytorch/security/advisories/GHSA-63cw-57p8-fm3p) · [GHSA-v32g-mr63-3j83](https://github.com/pytorch/pytorch/security/advisories/GHSA-v32g-mr63-3j83)

OSV audited the Linux environment including developer packages and the training extra. PyPI audited normalized public versions of every index package in the lock, including Windows-only entries, because strict installed-package scanning fails to find `+cpu` builds on PyPI. Both completed with no known vulnerabilities reported. Normalizing advisory version labels does not modify the lock, install packages, or verify platform-specific wheel internals. These checks cover published package records. External FFmpeg, OS libraries, bundled native libraries and Semgrep's separate tool environment are outside the project lock audit. [Test report](TEST_REPORT.md) · [FFmpeg security advisories](https://ffmpeg.org/security.html)
