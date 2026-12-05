import hashlib
import os
import shutil
import socket
import subprocess

import cv2
import numpy as np
import pytest
import torch
from safetensors.torch import save_file

import deepmosaic
from models.BiSeNet_model import BiSeNet
from models.checkpoint import load_weights
from util import ffmpeg
from util.local_paths import local_path, publish_new


@pytest.mark.parametrize("rate", ["1/0", "0", "-1", "121", "1+1", "99999999999/1", "0.01"])
def test_bad_rate(rate):
    with pytest.raises(ValueError):
        ffmpeg.parse_rate(rate)


def test_paths_and_atomic_publication(tmp_path):
    with pytest.raises(ValueError, match="traversal"):
        local_path(tmp_path / ".." / "outside")
    output = tmp_path / "existing.jpg"
    output.write_bytes(b"keep")
    with pytest.raises(FileExistsError):
        publish_new(output, lambda path: path.write_bytes(b"replace"))
    assert output.read_bytes() == b"keep"

    def fail(path):
        path.write_bytes(b"partial")
        raise RuntimeError("writer failed")

    with pytest.raises(RuntimeError):
        publish_new(tmp_path / "new.jpg", fail)
    assert list(tmp_path.iterdir()) == [output]


def test_link_rejection(tmp_path):
    link = tmp_path / "alias"
    try:
        link.symlink_to(tmp_path, target_is_directory=True)
    except OSError:
        pytest.skip("Creating a Windows symlink requires developer mode or privileges")
    with pytest.raises(ValueError, match="links"):
        local_path(link / "file")


def test_ffmpeg_literal_arguments(tmp_path, monkeypatch):
    path = tmp_path / "space 中文 & ; input.mp4"
    path.write_bytes(b"synthetic placeholder")
    monkeypatch.setattr(ffmpeg, "executable", lambda tool: tool)

    def fake_run(args, **kwargs):
        assert args[-1] == str(path)
        assert kwargs.get("shell", False) is False
        assert kwargs["check"] and kwargs["timeout"] > 0
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    ffmpeg.run("ffmpeg", ffmpeg.media_input(path))


def test_protocol_and_size(tmp_path, monkeypatch):
    playlist = tmp_path / "remote.m3u8"
    playlist.write_bytes(b"#EXTM3U")
    with pytest.raises(ValueError, match="container"):
        ffmpeg.media_input(playlist)
    monkeypatch.setattr(ffmpeg, "MAX_INPUT_BYTES", 4)
    video = playlist.rename(tmp_path / "remote.mp4")
    with pytest.raises(ValueError, match="size"):
        ffmpeg.media_input(video)


def test_checkpoints(tmp_path):
    net = torch.nn.Linear(2, 2)
    path = tmp_path / "invalid.pth"
    path.write_bytes(b"legacy placeholder")
    with pytest.raises(ValueError, match="Safetensors"):
        load_weights(net, path, None)
    path = path.with_suffix(".safetensors")
    path.write_bytes(b"invalid header")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="header"):
        load_weights(net, path, digest)
    with pytest.raises(ValueError, match="verification"):
        load_weights(net, path, "0" * 64)
    save_file({"weight": torch.zeros((3, 2)), "bias": torch.zeros(2)}, path)
    with pytest.raises(ValueError, match="shape"):
        load_weights(net, path, hashlib.sha256(path.read_bytes()).hexdigest())
    save_file(net.state_dict(), path)
    load_weights(net, path, hashlib.sha256(path.read_bytes()).hexdigest())
    with path.open("ab") as stream:
        stream.truncate(5 * 1024**2)
    with pytest.raises(ValueError, match="size"):
        load_weights(net, path, "0" * 64)


def test_cli_bad_options():
    with pytest.raises(SystemExit) as exc:
        deepmosaic.main(["--fps", "-1"])
    assert exc.value.code == 2


@pytest.fixture(scope="module")
def approved_weights(tmp_path_factory):
    torch.set_num_threads(1)
    torch.manual_seed(11)
    model = BiSeNet(num_classes=1, context_path="resnet18", train_flag=False)
    path = tmp_path_factory.mktemp("weights") / "add_synthetic.safetensors"
    save_file({name: tensor.clone() for name, tensor in model.state_dict().items()}, path)
    return ["--model_path", str(path), "--model_sha256", hashlib.sha256(path.read_bytes()).hexdigest()]


@pytest.mark.parametrize("video", [False, True])
def test_cpu_cli(tmp_path, approved_weights, video, monkeypatch):
    def deny_network(*args, **kwargs):
        raise AssertionError("Python attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", deny_network)
    monkeypatch.setattr(socket, "create_connection", deny_network)
    monkeypatch.setattr(socket, "getaddrinfo", deny_network)
    results = tmp_path / "outputs"
    scratch = tmp_path / "scratch"
    source = tmp_path / ("space 中文 & ; source.mp4" if video else "space 中文 & ; source.png")
    if video:
        for tool in ("ffmpeg", "ffprobe"):
            binary = os.environ.get(f"DEEPMOSAICS_{tool.upper()}") or shutil.which(tool)
            if not binary:
                if os.environ.get("DEEPMOSAICS_REQUIRE_FFMPEG"):
                    pytest.fail(f"{tool} required for integration test")
                pytest.skip("Reviewed FFmpeg and FFprobe are required")
            monkeypatch.setenv(f"DEEPMOSAICS_{tool.upper()}", os.path.realpath(binary))
        ffmpeg.run("ffmpeg", ["-f", "lavfi", "-i", "color=size=64x64:rate=4:duration=1",
                              "-pix_fmt", "yuv420p", source])
    else:
        source.write_bytes(cv2.imencode(".png", np.full((64, 64, 3), 80, np.uint8))[1].tobytes())
    original = source.read_bytes()
    args = ["--debug", "--no_preview", "--mode", "add", "--media_path", str(source),
            "--result_dir", str(results), "--temp_dir", str(scratch), *approved_weights]
    assert deepmosaic.main(args) == 0
    output, = results.iterdir()
    assert output.name == f"{source.stem}_add{'.mp4' if video else '.jpg'}"
    assert output.stat().st_size > 0
    assert source.read_bytes() == original
    assert not list(scratch.iterdir())
    with pytest.raises(FileExistsError):
        deepmosaic.main(args)
    assert not list(scratch.iterdir())
    assert source.read_bytes() == original


@pytest.mark.parametrize("architecture, size", [
    ("unet_128", 128), ("unet_256", 256), ("resnet_9blocks", 64), ("HD", 64), ("video", 64),
])
def test_generator_forward_cpu(architecture, size):
    from models.BVDNet import define_G as define_video
    from models.pix2pix_model import define_G as define_pix2pix
    from models.pix2pixHD_model import define_G as define_hd

    torch.set_num_threads(1)
    sample = torch.zeros(1, 3, size, size)
    with torch.inference_mode():
        if architecture == "video":
            net = define_video(N=2, n_blocks=4).eval()
            output = net(sample.unsqueeze(2).repeat(1, 1, 5, 1, 1), sample)
        else:
            if architecture == "HD":
                net = define_hd(3, 3, 64, "global", 4)
            else:
                net = define_pix2pix(3, 3, 64, architecture)
            output = net.eval()(sample)
    assert output.shape == sample.shape
    assert output.isfinite().all()
