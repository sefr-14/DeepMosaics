"""Generate and score geometric fixtures for an isolated model evaluation."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from util.image_processing import imread, imwrite
from util.local_paths import local_path

SIDE = 384
REGION = slice(64, 320)
BLOCK_SIZES = (8, 16, 32)
SEEDS = (0, 1, 2)
NAMES = tuple(f"pattern-{seed}-block-{block}" for seed in SEEDS for block in BLOCK_SIZES)


def reference(seed):
    y, x = np.indices((SIDE, SIDE))
    return np.stack(
        ((3 * x + 7 * y + 17 * seed) % 256,
         ((x // (7 + seed) + y // 11) % 2) * 255,
         ((x - 35 * seed) ** 2 + (y - 192) ** 2) // 41 % 256),
        axis=-1,
    ).astype(np.uint8)


def corrupted(image, block):
    output = image.copy()
    for y in range(REGION.start, REGION.stop, block):
        for x in range(REGION.start, REGION.stop, block):
            tile = output[y:y + block, x:x + block]
            tile[:] = tile.astype(np.uint32).sum(axis=(0, 1)) // (block * block)
    return output


def generate(root):
    root.mkdir()
    for name in ("reference", "input"):
        (root / name).mkdir()
    for seed in SEEDS:
        image = reference(seed)
        for block in BLOCK_SIZES:
            name = f"pattern-{seed}-block-{block}.png"
            imwrite(root / "reference" / name, image)
            imwrite(root / "input" / name, corrupted(image, block))


def digest(path):
    with local_path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def metrics(expected, observed):
    if observed.shape != expected.shape or observed.dtype != np.uint8:
        raise ValueError("Use decoded uint8 images with identical dimensions")
    delta = expected.astype(np.float64) - observed
    inside = delta[REGION, REGION]
    mse = float(np.mean(inside ** 2))
    mask = np.ones(delta.shape[:2], dtype=bool)
    mask[REGION, REGION] = False
    return {
        "roi_mse": mse,
        "roi_mae": float(np.mean(np.abs(inside))),
        "roi_psnr_db": 10 * math.log10(255**2 / mse) if mse else None,
        "outside_roi_mae": float(np.mean(np.abs(delta[mask]))),
    }


def score(root, results):
    for name in NAMES:
        ref = root / "reference" / f"{name}.png"
        source = root / "input" / f"{name}.png"
        prediction = results / f"{name}_clean.jpg"
        expected = imread(ref)
        print(json.dumps({
            "fixture": name,
            "reference_sha256": digest(ref),
            "input_sha256": digest(source),
            "output_sha256": digest(prediction),
            "corrupted_baseline": metrics(expected, imread(source)),
            "evaluated_output": metrics(expected, imread(prediction)),
        }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("--results", type=Path, help="Score a clean-mode results directory. Omit to generate fixtures.")
    args = parser.parse_args()
    root = local_path(args.fixtures)
    if args.results is None:
        generate(root)
    else:
        score(root, local_path(args.results))


if __name__ == "__main__":
    main()
