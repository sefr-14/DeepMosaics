import hashlib
import json
import statistics
import time
from types import SimpleNamespace

import pytest
import torch

from models import loadmodel
from models.BiSeNet_model import BiSeNet
from models.BVDNet import define_G as video_generator
from models.checkpoint import save_weights
from models.pix2pix_model import define_G as image_generator
from models.pix2pixHD_model import define_G as hd_generator


CASES = [
    ("roi", 360),
    ("mosaic", 360),
    ("unet_128", 128),
    ("unet_256", 256),
    ("resnet_9blocks", 128),
    ("HD", 512),
    ("style", 512),
    ("edges", 512),
    ("video", 256),
]


def make_model(case, opt):
    if case in {"roi", "mosaic"}:
        return BiSeNet(num_classes=1, context_path="resnet18", train_flag=False)
    if case == "video":
        return video_generator(N=2, n_blocks=4, gpu_id="-1")
    if case == "HD":
        return hd_generator(3, 3, 64, "global", 4)
    if case in {"style", "edges"}:
        return image_generator(1 if opt.edges else 3, 3, 64, "resnet_9blocks",
                               norm="instance", use_dropout=opt.edges, gpu_ids=[])
    return image_generator(3, 3, 64, case, norm="batch", use_dropout=True, gpu_ids=[])


@pytest.mark.parametrize(("case", "size"), CASES, ids=[case for case, _ in CASES])
def test_synthetic_checkpoint_roundtrip(case, size, tmp_path):
    torch.set_num_threads(1)
    with torch.random.fork_rng(devices=[]), torch.inference_mode():
        torch.manual_seed(1742)
        path = tmp_path / "locally-initialized.safetensors"
        opt = SimpleNamespace(gpu_id="-1", netG=case, edges=case == "edges",
                              model_path=path, mosaic_position_model_path=path)
        image = torch.linspace(-1, 1, (1 if opt.edges else 3) * size * size)
        image = image.reshape(1, 1 if opt.edges else 3, size, size)
        if case in {"roi", "mosaic"}:
            sample = ((image + 1) / 2,)
            loader = lambda: loadmodel.bisenet(opt, case)
        elif case == "video":
            sample = (image.unsqueeze(2).repeat(1, 1, 5, 1, 1), image)
            loader = lambda: loadmodel.video(opt)
        elif case in {"style", "edges"}:
            sample = (image,)
            loader = lambda: loadmodel.style(opt)
        else:
            sample = (image,)
            loader = lambda: loadmodel.pix2pix(opt)

        model = make_model(case, opt).eval()
        wanted = model(*sample)
        save_weights(model, path)
        del model
        size_bytes = path.stat().st_size
        with path.open("rb") as stream:
            opt.model_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        opt.mosaic_position_sha256 = opt.model_sha256

        start = time.perf_counter()
        restored = loader()
        load_seconds = time.perf_counter() - start
        path.unlink()
        output = restored(*sample)
        channels = 1 if case in {"roi", "mosaic"} else 3
        assert output.shape == (1, channels, size, size)
        assert output.isfinite().all()
        torch.testing.assert_close(output, wanted, rtol=0, atol=0)
        repeats = []
        for _ in range(3):
            start = time.perf_counter()
            restored(*sample)
            repeats.append(time.perf_counter() - start)
        print(json.dumps({
            "architecture": case, "input_side": size, "checkpoint_bytes": size_bytes,
            "loader_seconds": round(load_seconds, 4),
            "median_forward_seconds": round(statistics.median(repeats), 4),
        }))


def test_bisenet_rejects_unknown_checkpoint_role():
    with pytest.raises(ValueError, match="checkpoint role"):
        loadmodel.bisenet(None, "unknown")
