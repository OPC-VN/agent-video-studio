"""MiniMax-H3 text/image-to-video through the local FreeVideo engine (installed in the OpcOS runtime).

The engine lives outside Git at `runtime/engines/agent-video-studio/freevideo-h3` (E below) and brings its
own Python environment, so this package only builds argv lists and a clean environment. Standard library only.
"""
import json
import os
import shutil
import subprocess
import sys
from importlib import resources as importlib_resources
from pathlib import Path

from video_studio import API_VERSION, _env
from video_studio.contract import ContractError, StationMissing

RESOURCE = "freevideo-h3"
LOCK_NAME = "freevideo-h3.json"
CONTRACT = API_VERSION
DOCS_HINT = "docs/MINIMAX-H3.md"
PREPARED_FORMAT_HINT = "docs/MINIMAX-H3.md#lệch-prepared_format"
RAM_ENV = "VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB"
MIN_FREE_RAM_GIB = 24.0
ENV_WHITELIST = ("SystemRoot", "WINDIR", "PATH", "PATHEXT", "USERNAME", "NUMBER_OF_PROCESSORS",
                 "PROCESSOR_ARCHITECTURE",
                 "SystemDrive", "ComSpec", "ProgramData", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432",
                 "CUDA_PATH")
REQUIRED_FILES = (
    "models/encoder/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
    "models/vdn/latent_upscaler/minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors",
    "models/vdn/h3-base/model_index.json",
)
SAMPLING_CACHE = ("models/vdn/sampling-cache", "adaln-tables-v2-*")


def with_hint(exc, hint):
    """Attach the one-line `hint` the JSON failure object carries next to `error`."""
    exc.hint = hint
    return exc


def platform_ok() -> bool:
    return sys.platform == "win32"


def require_platform():
    if not platform_ok():
        raise with_hint(StationMissing("MiniMax-H3 (FreeVideo) runs only on Windows with an NVIDIA GPU."), DOCS_HINT)


def load_lock() -> dict:
    """The pinned engine lock shipped inside the package."""
    text = (importlib_resources.files("video_studio") / "locks" / LOCK_NAME).read_text(encoding="utf-8")
    return json.loads(text)


def engine_version(lock=None) -> str:
    tag = (lock or load_lock())["upstream"]["tag"]
    return tag[1:] if tag.startswith("v") else tag


def engine_dir() -> Path:
    value = _env.runtime_resource("engines", RESOURCE)
    if not value or not Path(value).is_dir():
        raise with_hint(StationMissing("FreeVideo runtime is missing."), DOCS_HINT)
    return Path(value)


def resources():
    """-> (python: str, entry: Path, home: Path). Raises StationMissing when the engine is not installed."""
    engine = engine_dir()
    home = engine / "home"
    python = home / "envs" / "unified" / "Scripts" / "python.exe"
    entry = engine / "src" / "freevideo_engine" / "installed_entry.py"
    if not python.is_file() or not entry.is_file():
        raise with_hint(StationMissing("FreeVideo runtime is incomplete (Python or entry point missing)."),
                        DOCS_HINT)
    return str(python), entry, home


def missing_files(home: Path) -> list:
    """Names of files the engine needs before a render; absent ones would make it download from the network."""
    missing = []
    try:
        ready = json.loads((home / "machine.json").read_text(encoding="utf-8")).get("ready") is True
    except (OSError, ValueError, AttributeError):
        ready = False
    if not ready:
        missing.append("machine.json")
    missing += [rel for rel in REQUIRED_FILES if not (home / rel).is_file()]
    folder, pattern = SAMPLING_CACHE
    if not any(p.is_dir() for p in (home / folder).glob(pattern)):
        missing.append(f"{folder}/{pattern}")
    return missing


def expected_prepared_format() -> str:
    """Weight format the lock pins (`setup --prepared-format int8` records it as `int8_convrot` in machine.json)."""
    return load_lock()["runtime"]["prepared_format"]


def prepared_format_problem(home: Path):
    """None when machine.json records the pinned weight format, otherwise a one-line explanation."""
    expected = expected_prepared_format()
    try:
        found = json.loads((home / "machine.json").read_text(encoding="utf-8")).get("prepared_format")
    except (OSError, ValueError, AttributeError):
        return None  # missing or unreadable machine.json is reported by missing_files
    if found == expected:
        return None
    return f"FreeVideo was prepared as {found if found else 'none'}; this build expects {expected} (prepared_format)."


def require_models(home: Path):
    problem = prepared_format_problem(home)
    if problem:
        raise with_hint(StationMissing(problem), PREPARED_FORMAT_HINT)
    missing = missing_files(home)
    if missing:
        raise with_hint(StationMissing(f"FreeVideo model files are missing: {', '.join(missing)}."), DOCS_HINT)


def tools():
    ffmpeg, ffprobe = _env.musetalk_ffmpeg_tools()
    if not ffmpeg or not ffprobe:
        raise with_hint(StationMissing("FFmpeg/FFprobe is missing."), DOCS_HINT)
    return ffmpeg, ffprobe


def pinned_commit(engine: Path):
    """Commit SHA of the detached source checkout, read from the file (git is never called)."""
    try:
        value = (engine / "src" / ".git" / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value or None


def child_env(engine: Path) -> dict:
    """Environment built from scratch: a short whitelist plus the engine variables. No tokens, no endpoints."""
    env = {name: os.environ[name] for name in ENV_WHITELIST if name in os.environ}
    home, profile, tmp = engine / "home", engine / "profile", engine / "tmp"
    cache = home / "kernel-cache"
    env.update({
        "FREEVIDEO_HOME": str(home), "FREEVIDEO_AGENT": "0", "FREEVIDEO_RUNTIME_ALIAS": "0",
        "HOME": str(profile), "USERPROFILE": str(profile),
        "LOCALAPPDATA": str(profile / "AppData" / "Local"), "APPDATA": str(profile / "AppData" / "Roaming"),
        "TEMP": str(tmp), "TMP": str(tmp),
        "TORCH_HOME": str(home / "torch-home"), "XDG_CACHE_HOME": str(home / "xdg-cache"),
        "PIP_CACHE_DIR": str(home / "downloads" / "pip-cache"), "HF_HOME": str(home / "downloads" / "huggingface"),
        "TRITON_CACHE_DIR": str(cache / "triton"), "CUDA_CACHE_PATH": str(cache / "cuda"),
        "TORCHINDUCTOR_CACHE_DIR": str(cache / "inductor"),
        "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONUTF8": "1",
    })
    return env


def ram_gib():
    """-> (total, available) in GiB from GlobalMemoryStatusEx, or None when it cannot be read (not Windows)."""
    if sys.platform != "win32":
        return None
    import ctypes

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    gib = 1024 ** 3
    return round(status.ullTotalPhys / gib, 1), round(status.ullAvailPhys / gib, 1)


def min_free_ram() -> float:
    raw = (os.environ.get(RAM_ENV) or "").strip()
    if not raw:
        return MIN_FREE_RAM_GIB
    try:
        value = float(raw)
    except ValueError:
        value = 0.0
    if not value > 0 or value != value or value == float("inf"):
        raise ContractError(f"{RAM_ENV} must be a positive number of GiB.")
    return value


def ram_status() -> dict:
    """{total, available, minimum, ok}; ok is True when RAM cannot be read (nothing to refuse on)."""
    minimum = min_free_ram()
    reading = ram_gib()
    if reading is None:
        return {"total": None, "available": None, "minimum": minimum, "ok": True}
    total, available = reading
    return {"total": total, "available": available, "minimum": minimum, "ok": available >= minimum}


def require_ram() -> dict:
    status = ram_status()
    if not status["ok"]:
        raise with_hint(ContractError(
            f"Free RAM is {status['available']} GiB; the engine needs at least {status['minimum']:g} GiB."),
            "Đóng các ứng dụng nặng RAM (trình duyệt, Docker, máy ảo) rồi chạy lại.")
    return status


def gpu_info():
    """{name, vram_gib, vram_free_gib} from nvidia-smi, or None when the tool or the GPU is missing."""
    exe = shutil.which("nvidia-smi")
    if not exe:
        return None
    try:
        done = subprocess.run([exe, "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
                              capture_output=True, text=True, timeout=30)
        if done.returncode:
            return None
        name, total, free = [part.strip() for part in done.stdout.strip().splitlines()[0].split(",")]
        return {"name": name, "vram_gib": round(float(total) / 1024, 1), "vram_free_gib": round(float(free) / 1024, 1)}
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None
