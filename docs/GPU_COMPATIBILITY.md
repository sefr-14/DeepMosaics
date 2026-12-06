# AMD Radeon RX 7700 XT on Windows 11

No AMD driver or GPU backend was installed in the cloud environment. The verified path is CPU. Hardware acceptance remains open.

| Backend | Evidence and dependency requirements | Assessment |
|---|---|---|
| AMD PyTorch on Windows | AMD's matrix lists Windows 11, Python 3.12, ROCm 7.2.1 components and PyTorch 2.9. The GPU table names RX 7700 without the XT suffix and includes gfx1101. AMD’s setup lists driver 26.2.2, Torch 2.9.1 and Torchvision 0.24.1. | Exact RX 7700 XT support is unconfirmed from this table. The published Torch build also predates the selected CPU security baseline. A user-scope virtual environment cannot supply a required graphics driver. |
| Microsoft PyTorch with DirectML | Microsoft documents native Windows and DirectX 12 in public preview. PyPI has a Windows cp312 wheel for `torch-directml 0.2.5.dev240914` requiring Torch 2.4.1 and Torchvision 0.19.1. | Incompatible with the locked CPU pair. Torch 2.4.1 is in the affected range of CVE-2025-32434. No integration attempted. |
| ONNX Runtime DirectML | `onnxruntime-directml 1.24.4` has a Windows AMD64 cp312 wheel. Its execution provider requires DirectML and a supported DirectX 12 adapter. | Separate audited inference runtime and offline graph export would be required. Operator and accuracy coverage on this device are unverified. |

Sources reviewed 2026-12-05. [AMD support matrix](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html) · [AMD install requirements](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installrad/windows/install-pytorch.html) · [Microsoft DirectML](https://learn.microsoft.com/en-us/windows/ai/directml/pytorch-windows) · [DirectML package metadata](https://pypi.org/project/torch-directml/) · [ONNX Runtime DirectML provider](https://onnxruntime.ai/docs/execution-providers/DirectML-ExecutionProvider.html) · [Windows wheel metadata](https://pypi.org/project/onnxruntime-directml/)

If current official support and security requirements align, use a separate backend environment and explicit device selection. Keep checkpoint verification on CPU and move initialized models to the selected device. Retain the existing media and output boundary. For ONNX, export only from reviewed code and approved locally loaded weights. Check graph and operator support before accepting an export.

Physical acceptance requires confirming the exact device ID, AMD documentation and signed driver, then checking CPU/GPU numeric agreement, representative architecture coverage, bounded VRAM, sustained short video, offline execution, errors on unsupported operations, preservation of input and cleanup. Record installed versions, CPU and GPU task durations and peak memory.
