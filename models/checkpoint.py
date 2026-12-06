"""Load operator-approved Safetensors state dictionaries from local storage."""

import hashlib
import hmac
import re
from pathlib import Path

from safetensors.torch import load, save_file

from util.local_paths import input_file

MAX_HEADER_BYTES = 4 * 1024 * 1024


def load_weights(model, filename, sha256):
    path = Path(filename)
    if path.suffix.lower() != ".safetensors":
        raise ValueError("Model weights must be in Safetensors format")
    if not sha256 or not re.fullmatch(r"[a-fA-F0-9]{64}", sha256):
        raise ValueError("Supply the model SHA-256 from a trusted provenance record")

    expected = model.state_dict()
    expected_bytes = sum(t.numel() * t.element_size() for t in expected.values())
    limit = expected_bytes + MAX_HEADER_BYTES + 8
    path = input_file(path, limit)
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit or not hmac.compare_digest(hashlib.sha256(data).hexdigest(), sha256.lower()):
        raise ValueError("Model SHA-256 verification failed")
    if len(data) < 8 or int.from_bytes(data[:8], "little") > MAX_HEADER_BYTES:
        raise ValueError("Invalid Safetensors header size")
    tensors = load(data)
    if tensors.keys() != expected.keys():
        raise ValueError("Model tensor names do not match the architecture")
    for name, tensor in tensors.items():
        reference = expected[name]
        if tensor.shape != reference.shape or tensor.dtype != reference.dtype:
            raise ValueError("Model tensor shape or dtype does not match the architecture")
        if tensor.is_floating_point() and not tensor.isfinite().all():
            raise ValueError("Model contains non-finite weights")
    model.load_state_dict(tensors, strict=True)


def save_weights(model, filename):
    """Save weights produced by this process, preserving shared state-dict keys."""
    save_file({name: tensor.detach().cpu().contiguous().clone()
               for name, tensor in model.state_dict().items()}, filename)
