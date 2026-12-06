# Threat model

The evaluator protects original media, model identity, local user files, and outputs. The operator invokes a local CLI under a standard account, explicitly selects the model and media, and controls the scratch and output roots. Use only authorized, non-sensitive references. An input file can still be malformed, mislabeled, or unexpectedly large.

| Boundary | Control | Residual risk |
|---|---|---|
| Model producer to inference | Approved SHA-256, bounded bytes, Safetensors, exact state-dict names, shapes and dtypes, finite floats | A trusted producer can still supply incorrect weights. A digest does not establish authorship or license. |
| Media to native decoders | Local file path, input limits, forced video demuxer, file protocol whitelist, MOV external references disabled, bounded clips and subprocess timeouts | Decoders remain native code. Size checks and timeouts are not process isolation or comprehensive allocation limits. |
| CLI to local filesystem | Refuse existing symlinks and reparse points, reject path traversal and Windows alternate streams, isolate scratch, publish without replacing files | Directories must be controlled by the operator. Path checks do not defend against another writer swapping ancestors during processing. |
| App to executable and dependencies | Explicit FFmpeg and FFprobe paths, known executable basename, locked CPU wheels | Integrity of external binaries, DLLs, drivers and package mirror infrastructure depends on operator review. |
| Process to network | No HTTP service or weight download paths in the evaluator, file-only FFmpeg inputs | Setup, CI scans, advisory queries and optional external tool invocation can use network. OS-level egress isolation remains an environment control. |

The supported boundary excludes public services, shared hostile workspaces, training on unknown datasets, historical installers and binary GUIs, GPU runtimes, and C++ deployment. Mosaic output should be visually checked before any downstream use. Detector accuracy, inferred details, images outside the intended region, and audio can all affect suitability.

Windows subprocess PATH is restricted to the system directories. The executable directory and native loader behavior remain trusted. A script or runtime path check cannot exclude hostile check/use races under writable ancestors. Use restricted local ACLs, a guest without unrelated host mappings, a separate approved staging phase, and disabled networking during runtime. A project venv provides dependency separation. [Windows isolation](WINDOWS_ISOLATION.md)
