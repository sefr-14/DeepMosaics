import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from cores.options import Options
from util import util
from util.local_paths import directory, local_path


def raise_walk_error(error):
    raise error


def process(opt):
    os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", "16000000")
    from cores import add, clean, style
    from models import loadmodel

    media = local_path(opt.media_path)
    if media.is_dir():
        files = []
        for root, children, names in os.walk(media, onerror=raise_walk_error, followlinks=False):
            for child in children:
                local_path(Path(root) / child)
            for name in names:
                if util.is_img(name) or util.is_video(name):
                    files.append(Path(root) / name)
                    if len(files) > 256:
                        raise ValueError("Select at most 256 media files per run")
    else:
        files = [media]
    if not files or any(not local_path(path).is_file() for path in files):
        raise ValueError("Select an existing local image, video, or media directory")
    if opt.mode == "clean" and opt.netG == "video" and not opt.traditional and any(util.is_img(p) for p in files):
        raise ValueError("The video generator requires video input")
    result = directory(opt.result_dir)
    scratch_root = directory(opt.temp_dir)
    opt.result_dir = str(result)

    if opt.mode == "add":
        segment = loadmodel.bisenet(opt, "roi")
        image, video = add.addmosaic_img, add.addmosaic_video
        args = (segment,)
    elif opt.mode == "clean":
        segment = loadmodel.bisenet(opt, "mosaic")
        generator = None
        if not opt.traditional:
            generator = loadmodel.video(opt) if opt.netG == "video" else loadmodel.pix2pix(opt)
        image = clean.cleanmosaic_img
        video = (clean.cleanmosaic_video_fusion if opt.netG == "video" and not opt.traditional
                 else clean.cleanmosaic_video_byframe)
        args = (generator, segment)
    else:
        image, video = style.styletransfer_img, style.styletransfer_video
        args = (loadmodel.style(opt),)

    for path in files:
        opt.media_path = str(path)
        if util.is_img(path):
            image(opt, *args)
        elif util.is_video(path):
            with TemporaryDirectory(prefix="deepmosaics-", dir=scratch_root) as name:
                opt.temp_dir = name
                for child in ("video2image", "addmosaic_image", "replace_mosaic",
                              "mosaic_mask", "ROI_mask", "style_transfer"):
                    (Path(name) / child).mkdir()
                video(opt, *args)
        else:
            raise ValueError("Unsupported media extension")


def _inference_mode():
    from torch import inference_mode

    return inference_mode()


def main(argv=None):
    opt = Options().getparse(test_flag=True, argv=argv)
    if opt.debug:
        with _inference_mode():
            process(opt)
    else:
        try:
            with _inference_mode():
                process(opt)
        except Exception as exc:
            if isinstance(exc, FileExistsError):
                message = "Choose an output directory without an existing result or concurrent writer."
            else:
                message = str(exc) if type(exc) is ValueError else type(exc).__name__
            print(f"Processing failed. {message}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
