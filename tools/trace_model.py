"""Export a TorchScript demo artifact from already verified local weights."""

import argparse
from pathlib import Path

import torch

from models.BiSeNet_model import BiSeNet
from models.checkpoint import load_weights
from util.local_paths import publish_new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    model = BiSeNet(num_classes=1, context_path="resnet18", train_flag=False)
    load_weights(model, args.model, args.sha256)
    model.eval()
    with torch.no_grad():
        traced = torch.jit.trace(model, torch.ones((1, 3, 360, 360)))
        publish_new(args.output, traced.save)


if __name__ == "__main__":
    main()
