"""Local filesystem boundaries shared by the CLI and media helpers."""

import os
import stat
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory


def local_path(value):
    path = Path(value)
    if ".." in path.parts:
        raise ValueError("Parent traversal is disallowed")
    path = path.absolute()
    if path.drive.startswith("\\\\"):
        raise ValueError("Use a local drive path")
    if os.name == "nt" and (
        any(PureWindowsPath(part).is_reserved() or ":" in part or part.endswith((" ", "."))
            for part in path.parts[1:])
    ):
        raise ValueError("Windows device names, trailing dots or spaces, and alternate streams are disallowed")
    for component in (*reversed(path.parents), path):
        try:
            info = component.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Symbolic links and reparse points are disallowed")
    return path


def directory(value):
    path = local_path(value)
    path.mkdir(parents=True, exist_ok=True)
    return path


def input_file(value, max_bytes):
    path = local_path(value)
    if not path.is_file() or not 0 < path.stat().st_size <= max_bytes:
        raise ValueError("Input must be a nonempty regular file within the size limit")
    return path


def publish_new(destination, writer):
    path = local_path(destination)
    if path.exists():
        raise FileExistsError("An output with that name already exists")
    with TemporaryDirectory(prefix=".deepmosaics-", dir=path.parent) as scratch:
        staged = Path(scratch) / path.name
        writer(staged)
        info = local_path(staged).lstat()
        if not stat.S_ISREG(info.st_mode) or not info.st_size:
            raise ValueError("Processing did not produce a nonempty regular output")
        os.link(staged, path)
