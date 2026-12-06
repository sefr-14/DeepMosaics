"""Run explicitly selected local FFmpeg tools without a shell."""

import json
import math
import os
import re
import subprocess
from fractions import Fraction
from pathlib import Path

from .local_paths import input_file, local_path, publish_new

DEMUXERS = {
    ".mp4": "mov", ".mov": "mov", ".avi": "avi", ".flv": "flv",
    ".mkv": "matroska", ".wmv": "asf", ".rmvb": "rm", ".mts": "mpegts",
}
MAX_INPUT_BYTES = 1024**3
MAX_FRAMES = 1800
MAX_PIXELS = 1920 * 1080


def executable(tool):
    suffix = ".exe" if os.name == "nt" else ""
    configured = os.environ.get(f"DEEPMOSAICS_{tool.upper()}")
    if not configured or not Path(configured).is_absolute():
        raise ValueError(f"Set DEEPMOSAICS_{tool.upper()} to the absolute path of {tool}{suffix}")
    path = local_path(configured)
    if path.name.lower() != tool + suffix or not path.is_file() or not os.access(path, os.X_OK):
        raise ValueError(f"Configure a reviewed {tool}{suffix} executable")
    return str(path)


def run(tool, args, *, capture=False):
    program = executable(tool)
    command = [program, "-hide_banner", "-v", "error"]
    if tool == "ffmpeg":
        command += ["-nostdin", "-n"]
    env = None
    if os.name == "nt":
        system = Path(os.environ["SystemRoot"])
        env = {**os.environ, "PATH": os.pathsep.join(map(str, (system / "System32", system)))}
    try:
        result = subprocess.run(
            [*command, *map(str, args)],
            cwd=Path(program).parent,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=30 if capture else 300,
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{tool} exceeded its execution timeout") from exc
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"{tool} rejected the media or output settings (exit {exc.returncode})") from exc
    return result.stdout


def parse_rate(value):
    if not re.fullmatch(r"[0-9]{1,9}(?:/[0-9]{1,9}|\.[0-9]{1,9})?", str(value)):
        raise ValueError("Invalid frame rate")
    try:
        rate = Fraction(str(value))
    except ZeroDivisionError as exc:
        raise ValueError("Frame rate denominator must be positive") from exc
    if not Fraction(1, 10) <= rate <= 120:
        raise ValueError("Frame rate must be between 0.1 and 120 fps")
    return rate


def parse_time(value):
    if not re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,3})?|[0-9]{1,2}:[0-5][0-9]:[0-5][0-9](?:\.[0-9]{1,3})?", value):
        raise ValueError("Invalid time. Use seconds or HH:MM:SS")
    seconds = 0.0
    for part in value.split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def timing(start, duration):
    args = ["-ss", start] if parse_time(start) else []
    return args + (["-t", duration] if parse_time(duration) else [])


def media_input(filename):
    path = input_file(filename, MAX_INPUT_BYTES)
    demuxer = DEMUXERS.get(path.suffix.lower())
    if demuxer is None:
        raise ValueError("Unsupported local video container")
    args = ["-protocol_whitelist", "file", "-max_pixels", MAX_PIXELS, "-max_streams", 16]
    if demuxer == "mov":
        args += ["-enable_drefs", 0]
    return [*args, "-f", demuxer, "-i", path]


def probe(filename):
    output = run("ffprobe", [
        *media_input(filename), "-show_entries",
        "stream=codec_type,avg_frame_rate,r_frame_rate,width,height:format=duration",
        "-of", "json",
    ], capture=True)
    return json.loads(output)


def get_video_infos(videopath):
    info = probe(videopath)
    stream = next((entry for entry in info.get("streams", []) if entry["codec_type"] == "video"), None)
    if stream is None:
        raise ValueError("Input contains no video stream")
    try:
        fps = parse_rate(stream["avg_frame_rate"])
    except ValueError:
        fps = parse_rate(stream["r_frame_rate"])
    duration = float(info["format"]["duration"])
    width, height = stream["width"], stream["height"]
    if not math.isfinite(duration) or duration <= 0 or not 0 < width * height <= MAX_PIXELS:
        raise ValueError("Video duration or dimensions exceed supported limits")
    return fps, duration, height, width


def video2image(videopath, imagepath, fps=0, start_time="00:00:00", last_time="00:00:00"):
    path = local_path(imagepath)
    if not re.fullmatch(r"[\w -]*%0[56]d\.(?:jpg|png)", path.name) or "%" in str(path.parent):
        raise ValueError("Invalid frame sequence path")
    args = [*timing(start_time, last_time), *media_input(videopath), "-map", "0:v:0"]
    if fps:
        args += ["-vf", f"fps={parse_rate(fps)}"]
    run("ffmpeg", [*args, "-frames:v", MAX_FRAMES + 1, "-f", "image2", "-q:v", 2, path])


def video2voice(videopath, voicepath, start_time="00:00:00", last_time="00:00:00"):
    if any(s["codec_type"] == "audio" for s in probe(videopath).get("streams", [])):
        path = local_path(voicepath)
        run("ffmpeg", [*timing(start_time, last_time), *media_input(videopath),
                       "-map", "0:a:0", "-b:a", "192k", path])


def image2video(fps, imagepath, voicepath, videopath):
    path = local_path(imagepath)
    if not re.fullmatch(r"[\w -]*%0[56]d\.(?:jpg|png)", path.name) or "%" in str(path.parent):
        raise ValueError("Invalid frame sequence path")
    args = ["-protocol_whitelist", "file", "-f", "image2", "-framerate", parse_rate(fps), "-i", path]
    if Path(voicepath).is_file():
        args += ["-protocol_whitelist", "file", "-f", "mp3", "-i", input_file(voicepath, MAX_INPUT_BYTES)]
        args += ["-c:a", "aac", "-shortest"]
    publish_new(videopath, lambda output: run("ffmpeg", [
        *args, "-c:v", "libx264", "-pix_fmt", "yuv420p", output,
    ]))


def cut_video(in_path, start_time, last_time, out_path, vcodec="h265"):
    codec = {"h264": "libx264", "h265": "libx265", "copy": "copy"}[vcodec]
    publish_new(out_path, lambda output: run("ffmpeg", [
        *timing(start_time, last_time), *media_input(in_path), "-c:v", codec,
        "-c:a", "copy", output,
    ]))


def continuous_screenshot(videopath, savedir, fps):
    video2image(videopath, Path(savedir) / f"{Path(videopath).stem}_%06d.jpg", fps)
