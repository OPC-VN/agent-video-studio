"""First/last frame images -> the engine's `--media` JSON v1 and the matching `--task`."""
import json
import shutil
from pathlib import Path

from video_studio.avatar import common
from video_studio.contract import ContractError

SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")
PROMPT_LIMIT_BYTES = 64 * 1024


def check_image(path, root: Path) -> Path:
    path = common.inside(path, root)
    if not path.is_file() or path.suffix.lower() not in SUFFIXES:
        raise ContractError(f"A frame must be an existing local image ({', '.join(SUFFIXES)}).")
    return path


def check_prompt(path, root: Path) -> Path:
    path = common.inside(path, root)
    if not path.is_file():
        raise ContractError("The prompt file must be an existing local file.")
    size = path.stat().st_size
    if not 0 < size <= PROMPT_LIMIT_BYTES:
        raise ContractError("The prompt file must not be empty and must be at most 64 KiB.")
    return path


def task_for(first, last):
    """-> i2va | l2va | fl2va, or None when there is no image."""
    if first and last:
        return "fl2va"
    return "i2va" if first else "l2va" if last else None


def stage(work: Path, first, last):
    """Copy the images next to the JSON in `work` -> (task, media.json path); (None, None) without images."""
    task = task_for(first, last)
    if task is None:
        return None, None
    media = {"version": 1}
    for key, source in (("first", first), ("last", last)):
        if source:
            name = f"{key}{source.suffix.lower()}"
            shutil.copyfile(source, work / name)
            media[key] = name
    target = work / "media.json"
    target.write_text(json.dumps(media), encoding="utf-8")
    return task, target
