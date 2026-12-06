# Test report

Tests ran on Linux x86-64 under a standard user account with CPython 3.12.14, Torch 2.15.0+cpu, Torchvision 0.29.1+cpu, OpenCV 5.1.0 and Debian FFmpeg 7.1.5-0+deb13u1. The tested application and lock are in commits `6ce8c8e` and `22ed97c`. Verification was completed on 2026-12-05 in the reviewer's time zone. Commands below used the locked virtual environment. Scratch and tool cache flags used writable workspace directories.

| Command or check | Exit | Evidence |
|---|---:|---|
| `uv lock` / `uv sync --locked --extra training` | 0 / 0 | 65 packages resolved across supported environments. Linux runtime, dev and optional training wheels installed. |
| `python -c 'import torch,torchvision,cv2; from cores import add,clean,style; from models import loadmodel'` | 0 | Imported CPU components and all inference modules. |
| `python deepmosaic.py --help` | 0 | CLI initialized and printed help. Both training module help commands also exited 0. Matplotlib used a temporary cache due to the read-only home. |
| `python -m compileall -q deepmosaic.py cores models util tools train make_datasets` | 0 | Application Python modules compiled. |
| `DEEPMOSAICS_REQUIRE_FFMPEG=1 python -m pytest -q --tb=short` | 0 | 20 passed in 7.41 s. |
| `strace -f -qq -e trace=%network -o trace.txt env DEEPMOSAICS_REQUIRE_FFMPEG=1 python -m pytest -q --tb=short` | 0 | 20 passed in 9.16 s. Trace contained eight child-exit signals and zero network syscalls. |
| Linux seccomp test described below | 0 | Kernel denied socket creation. Same 20 tests passed in 7.84 s, including FFmpeg child processes. |
| `bandit -r deepmosaic.py cores models util tools train make_datasets -f json -o bandit-final.json` | 1 | 50 low, zero medium or high alerts. 39 B311 random uses, 8 B101 assertions, 1 B110 broad exception, 1 B404 import and 1 B603 subprocess call. |
| `ruff check . --output-format json` | 1 | 237 findings, largely import order, outdated formatting, unused imports and legacy style. Also flags broad catches, mutable defaults and file handling in existing code. |
| `ruff check --select F821,F822,F823,E9 .` | 0 | Undefined-name and syntax checks passed. |
| `semgrep scan --config p/python --metrics off --disable-version-check --strict --error --json --output semgrep-final.json` | 0 | Semgrep 1.188.0 ran 151 rules across 36 Python targets, zero findings. Tool skipped one oversized file and one ignored file. |
| `pip-audit --strict --vulnerability-service osv --cache-dir <writable-cache>` | 0 | No known vulnerabilities reported for the installed runtime, development and optional training dependencies. |
| `pip-audit --strict --no-deps --disable-pip --cache-dir <writable-cache> -r advisory-versions.txt` | 0 | No known vulnerabilities reported for the public base versions of all packages in the lock. |

The baseline Bandit scan used `bandit -r <baseline-checkout> -f json -o bandit-before.json`. It identified 68 alerts, including 10 high and 9 medium, and exited 1. The initial app test run had 13 passes and two setup errors because BiSeNet state-dict entries share tensor storage. Fixtures now clone those entries before exporting. Installed-distribution PyPI auditing returned exit 1 for `torch 2.15.0+cpu`; the subsequent public-version audit read every registry package from `uv.lock` and stripped the `+cpu` suffix for advisory lookup only. The original namespace-based offline attempt was unavailable because the executor prevented writes to `/proc/self/uid_map`.

The seccomp run used the installed `libseccomp.so.2` to apply an inherited `EPERM` filter for `socket`, `socketpair`, `connect`, `bind`, `listen`, `accept` and `accept4`. It first confirmed that attempting to create an IPv4 TCP socket failed, then launched `python -m pytest -q --tb=short` with FFmpeg required. Tests also check Python socket access using a test fixture.

Synthetic tests exercised argument-list invocation, literal metacharacters, malformed rates, traversal, symlinks, model format and schema rejection, model and media size limits, publication cleanup, failure on existing results, and unchanged source bytes. The add-mode CLI decoded a synthetic 64×64 PNG and a short synthetic MP4 without audio using locally initialized BiSeNet weights. CPU forward checks covered both U-Net sizes, ResNet, pix2pixHD and BVDNet. Training convergence, restore quality, audio integration, Windows preview, original checkpoints and physical AMD GPU execution were outside the verified set. No personal media, pretrained files or original Windows binaries were run.

The read-only CI workflow defines Python 3.12 Linux and Windows jobs. Linux CI requires FFmpeg. Windows will use FFmpeg if present, and the manual acceptance checklist explicitly requires it. CI status is independent of this local test report.

The initial GitHub Actions run passed the Ubuntu job and found one Windows failure. Windows rejected the traversal input as a trailing-dot path before reaching the traversal diagnostic. The path validator now checks the original path's parent components before platform-specific checks or absolute conversion. The fixture and its expected error were kept. [Initial CI run](https://github.com/sefr-14/DeepMosaics/actions/runs/47585683512)

## Independent review follow-up

| Coverage level | Evidence |
|---|---|
| Architecture forwards | Five random-weight generator cases verify shape and finite tensors. |
| Add-mode functional integration | Three cases check actual CLI output from a synthetic PNG, silent MP4 and MP4 with synthetic audio. FFprobe verifies stream types. Tests use local paths with spaces, Unicode and legal shell metacharacters, verify no overwrite and original byte preservation, and check scratch cleanup. |
| Failure-path integration | Stubbed clean-video detector and generator failures exercise both processing paths through the CLI. The first frame is staged, the second frame raises, the CLI reports status 1 to its caller, and the encoder is never entered. A separate staged publication test covers a writer failure and concurrent output creation. |
| Unverified | End-to-end restoration, restoration quality, style output quality, trained-model operation, physical Windows standard-user acceptance, GPU hardware, and sustained native decoder workloads. |

The required media tests now fail when FFmpeg or FFprobe is missing. Windows CI downloads the Gyan 9.0.2 Essentials archive from the FFmpeg project's linked distributor, checks its pinned SHA-256 before extraction and verifies both executables before running them. The downloaded archive was independently checked against the publisher, release API and WinGet metadata. Only Windows CI executes those Windows binaries. [Windows provenance](WINDOWS_INSTALLATION.md#hosted-windows-test-provenance)

Follow-up local commands were `python -m pytest -q -ra` (25 tests), `ruff check --select F821,F822,F823,E9 .` (exit 0), `ruff check . --output-format json` (exit 1, 227 findings) and the Bandit command above (exit 1, 50 low alerts). The current hosted Linux and Windows job results are linked in the PR description.

## SEC.1 and WIN.1

PR #1 merged as `e5885ac3e3013638682de9ae003b59012e266000`. Baseline `python -m pytest -q -ra` on Linux exited 0 with 25 passed in 12.11 s. The follow-up adds Windows-specific junction and path cases. Linux skips those platform-specific cases. Hosted Windows runs syntax parsing, read-only preflight, repeated locked installation, separate audit and runtime acceptance, uninstall refusal and preview, and confirmed removal on disposable fixtures. The PR description records actual final CI results for the tested commit.

The Windows Runtime report contains the automated evidence and an explicit unverified result for OS egress isolation and physical acceptance. Hosted tests do not attest the owner's guest configuration, Windows 11 hardware, preview, or standard-user deployment. [Physical acceptance](WINDOWS_ACCEPTANCE.md)

The first hosted Windows run rejected the Microsoft Store Python alias during preflight because it is a reparse point. CI now supplies the explicit interpreter path from the pinned setup-python step. Discovery and validation continue to reject aliases. [Initial CI](https://github.com/sefr-14/DeepMosaics/actions/runs/47587632388)
