from pathlib import Path

from util import ffmpeg


def video_init(opt, path):
    fps, duration, height, width = ffmpeg.get_video_infos(path)
    fps = opt.fps or fps
    start = ffmpeg.parse_time(opt.start_time)
    seconds = min(ffmpeg.parse_time(opt.last_time) or duration, duration - start)
    if not 0 < seconds <= 300 or seconds * fps > ffmpeg.MAX_FRAMES:
        raise ValueError("Select a shorter clip within the frame and duration limits")
    if seconds * fps * width * height > 384_000_000:
        raise ValueError("Reduce the clip duration or frame rate to fit the decoded pixel budget")
    if width % 2 or height % 2:
        raise ValueError("Video dimensions must be even for local MP4 output")
    duration_arg = f"{seconds:.3f}"
    scratch = Path(opt.temp_dir)
    ffmpeg.video2image(path, scratch / f"video2image/output_%06d.{opt.tempimage_type}",
                       fps, opt.start_time, duration_arg)
    imagepaths = sorted(p.name for p in (scratch / "video2image").iterdir())
    if not 0 < len(imagepaths) <= ffmpeg.MAX_FRAMES:
        raise ValueError("Decoded frame count is outside supported limits")
    ffmpeg.video2voice(path, scratch / "voice_tmp.mp3", opt.start_time, duration_arg)
    return fps, imagepaths, height, width
