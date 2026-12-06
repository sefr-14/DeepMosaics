# Decision log

| Decision | Reason | Remaining work |
|---|---|---|
| Require Safetensors plus an independently approved SHA-256 per model | Avoid pickle and make approval explicit. Strict schema preserves architecture assumptions. | Establish upstream model provenance or produce approved weights separately. |
| Keep CPU in a locked, isolated Python 3.12 environment | Known compatible wheels from the official CPU index avoid backend-specific dependency negotiation. | Validate Windows and revisit GPU when official support and dependencies align. |
| Use FFmpeg and FFprobe as external reviewed tools | Allow the operator to select patched builds and avoid shipping binaries. | Windows binary and dependency acceptance. |
| Use per-clip scratch and atomic no-clobber publication | Avoid stale resume state and prevent output races from overwriting an existing result. | Windows junction, antivirus and filesystem tests. |
| Remove the Flask helper and destructive cleanup utility | Neither belongs to an offline evaluator surface. | Review historical external artifacts only if separately authorized. |
| Retain training code and the native prototype separately from the runtime | Preserve upstream scope and attribution. Training has optional dependencies and explicit local VGG19 weights. | End-to-end training, native build, and historical third-party license inventory are unverified. |
