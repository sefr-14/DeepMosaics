# Modernization

The baseline was `master` at `b311aaac319439a0a1e8004b4a64c4222c55f38c`. The review branch is `security/modernization-v1`.

The CLI validates options and dispatches the upstream add, clean and style pipelines. The CPU model layer shares one verifier. Media subprocesses use reviewed executable paths and an argument sequence. Per-input scratch replaces shared resumes and parallel writes, so a failed operation cannot publish a partially encoded file. A batch can retain completed results before a subsequent failure.

Before selecting the implementation, upstream `master`, `dev` and dependency branches were inspected. `master` already includes the no-audio fix. `dev` is a merge of that same tip and the visible dependency branches propose older pins than this review. The actively updated DeepMosaicsPlus fork offers GPU alternatives, but its requirements are backend-dependent and do not provide this branch's checkpoint/provenance boundary or locked CPU environment. No fork code, installers or assets were imported. The selected implementation uses upstream model architectures, Safetensors, pathlib, FFmpeg and uv. [Upstream](https://github.com/HypoX64/DeepMosaics) · [Fork reviewed](https://github.com/foooooooooooooooooooooooooootw/DeepMosaicsPlus)

## Rollback

The review branch can be discarded without altering `master`. To inspect the baseline, use `git switch --detach b311aaac319439a0a1e8004b4a64c4222c55f38c` in a separate or clean checkout. Remove the branch-specific `.venv` to discard installed dependencies. Keep media, scratch roots, outputs and weights separate from the checkout. A rollback restores the historical source and its documented risks. Use it for inspection.
