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
LICENSE_NOTE = ("MiniMax H3 Community License — public posting allowed, global platforms included without geo-blocking "
                "(owner decision 2026-11-29, accepting the V.4 territory risk: EU, UK, KR, US excluded by the licence): "
                "label it as AI-generated, never impersonate real people or brands; third-party use of generation "
                "(V.2/V.5) is not set up")
SHORT_TOLERANCE = 0.5
LONG_TOLERANCE = 1.0
DRIVE_ONLY = re.compile(r"^[A-Za-z]:$")
# A private path counts only as a whole component: not glued to a name character before or after it
# (`...\\Probe2` is not `...\\Probe`; a final "." that ends a sentence still closes it).
BEFORE = r"(?<!\w)"
AFTER = r"(?![\w-]|\.\w)"
AFTER_DRIVE = r"(?=[\\/])"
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
    text = str(path).rstrip("\\/")
    if not text:
        return set()
    back = text.replace("/", "\\")
    return {text, text.replace("\\", "/"), back, back.replace("\\", "\\\\")}


def _needle(text):
    after = AFTER_DRIVE if DRIVE_ONLY.match(text) else AFTER
    return BEFORE + re.escape(text) + after


def redactor(privates):
    """-> function replacing every private path by `[local path]`.

    Four spellings per path (as given, forward slashes, backslashes, and the doubled backslashes of a Python
    repr such as an OSError message), longest first, case-insensitive on Windows. A trailing separator is
    dropped so `D:\\` or a profile ending in a slash still matches; a path matches only as whole components,
    so `...\\Probe2` is left alone when `...\\Probe` is private (a drive root needs a separator after it).
    """
    needles = sorted({v for p in privates for v in _variants(p)}, key=len, reverse=True)
    flags = re.IGNORECASE if os.name == "nt" else 0
    pattern = re.compile("|".join(_needle(n) for n in needles), flags) if needles else None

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


def check_clip(info: dict, seconds: int) -> None:
    """Refuse a clip without sound or whose length is outside [seconds - 0.5, seconds + 1.0] (frame rounding adds ~0.2 s)."""
    if int(info.get("audio_channels") or 0) < 1:
        raise EngineError("The generated clip has no audio stream.")
    duration = float(info.get("duration") or 0)
    if duration <= 0:
        raise EngineError("The generated clip duration could not be read.")
    low, high = seconds - SHORT_TOLERANCE, seconds + LONG_TOLERANCE
    if not low <= duration <= high:
        raise EngineError(f"The generated clip lasts {duration:.3f}s but {seconds}s was requested "
                          f"(allowed {low:g}-{high:g}s).")


def rejected_name(target: Path) -> Path:
    """`<scene>-<seed>.mp4` -> `<scene>-<seed>.rejected.mp4`, next to it."""
    return target.with_name(f"{target.stem}.rejected{target.suffix}")


def _file_error(exc: OSError, redact) -> EngineError:
    """An OSError without its file names (only type, errno, strerror), still passed through the path filter."""
    text = f"A file operation failed ({type(exc).__name__}, errno {exc.errno}): {exc.strerror or 'unknown error'}"
    return EngineError(redact(text))


def _deliver(staged_out: Path, target: Path, out_dir: Path, ffprobe, seconds: int) -> dict:
    """Move the clip to `--out`, probe and check it. A failed check keeps it as `.rejected.mp4`; a failed probe removes it."""
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(staged_out), str(target))
    try:
        info = probe_output(ffprobe, target)
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    try:
        check_clip(info, seconds)
    except EngineError as exc:
        rejected = rejected_name(target)
        try:
            os.replace(target, rejected)
        except OSError:
            # e.g. an older rejected clip is open in a player: never leave a refused clip under the real name
            target.unlink(missing_ok=True)
            raise genvideo.with_hint(exc, f"Không giữ được {rejected.name} (file cũ đang mở?); đóng file đó, "
                                          "đổi --seed rồi chạy lại.") from None
        raise genvideo.with_hint(exc, f"Xem {rejected.name} trong --out; đổi --seed rồi chạy lại.") from None
    return info


def generate(prompt_file, out, preset=None, seconds=None, seed=DEFAULT_SEED, scene_id=DEFAULT_SCENE,
             first_frame=None, last_frame=None, timeout=DEFAULT_TIMEOUT) -> dict:
    started = time.monotonic()
    spec = presets.resolve(preset, seconds)
    check_options(seed, scene_id, timeout)
    root = common.station()
    privates = [root, Path(os.path.expanduser("~")), os.environ.get("USERPROFILE", "")]
    redact = redactor(privates)
    try:
        out_dir = common.inside(out, root)
        privates.append(out_dir)
        redact = redactor(privates)
        return _generate(spec, root, out_dir, prompt_file, first_frame, last_frame, seed, scene_id, timeout,
                         started, privates)
    except OSError as exc:
        raise _file_error(exc, redact) from None


def _generate(spec, root, out_dir, prompt_file, first_frame, last_frame, seed, scene_id, timeout, started,
              privates) -> dict:
    prompt = media.check_prompt(prompt_file, root)
    first = media.check_image(first_frame, root) if first_frame else None
    last = media.check_image(last_frame, root) if last_frame else None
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
    redact = redactor([engine, *privates])
    inputs = {"prompt_sha256": common.sha256(prompt),
              "first_frame_sha256": common.sha256(first) if first else None,
              "last_frame_sha256": common.sha256(last) if last else None}

    try:
        tmp_root = engine / "tmp"
        tmp_root.mkdir(parents=True, exist_ok=True)
        work = tmp_root / f"genvideo-{uuid.uuid4().hex[:8]}"
        work.mkdir()
    except OSError as exc:
        raise _file_error(exc, redact) from None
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
        info = _deliver(staged_out, target, out_dir, ffprobe, spec["seconds"])
    except OSError as exc:
        raise _file_error(exc, redact) from None
    finally:
        shutil.rmtree(work, ignore_errors=True)

    lock = genvideo.load_lock()
    return {
        "out": str(out_dir), "scene_id": scene_id, "preset": spec["name"], "seed": seed, "seconds": spec["seconds"],
        "outputs": [{"kind": "genvideo", "path": str(target), **info}],
        "inputs": inputs,
        "engine_argv": [LOCAL if redact(item) != item else item for item in argv],
        "timings": {"total": round(time.monotonic() - started, 1),
                    "engine": round(completed.elapsed_seconds, 1)},
        "engine": {"freevideo": genvideo.engine_version(lock), "contract": genvideo.CONTRACT},
        "license_note": LICENSE_NOTE,
    }
