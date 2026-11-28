"""genvideo generate: validate, stage in the engine's temp folder, run the managed engine, verify, deliver."""
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from video_studio import genvideo
from video_studio.avatar import common
from video_studio.contract import ContractError, EngineError, StationMissing
from video_studio.musetalk import process as worker_process
from . import media, presets

SCENE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
DEFAULT_SEED = 1247
DEFAULT_SCENE = "clip"
TIMEOUT_RANGE = (60, 14400)
DEFAULT_TIMEOUT = 2400
IDLE_SECONDS = 900
TAIL_CHARS = 400
LOCAL = "[local path]"
LICENSE_NOTE = "MiniMax H3 Community License — internal use until the owner decides the output licence (CQ2)"
BUSY_PHRASE = "already using this installation/gpu lock"
OOM_PHRASES = ("out of memory", "outofmemory")


def check_options(seed, scene_id, timeout):
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ContractError("--seed must be a non-negative integer.")
    if not isinstance(scene_id, str) or not SCENE_ID.match(scene_id):
        raise ContractError("--scene-id must match ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$.")
    low, high = TIMEOUT_RANGE
    if isinstance(timeout, bool) or not isinstance(timeout, int) or not low <= timeout <= high:
        raise ContractError(f"--timeout must be an integer from {low} to {high} seconds.")


def build_argv(python, entry, home, spec, prompt, out, seed, task=None, media_json=None):
    argv = [python, "-B", "-X", "utf8", str(entry), "freevideo_engine.managed", "--root", str(home), "generate",
            "--prompt-file", str(prompt), "--out", str(out), "--width", str(spec["width"]),
            "--height", str(spec["height"]), "--seconds", str(spec["seconds"]), "--seed", str(seed)]
    if spec["upscale_arg"]:
        argv += ["--upscale-factor", spec["upscale_arg"]]
    if task:
        argv += ["--task", task, "--media", str(media_json)]
    return argv


def _variants(path):
    text = str(path)
    if not text:
        return set()
    back = text.replace("/", "\\")
    return {text, text.replace("\\", "/"), back, back.replace("\\", "\\\\")}


def redactor(privates):
    """-> function replacing every private path (both slash styles, longest first) by `[local path]`."""
    needles = sorted({v for p in privates for v in _variants(p)}, key=len, reverse=True)
    flags = re.IGNORECASE if os.name == "nt" else 0
    pattern = re.compile("|".join(re.escape(n) for n in needles), flags) if needles else None

    def redact(text):
        return pattern.sub(LOCAL, text) if pattern else text

    return redact


def probe_output(ffprobe, path: Path) -> dict:
    """Duration, size, frame rate and audio channels of the delivered clip, read with ffprobe."""
    argv = [ffprobe, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)]
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=120)
        if done.returncode:
            raise EngineError("ffprobe could not read the generated clip.")
        data = json.loads(done.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise EngineError("ffprobe could not read the generated clip.") from exc
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video is None:
        raise EngineError("The generated clip has no video stream.")
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    num, _, den = str(video.get("r_frame_rate", "0/1")).partition("/")
    try:
        fps = round(float(num) / float(den or 1), 3)
        duration = round(float((data.get("format") or {}).get("duration") or video.get("duration") or 0), 3)
    except (ValueError, ZeroDivisionError):
        fps, duration = 0.0, 0.0
    return {"duration": duration, "width": video.get("width"), "height": video.get("height"), "fps": fps,
            "audio_channels": int(audio[0].get("channels", 0)) if audio else 0}


def _engine_failure(completed, redact):
    if completed.timeout:
        kind = "inactivity" if completed.timeout == "idle" else "total duration"
        return EngineError(f"FreeVideo reached its {kind} deadline after {completed.elapsed_seconds:.1f}s.")
    if completed.spawn_failed:
        return EngineError("FreeVideo could not start.")
    if not completed.code:
        return None
    raw = completed.stderr or ""
    lowered = raw.lower()
    tail = redact(raw.strip())[-TAIL_CHARS:]
    if BUSY_PHRASE in lowered:
        return genvideo.with_hint(
            EngineError(f"ENGINE_BUSY: another FreeVideo job is using the engine or the GPU (exit {completed.code})."),
            "đợi job đang chạy xong rồi chạy lại")
    if any(phrase in lowered for phrase in OOM_PHRASES):
        return genvideo.with_hint(
            EngineError(f"FreeVideo ran out of memory (OOM, exit {completed.code}): {tail}"),
            "Thử --preset draft hoặc đóng ứng dụng đang dùng GPU/RAM rồi chạy lại.")
    return EngineError(f"FreeVideo failed (exit {completed.code}): {tail}")


def generate(prompt_file, out, preset=None, seconds=None, seed=DEFAULT_SEED, scene_id=DEFAULT_SCENE,
             first_frame=None, last_frame=None, timeout=DEFAULT_TIMEOUT) -> dict:
    started = time.monotonic()
    spec = presets.resolve(preset, seconds)
    check_options(seed, scene_id, timeout)
    root = common.station()
    prompt = media.check_prompt(prompt_file, root)
    first = media.check_image(first_frame, root) if first_frame else None
    last = media.check_image(last_frame, root) if last_frame else None
    out_dir = common.inside(out, root)
    if out_dir.exists() and not out_dir.is_dir():
        raise ContractError("--out must be a directory.")
    target = out_dir / f"{scene_id}-{seed}.mp4"
    if target.exists():
        raise ContractError("The output clip already exists; use another --scene-id or --seed.")

    genvideo.require_platform()
    python, entry, home = genvideo.resources()
    engine = home.parent
    genvideo.require_models(home)
    _, ffprobe = genvideo.tools()
    if genvideo.gpu_info() is None:
        raise genvideo.with_hint(StationMissing("nvidia-smi is missing or reports no GPU."),
                                 genvideo.DOCS_HINT)
    genvideo.require_ram()

    tmp_root = engine / "tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)
    work = tmp_root / f"genvideo-{uuid.uuid4().hex[:8]}"
    work.mkdir()
    redact = redactor([engine, root, out_dir, Path(os.path.expanduser("~")), os.environ.get("USERPROFILE", "")])
    try:
        staged_prompt = work / "prompt.txt"
        shutil.copyfile(prompt, staged_prompt)
        task, media_json = media.stage(work, first, last)
        staged_out = work / "out.mp4"
        argv = build_argv(python, entry, home, spec, staged_prompt, staged_out, seed, task, media_json)
        completed = worker_process.run(argv, genvideo.child_env(engine), work, total=timeout,
                                       idle=IDLE_SECONDS, cwd=work)
        failure = _engine_failure(completed, redact)
        if failure:
            raise failure
        if not staged_out.is_file() or staged_out.stat().st_size == 0:
            raise EngineError("FreeVideo did not produce a video.")
        out_dir.mkdir(parents=True, exist_ok=True)
        shutil.move(str(staged_out), str(target))
        try:
            info = probe_output(ffprobe, target)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    finally:
        shutil.rmtree(work, ignore_errors=True)

    lock = genvideo.load_lock()
    return {
        "out": str(out_dir), "scene_id": scene_id, "preset": spec["name"], "seed": seed, "seconds": spec["seconds"],
        "outputs": [{"kind": "genvideo", "path": str(target), **info}],
        "inputs": {"prompt_sha256": common.sha256(prompt),
                   "first_frame_sha256": common.sha256(first) if first else None,
                   "last_frame_sha256": common.sha256(last) if last else None},
        "engine_argv": [LOCAL if redact(item) != item else item for item in argv],
        "timings": {"total": round(time.monotonic() - started, 1),
                    "engine": round(completed.elapsed_seconds, 1)},
        "engine": {"freevideo": genvideo.engine_version(lock), "contract": genvideo.CONTRACT},
        "license_note": LICENSE_NOTE,
    }
