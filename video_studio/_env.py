"""_env.py — MỘT nơi duy nhất trong package quyết định trạm video, bản HyperFrames, node, ffmpeg,
font nằm ở đâu.

Package sống trong repo; trạm video (project đang dựng, seed, skill cho agent, nháp, cache)
sống trên máy người dùng. Hai bên không giả định vị trí của nhau — mọi đường dẫn đi qua các
hàm dưới đây, đọc biến môi trường MỖI LẦN gọi (không đóng băng lúc import).

Phân giải trạm v2: --station → WS_AGENT_VIDEO_STUDIO → biến cũ → studio.local.json
→ OpcOS → workspaces/ của checkout Git. Cấu hình đọc lại mỗi lần gọi.
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

from .contract import ContractError, StationMissing

STATION_ENV = "WS_AGENT_VIDEO_STUDIO"
VOICE_STATION_ENV = "WS_AGENT_VOICE_STUDIO"
STATION_CACHES = ("/.gemini/config/plugins/", "/.claude/plugins/cache/",
                  "/.codex/plugins/", "/site-packages/")
FORBIDDEN_SLOT_PARTS = {"_confidential", "_private", "_transfer"}

LOCAL_CONFIG = "studio.local.json"
WORKSPACE = "workspaces"                           # trạm nhúng = chính `<repo>/workspaces`
OLD_WORKSPACE = "workspace"                         # bố cục cũ — chỉ để nhận, không bao giờ tạo
STATION_FILE = "station.json"
ENV_FILE = ".env"
ENV_EXAMPLE = ".env.example"
# Hợp đồng F17 — tên chế độ dùng chung với `agent-marketing-team`, `agent-voice-studio`.
MODES = ("embedded", "separate")

# Chỉ môi trường thật được chọn gốc repo và trạm video.
_NEVER_FROM_DOTENV = frozenset({"VIDEO_STUDIO_REPO", STATION_ENV, "VIDEO_STATION", "VIDEO_ROOT"})

# Bản đã qua render hồi quy (PVi-T13, 20/09/2026): cùng index.html, cùng thời lượng, khung
# trùng tới từng điểm ảnh ở 3/6 mốc đo và PSNR 48–59 dB ở phần còn lại, dung lượng lệch
# +0,007 % — với điều kiện `render` khai `-q standard` (xem render.QUALITY).
DEFAULT_HYPERFRAMES_VERSION = "0.8.54"
_EXACT_VERSION = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?$")

DEFAULT_FONT_STACK = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def env(name):
    """Đọc biến `name`: `os.environ` → `<repo>/.env` (CHỈ chế độ embedded) → None.

    Bỏ khoảng trắng; rỗng coi như chưa đặt. Biến môi trường thật LUÔN thắng `.env`: máy đã
    đặt biến (máy chạy lịch) không được để một file lạc vào repo cướp cấu hình.
    """
    val = (os.environ.get(name) or "").strip()
    if val:
        return val
    if name in _NEVER_FROM_DOTENV:
        return None
    return (read_env_file().get(name) or "").strip() or None


def _expand(p):
    # Bóc cặp ngoặc kép/đơn bao quanh (đường dán từ "Copy as path" của Windows có dạng "C:\x").
    p = p.strip()
    if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'":
        p = p[1:-1].strip()
    return os.path.abspath(os.path.expanduser(p))


def rel_path(path, start):
    """Đường của `path` so với `start`, dạng POSIX. Không có đường tương đối ⇒ đường TUYỆT ĐỐI.

    Package và trạm là hai cây ĐỘC LẬP (xem đầu file), nên "không cùng gốc" là chuyện bình
    thường, không phải lỗi. Trên Windows hai cây có thể nằm trên hai Ổ ĐĨA khác nhau, và khi
    đó `os.path.relpath` **ném `ValueError`** chứ không trả gì — không tồn tại chuỗi `..` nào
    đi từ `D:\\` sang `C:\\`. Máy phát triển để mọi thứ trên một ổ nên không bao giờ chạm
    nhánh này; runner CI của GitHub (checkout `D:\\a\\…`, `TEMP` ở `C:\\`) thì chạm mỗi lần.

    Đường tuyệt đối là câu trả lời ĐÚNG cho câu hỏi "nguồn nằm ở đâu", chỉ kém gọn hơn; ném
    lỗi thì mất luôn câu trả lời. Ai đọc giá trị này phải coi nó có thể tuyệt đối.
    """
    try:
        rel = os.path.relpath(path, start)
    except ValueError:
        rel = os.path.abspath(path)
    return rel.replace(os.sep, "/")


def read_json(path):
    """-> (dict, lỗi|None). File không có ⇒ ({}, None); JSON hỏng ⇒ ({}, thông báo)."""
    if not path or not os.path.isfile(path):
        return {}, None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        return {}, f"{path}: {e}"
    if not isinstance(data, dict):
        return {}, f"{path}: không phải object JSON"
    return data, None


# ── repo + trạm ─────────────────────────────────────────────────────────────────────────

def repo_root():
    """Gốc bản clone repo nếu package được cài `-e` từ đó (hoặc VIDEO_STUDIO_REPO); không thì None."""
    r = env("VIDEO_STUDIO_REPO")
    if r:
        return _expand(r)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if (os.path.isfile(os.path.join(here, "pyproject.toml"))
            and os.path.isdir(os.path.join(here, "video_studio"))):
        return here
    return None


def existing_repo():
    """`repo_root()` nếu thư mục đó có thật; không thì None. (`VIDEO_STUDIO_REPO` trỏ vào chỗ
    không tồn tại vẫn được `repo_root()` trả nguyên, để lời báo lỗi nói đúng đường đã đặt.)"""
    r = repo_root()
    return r if r and os.path.isdir(r) else None


def package_repo():
    """Thư mục chứa MÃ đang chạy (nơi có `skills/`, `templates/` đi kèm), kể cả khi
    VIDEO_STUDIO_REPO trỏ chỗ khác."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def local_config(repo=None):
    """Nội dung `<repo>/studio.local.json` (lựa chọn chế độ cài), {} nếu không có."""
    repo = repo or repo_root()
    return read_json(os.path.join(repo, LOCAL_CONFIG))[0] if repo else {}


def mode(repo=None):
    """Chế độ cài đã chọn: `embedded` · `separate` · None (chưa chạy `video-studio init`)."""
    m = (local_config(repo).get("mode") or "").strip()
    return m if m in MODES else None


# ── biến cấu hình: os.environ → <repo>/.env (CHỈ chế độ embedded) ───────────────────────

def env_file(repo=None):
    """`<repo>/.env` khi và CHỈ KHI chế độ là `embedded` và file có thật; không thì None."""
    repo = repo or repo_root()
    if not repo or mode(repo) != "embedded":
        return None
    f = os.path.join(repo, ENV_FILE)
    return f if os.path.isfile(f) else None


def read_env_file(repo=None):
    """Đọc `<repo>/.env` thành dict. Định dạng tối giản, CỐ Ý không hỗ trợ gì thêm:
    `TEN=giá trị` mỗi dòng, bỏ qua dòng trống và dòng `#`, bỏ `export ` đầu dòng, gỡ một
    lớp nháy bao ngoài. Không nội suy `$BIEN`, không nối dòng — mỗi tính năng thêm là một
    cách nữa để một file text trở thành mã chạy được.

    Đọc lại MỖI LẦN gọi (không cache): người dùng sửa `.env` rồi chạy lệnh ngay là chuyện
    thường, và một cache ở đây nghĩa là họ sửa xong mà không có gì đổi.
    """
    f = env_file(repo)
    if not f:
        return {}
    out = {}
    try:
        with open(f, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        if s.startswith("export "):
            s = s[len("export "):]
        name, _, value = s.partition("=")
        name, value = name.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if name:
            out[name] = value
    return out


def embedded_new(repo):
    """Trạm nhúng chuẩn: chính `<repo>/workspaces`, không cần thêm tên trạm."""
    return os.path.join(repo, WORKSPACE)


def embedded_old(repo):
    """Trạm nhúng của bố cục cũ (`<repo>/workspace`) NẾU nó mang dấu trạm và bố cục mới chưa có;
    ngược lại None. Chỉ để NHẬN trạm đã có — `init` mới không bao giờ tạo nó."""
    old = os.path.join(repo, OLD_WORKSPACE)
    if has_marker(old) and not os.path.isdir(embedded_new(repo)):
        return old
    return None


def embedded_station(repo):
    """Trạm nhúng đang dùng: bố cục cũ nếu chỉ có nó (có dấu trạm), không thì `workspaces`."""
    return embedded_old(repo) or embedded_new(repo)


def old_layout_note(repo):
    """Một dòng khuyến nghị đổi chỗ khi `<repo>/workspace` (cũ) còn mang dấu trạm; None nếu không."""
    old = os.path.join(repo, OLD_WORKSPACE)
    if not has_marker(old):
        return None
    new = embedded_new(repo)
    if os.path.isdir(new):
        return (f"có cả {old} (bố cục cũ) lẫn {new}: đang dùng {new}; gộp dữ liệu rồi bỏ {old}")
    return f"đang dùng trạm bố cục cũ {old}; nên đổi tên/dời sang {new}"


_NOTED = set()          # các repo đã nhắc đổi tên trong tiến trình này (mỗi repo một lần)


def note_old_layout(repo):
    """In MỘT dòng nhắc (stderr) mỗi tiến trình, mỗi repo, khi bố cục cũ `workspace` còn mang dấu
    trạm. Dùng chung cho `init` và bộ phân giải, để mọi đường dùng tên cũ đều được nhắc đúng một lần."""
    note = old_layout_note(repo)
    if note and repo not in _NOTED:
        _NOTED.add(repo)
        from . import contract
        contract.log(note)
    return note


def opcos_base():
    """Giá trị `OPCOS_WORKSPACES` (đã `expanduser`, bỏ khoảng trắng) hoặc None khi vắng/rỗng.

    ĐIỂM ĐỌC DUY NHẤT của biến này (`init` và `doctor` đều đi qua đây). Chỉ đọc `os.environ`:
    một `.env` trong repo không được dời trạm."""
    base = (os.environ.get("OPCOS_WORKSPACES") or "").strip()
    return os.path.expanduser(base) if base else None


def station_manifest_path():
    """Tệp khai đi với mã nguồn hoặc với package đã cài."""
    package = Path(__file__).resolve().parent
    root = package.parent
    if (root / "pyproject.toml").is_file():
        return root / "workspace.station.json"
    return package / "workspace.station.json"


def _unique_keys(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"khoá trùng {key!r}")
        data[key] = value
    return data


def _station_object(path, label, *, optional=False):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_keys)
    except FileNotFoundError as exc:
        if optional:
            return {}
        raise ContractError(f"{label}: thiếu {path.name}") from exc
    except (OSError, ValueError, RecursionError) as exc:
        raise ContractError(f"{label}: không đọc được JSON hợp lệ từ {path.name}") from exc
    if not isinstance(data, dict):
        raise ContractError(f"{label}: {path.name} phải chứa object JSON")
    return data


def _station_manifest():
    data = _station_object(station_manifest_path(), "WS_BAD_MANIFEST")
    if (type(data.get("version")) is not int or data["version"] != 2
            or data.get("repo_key") != RUNTIME_REPO_KEY or data.get("station_env") != STATION_ENV
            or data.get("area_id") != "video" or data.get("station_kind") != "studio"
            or data.get("legacy_envs") != ["VIDEO_STATION", "VIDEO_ROOT"]
            or not isinstance(data.get("slots"), dict) or not data["slots"]):
        raise ContractError("WS_BAD_MANIFEST: tệp khai trạm video v2 không hợp lệ")
    return data


def _in_install_cache(path):
    for candidate in (os.path.abspath(path), os.path.realpath(path)):
        normalized = candidate.replace("\\", "/").casefold().rstrip("/") + "/"
        if any(segment in normalized for segment in STATION_CACHES):
            return True
    return False


def checked_station(value):
    """Chuẩn hoá đường đã chọn và chặn đích nằm trong vùng cài đặt."""
    path = _expand(os.fspath(value))
    if _in_install_cache(path):
        raise StationMissing(f"{UNSET_HINT} Đích nằm trong bộ nhớ đệm cài đặt: {path}")
    return path


def _opcos_station_target(repo_key, manifest=None):
    root = (os.environ.get("OPCOS_ROOT") or "").strip()
    base = opcos_base()
    if not root and not base:
        return None
    base = os.path.abspath(base) if base else None
    root = _expand(root) if root else os.path.dirname(base)
    resolver = os.path.join(root, "system", "operations", "lib", "ws_resolve.py")
    if not os.path.isfile(resolver):
        raise ContractError(f"WS_BAD_CONFIG: không tìm thấy bộ phân giải trạm OpcOS: {resolver}")
    command = [sys.executable, resolver, "station", repo_key]
    if manifest is not None:
        command.extend(("--manifest", str(manifest)))
    names = ("SystemRoot", "WINDIR", "PATH", "TEMP", "TMP", "HOME", "USERPROFILE",
             "OPCOS_ROOT", "OPCOS_WORKSPACES", "OPCOS_STATE_DIR")
    child_env = {name: os.environ[name] for name in names if name in os.environ}
    child_env.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    if base:
        child_env["OPCOS_WORKSPACES"] = base
    if "OPCOS_ROOT" in child_env:
        child_env["OPCOS_ROOT"] = root
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", env=child_env,
                                stdin=subprocess.DEVNULL, timeout=30)
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        raise ContractError(f"WS_BAD_CONFIG: không chạy được bộ phân giải trạm OpcOS: {exc}") from exc
    if result.returncode:
        error = StationMissing if result.returncode == 3 else ContractError
        raise error(result.stderr or f"WS_BAD_CONFIG: bộ phân giải thoát mã {result.returncode}")
    lines = result.stdout.splitlines()
    if len(lines) != 1 or not Path(lines[0]).is_absolute() or "\x00" in lines[0]:
        raise ContractError("WS_BAD_CONFIG: bộ phân giải trạm OpcOS phải trả đúng một đường tuyệt đối")
    return checked_station(lines[0])


def opcos_station_target():
    """Đích do OpcOS trả về, hoặc None khi cài riêng."""
    return _opcos_station_target(RUNTIME_REPO_KEY, station_manifest_path())


def opcos_station():
    """Trả đích OpcOS nếu đã mang dấu trạm. `resolve_station()` giữ thứ tự chọn riêng."""
    path = opcos_station_target()
    return path if path and has_marker(path) else None


# ── tài nguyên chạy (runtime) của OpcOS ────────────────────────────────────────────────

RUNTIME_REPO_KEY = "agent-video-studio"
_RUNTIME_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def runtime_root(environ=None, home=None, isfile=None, repo_fallback=False):
    """Gốc R của tài nguyên chạy OpcOS, hoặc None khi máy không có OpcOS.

    Luật đích (hợp đồng runtime-resource-v1): `$OPCOS_RUNTIME` → `$OPCOS_ROOT/runtime` →
    (có `<home>/OpcOS/paths.json` thì `<home>/OpcOS/runtime`) → None. CHỈ đọc `environ`
    (mặc định `os.environ`), không đọc `.env`: một file trong repo không được dời nơi đặt venv.
    Ba tham số tuỳ chọn để test và vỏ cài truyền môi trường/home giả.
    """
    environ = os.environ if environ is None else environ
    isfile = os.path.isfile if isfile is None else isfile

    def val(name):
        return (environ.get(name) or "").strip()

    if val("OPCOS_RUNTIME"):
        return os.path.expanduser(val("OPCOS_RUNTIME"))
    if val("OPCOS_ROOT"):
        return os.path.join(os.path.expanduser(val("OPCOS_ROOT")), "runtime")
    home = home or os.path.expanduser("~")
    opcos = os.path.join(home, "OpcOS")
    if isfile(os.path.join(opcos, "paths.json")):
        return os.path.join(opcos, "runtime")
    if repo_fallback:
        # Nhánh cài riêng (RUNTIME-INSTALL.md mục 10): máy không có OpcOS thì tài nguyên nằm ở `runtime/`
        # cạnh bản clone repo (gitignored). Chỉ bật khi người gọi xin: các engine cũ giữ đường lùi riêng.
        repo = (environ.get("VIDEO_STUDIO_REPO") or "").strip()
        repo = os.path.expanduser(repo) if repo else None
        if repo is None and environ is os.environ:
            repo = existing_repo()
        if repo and os.path.isdir(repo):
            return os.path.join(repo, "runtime")
    return None


def runtime_resource(category, resource_key, environ=None, home=None, isfile=None, repo_fallback=False):
    """`R/<category>/agent-video-studio/<resource_key>` hoặc None khi máy không có OpcOS.

    Khoá sai (rỗng, có dấu ngăn đường, `..`, khoảng trắng) ⇒ `ValueError` — kiểm TRƯỚC khi tính R,
    để lỗi gọi không bị che bởi máy không có OpcOS. Không tạo thư mục, không kiểm tồn tại.
    """
    for label, key in (("category", category), ("resource_key", resource_key)):
        if not isinstance(key, str) or not _RUNTIME_KEY.match(key) or key.endswith("."):
            raise ValueError(f"{label} không hợp lệ: {key!r}")
    root = runtime_root(environ, home, isfile, repo_fallback)
    if not root:
        return None
    return os.path.join(root, category, RUNTIME_REPO_KEY, resource_key)


def runtime_venv_python(resource_key):
    """Python TUYỆT ĐỐI của venv `venvs/<resource_key>` ngoài trạm nếu nó đã tồn tại, ngược lại None."""
    venv = runtime_resource("venvs", resource_key)
    if not venv:
        return None
    rel = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
    py = os.path.join(venv, *rel)
    return os.path.abspath(py) if os.path.isfile(py) else None


def musetalk_child_env():
    """Minimal process environment; no inherited credentials or user configuration."""
    allowed = ("SystemRoot", "WINDIR", "PATH", "PATHEXT", "TEMP", "TMP", "USERNAME")
    result = {name: os.environ[name] for name in allowed if name in os.environ}
    result.update({"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
                   "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1"})
    return result


def musetalk_ffmpeg_tools():
    """Resolve tools without loading repository dotenv configuration."""
    directory = (os.environ.get("FFMPEG_DIR") or "").strip()
    search_path = _expand(directory) if directory else None
    return shutil.which("ffmpeg", path=search_path), shutil.which("ffprobe", path=search_path)


def has_marker(path):
    """Thư mục có phải một trạm video không: có station.json, có projects/, hoặc là trạm đời
    cũ (trước khi có station.json) có seed `demo/hyperframes.json`."""
    if not path or not os.path.isdir(path):
        return False
    return (os.path.isfile(os.path.join(path, STATION_FILE))
            or os.path.isdir(os.path.join(path, "projects"))
            or os.path.isfile(os.path.join(path, "demo", "hyperframes.json")))


def _upgrade_local_station(path, config, selected, report):
    """Đồng bộ khóa station tuyệt đối để script và runtime đọc cùng đích."""
    updated = {**config, "station": selected}
    refreshing = "station" in config
    try:
        if _in_install_cache(path) or path.is_symlink():
            raise PermissionError("tệp ở trong bộ nhớ đệm cài đặt hoặc là liên kết")
        mode = stat.S_IMODE(path.stat().st_mode)
        if not mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH) or not os.access(path, os.W_OK):
            raise PermissionError("tệp chỉ đọc")
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                                             prefix=".studio-local-", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(updated, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            temporary.chmod(mode)
            current = _station_object(path, "WS_BAD_CONFIG")
            if current == updated:
                return  # một tiến trình khác đã nâng cùng cấu hình
            if current != config:
                raise OSError("tệp vừa thay đổi")
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    except (OSError, ContractError) as exc:
        reason = " ".join(str(exc).splitlines())
        action = "cập nhật" if refreshing else "nâng"
        detail = f"không {action} được {LOCAL_CONFIG}: {reason}. Lượt này vẫn dùng đường trạm đã phân giải."
        if report is None:
            print(f"Cảnh báo: {detail}", file=sys.stderr)
        else:
            report(False, detail)
    else:
        if report is not None:
            detail = ("đã cập nhật khóa station theo đường trạm nhúng" if refreshing else
                      "đã thêm khóa station, giữ station_path và các khóa cũ")
            report(True, detail)


def resolve_station(station=None, *, entity=None, report_upgrade=None):
    """Trả (gốc trạm, nguồn) theo hợp đồng v2, hoặc (None, "unset")."""
    manifest = _station_manifest()
    explicit = station or env(STATION_ENV)
    if explicit:
        return checked_station(explicit), "--station" if station else STATION_ENV
    repo = existing_repo()
    config_path = Path(repo) / LOCAL_CONFIG if repo else Path(package_repo()) / LOCAL_CONFIG
    if entity:
        config = _station_object(config_path, "WS_BAD_CONFIG", optional=True) if repo else {}
        entities = config.get("entities", {})
        value = entities.get(entity) if isinstance(entities, dict) else None
        if not isinstance(value, str) or not value.strip():
            raise ContractError(f"WS_ENTITY_UNKNOWN: không có pháp nhân {entity!r}")
        value = value.strip()
        if not Path(value).is_absolute() or any(char in value for char in "\x00\r\n"):
            raise ContractError(f"WS_BAD_CONFIG: entities[{entity!r}] phải là đường tuyệt đối")
        return checked_station(value), LOCAL_CONFIG
    for name in manifest["legacy_envs"]:
        value = env(name)
        if not value:
            continue
        selected = checked_station(value)
        if not os.path.exists(selected):
            raise ContractError(f"WS_STALE_LEGACY_ENV: {name} trỏ tới đường không còn: {selected}")
        warnings.warn(f"Đang dùng biến cũ {name}. Chuyển sang {STATION_ENV} (thay VIDEO_STATION).",
                      DeprecationWarning, stacklevel=2)
        return selected, name
    config = _station_object(config_path, "WS_BAD_CONFIG", optional=True) if repo else {}
    value = config.get("station", config.get("station_path"))
    if value is not None and not isinstance(value, str):
        raise ContractError(f"WS_BAD_CONFIG: {LOCAL_CONFIG} phải khai đường trạm dạng chuỗi")
    if value and value.strip():
        value = os.path.expanduser(value.strip())
        flat = value.replace("\\", "/").rstrip("/")
        # Lựa chọn embedded nhận cả bố cục cũ đã có dữ liệu, kể cả khi checkout được dời.
        embedded = (config.get("mode") == "embedded" and (Path(repo) / ".git").exists()
                    and (config.get("station_path") in (WORKSPACE, OLD_WORKSPACE)
                         or flat in (WORKSPACE, OLD_WORKSPACE)))
        if embedded:
            note_old_layout(repo)
            selected = checked_station(embedded_station(repo))
        elif "station" in config or config.get("mode") == "separate" or flat not in (WORKSPACE, OLD_WORKSPACE):
            selected = checked_station(os.path.join(repo, value))
        else:
            selected = None
        if selected:
            if "station" not in config or (embedded and config["station"] != selected):
                _upgrade_local_station(config_path, config, selected, report_upgrade)
            return selected, LOCAL_CONFIG
    integrated = opcos_station_target()
    if integrated:
        return integrated, "opcos"
    if (repo and (Path(repo) / ".git").exists()
            and not _in_install_cache(repo) and not _in_install_cache(package_repo())):
        target = embedded_station(repo)
        note_old_layout(repo)
        source = "workspace" if target == os.path.join(repo, OLD_WORKSPACE) else "workspaces"
        return checked_station(target), source
    return None, "unset"


#: Câu chung cho mọi thông báo "chưa có trạm" (mã 3) và `doctor`: không nêu tên thư mục nào.
OLD_DATA_HINT = "Có dữ liệu cũ ở nơi khác? Dùng `--station <đường>`."

UNSET_HINT = ("WS_STATION_UNSET: chưa chọn trạm video. Đặt biến "
              "WS_AGENT_VIDEO_STUDIO=<thư mục trạm> hoặc dùng --station. " + OLD_DATA_HINT)


def init_command(st):
    """Lệnh dựng đúng trạm `st`: trạm là `<repo>/workspaces/` (hoặc `<repo>/workspace/` của
    bố cục cũ) ⇒ `video-studio init` (embedded); trạm khác ⇒ `init --station "<st>"`. Khuyên
    `--station <repo>/workspaces` là khuyên dựng một trạm "ngoài repo" nằm trong repo —
    đúng thứ hai-nguồn-sự-thật mà F17 chặn."""
    repo = existing_repo()
    here = os.path.normcase(os.path.abspath(st)) if st else None
    if repo and here in (os.path.normcase(embedded_new(repo)),
                         os.path.normcase(os.path.join(repo, OLD_WORKSPACE))):
        return "video-studio init"
    return f'video-studio init --station "{st}"'


def station_dir():
    """Gốc trạm đang phân giải; chưa chọn được trạm nào ⇒ `StationMissing` (mã 3)."""
    st = resolve_station()[0]
    if not st:
        raise StationMissing(UNSET_HINT)
    return st


def station_info(station=None):
    """Nội dung `station.json` của trạm ({} nếu chưa có, hỏng, hoặc chưa chọn trạm nào)."""
    st = station or resolve_station()[0]
    return read_json(os.path.join(st, STATION_FILE))[0] if st else {}


def station_slot(key, station=None, *, required=False, overrides=True):
    """Trả đích ô, kể cả trước khi thư mục được tạo nếu người gọi đang dựng trạm."""
    base = Path(checked_station(station) if station is not None else station_dir())
    manifest = _station_manifest()
    marker = base / STATION_FILE
    _check_slot_path(marker, base)
    info = _station_object(marker, "WS_BAD_STATION_JSON", optional=True)
    slots = info.get("slots", {})
    if not isinstance(slots, dict):
        raise ContractError("WS_BAD_STATION_JSON: slots phải là object")
    local = slots.get(key)
    default = manifest["slots"].get(key)
    if local is None and default is None:
        raise ContractError(f"WS_SLOT_UNDECLARED: chưa khai slot {key}")
    override = None
    if overrides:
        override = env(f"{STATION_ENV}__SLOT_{key.upper()}")
        for entry in (local, default):
            if not override and isinstance(entry, dict) and entry.get("legacy_env"):
                override = env(entry["legacy_env"])
    if key == "projects" and station is None and overrides:
        override = override or env("HYPERFRAMES_WORKDIR")
    if override:
        if not Path(override).is_absolute():
            raise ContractError(f"WS_BAD_CONFIG: biến chọn slot {key} phải là đường tuyệt đối")
        target = Path(checked_station(override))
        _check_slot_path(target)
    else:
        # projects_dir của trạm đời cũ vẫn đọc được khi chưa có slots.projects.
        legacy = info.get("projects_dir") if key == "projects" else None
        relative = local if local is not None else legacy if legacy is not None else default
        if isinstance(relative, dict):
            relative = relative.get("path")
        if not isinstance(relative, str) or not relative:
            raise ContractError(f"WS_BAD_STATION_JSON: đường của slot {key} không hợp lệ")
        relative = relative.replace("\\", "/")
        if (Path(relative).anchor or ":" in relative
                or any(part in ("", ".", "..") or part.endswith((" ", "."))
                       for part in relative.split("/"))
                or any(char in relative for char in '<>|?*"\x00\r\n')):
            raise ContractError(f"WS_SLOT_OUTSIDE_STATION: đường của slot {key} phải nằm trong trạm")
        target = base / relative
        _check_slot_path(target, base)
        checked_station(target)
    if required and not target.is_dir():
        raise StationMissing(f"WS_SLOT_MISSING: chưa có thư mục {target}")
    return str(target)


def _check_slot_path(path, base=None):
    real = path.resolve()
    if any(part.casefold() in FORBIDDEN_SLOT_PARTS for candidate in (path, real)
           for part in candidate.parts):
        raise ContractError(f"WS_SLOT_FORBIDDEN: đích slot thuộc vùng cấm: {path}")
    if base is not None and not real.is_relative_to(base.resolve()):
        raise ContractError(f"WS_SLOT_OUTSIDE_STATION: đích slot nằm ngoài trạm: {path}")


def projects_dir(station=None):
    """Thư mục chứa project của trạm đang dùng."""
    return station_slot("projects", station)


# ── HyperFrames ─────────────────────────────────────────────────────────────────────────

def check_version(v, origin="HYPERFRAMES_VERSION"):
    v = (v or "").strip()
    if not _EXACT_VERSION.match(v):
        raise ContractError(
            f"{origin}={v!r} không phải một bản cụ thể (x.y.z). Không dùng latest/^/~: lịch chạy "
            "phải gọi đúng bản đã kiểm, nâng bản là việc có chủ đích (`video-studio doctor "
            "--check-updates` chỉ báo).")
    return v


def hyperframes_version(station=None):
    """HYPERFRAMES_VERSION → station.json hyperframes_version (của `station`, mặc định trạm đang
    phân giải) → mặc định. Luôn trả bản đã kiểm định dạng."""
    v = env("HYPERFRAMES_VERSION")
    if v:
        return check_version(v)
    sv = station_info(station).get("hyperframes_version")
    if sv:
        return check_version(str(sv), "station.json hyperframes_version")
    return DEFAULT_HYPERFRAMES_VERSION


def hyperframes_spec(version=None):
    """Chuỗi gói cho npx: `hyperframes@<bản cụ thể>`."""
    return "hyperframes@" + check_version(version or hyperframes_version())


# ── công cụ ngoài ───────────────────────────────────────────────────────────────────────

def _tool(name, dir_var):
    d = env(dir_var)
    if d:
        found = shutil.which(name, path=_expand(d))
        if found:
            return found
    return shutil.which(name)


def node_exe():
    return _tool("node", "NODE_DIR")


def npx_exe():
    """npx: NODE_DIR → PATH. Windows trả `npx.cmd` — gọi bằng argv list, `shell=False`."""
    return _tool("npx", "NODE_DIR")


def npm_exe():
    return _tool("npm", "NODE_DIR")


def ytdlp_exe():
    """yt-dlp: YTDLP_DIR → PATH. Chỉ `reference fetch` cần; không có thì None."""
    return _tool("yt-dlp", "YTDLP_DIR")


# `brew install ffmpeg-full` là keg-only: KHÔNG link vào /opt/homebrew/bin. Bản `ffmpeg` core ở
# đó (nếu có) không còn libfreetype/libass ⇒ không có `drawtext`/`subtitles`/`ass` (đo trên Mac
# mini 01/10/2026). Keg phải thắng PATH, nếu không máy có cả hai bản sẽ dùng bản thiếu bộ lọc.
_KEG_FFMPEG_FULL = ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin")
# Bộ lọc chữ: `subtitles` (đốt phụ đề — `edit`), `drawtext`/`ass` (chữ/phụ đề ASS — runner
# truyện của marketing-team dùng chung ffmpeg này).
TEXT_FILTERS = ("drawtext", "subtitles", "ass")
_FILTER_LINE = re.compile(r"^\s*[A-Z.|]{2,4}\s+([A-Za-z0-9_]+)\s+\S+->\S+", re.M)


def _ff_tool(name):
    """FFMPEG_DIR → (macOS) keg `ffmpeg-full` → PATH."""
    d = env("FFMPEG_DIR")
    if d:
        found = shutil.which(name, path=_expand(d))
        if found:
            return found
    if sys.platform == "darwin":
        for k in _KEG_FFMPEG_FULL:
            found = shutil.which(name, path=k)
            if found:
                return found
    return shutil.which(name)


def ffmpeg_exe():
    return _ff_tool("ffmpeg")


def ffprobe_exe():
    return _ff_tool("ffprobe")


def ffmpeg_filters(exe=None):
    """Tên bộ lọc của ffmpeg (`-hide_banner -filters`). None = không có/không chạy được."""
    exe = exe or ffmpeg_exe()
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
                           timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    names = set(_FILTER_LINE.findall(r.stdout or ""))
    return names if (r.returncode == 0 and names) else None


def chrome_bin():
    c = env("CHROME_BIN")
    return _expand(c) if c else None


def font_stack():
    """Stack font CSS: VIDEO_FONT (nếu đặt) đứng đầu, rồi Inter và các font hệ thống."""
    f = env("VIDEO_FONT")
    return f"'{f}', {DEFAULT_FONT_STACK}" if f else DEFAULT_FONT_STACK


def hyperframes_cache():
    """Cache runtime của HyperFrames (Chromium headless, font) — ~/.cache/hyperframes."""
    return os.path.join(os.path.expanduser("~"), ".cache", "hyperframes")


# ── trạm giọng ──────────────────────────────────────────────────────────────────────────

# Nguồn trạm mà repo giọng coi là ĐÃ ĐƯỢC CHỌN. Nguồn còn lại (`default` — nó tự đoán một
# thư mục ở home) không được nhận: đoán hộ trạm của repo khác là đúng cái Đ4 cấm.
_VOICE_CHOSEN = frozenset({"--station", VOICE_STATION_ENV, "VOICE_STATION", "OMNIVOICE_DIR",
                           LOCAL_CONFIG, "opcos", "workspace", "workspaces"})


def _voice_repo_station():
    """Trạm mà repo giọng (cài cùng venv) đã được chọn — None nếu không có repo giọng, nó chưa
    được chọn trạm, hoặc bề mặt của nó khác bản đã biết.

    Chỉ nạp `voice_studio._env` (thư viện chuẩn, không kéo torch). Mọi lỗi ⇒ None: đây là tầng
    thông tin, không được làm hỏng một lệnh video chỉ vì repo giọng đổi nội bộ.
    """
    import importlib
    import importlib.util
    try:
        if importlib.util.find_spec("voice_studio") is None:
            return None
        st, src = importlib.import_module("voice_studio._env").resolve_station()
    except Exception:           # noqa: BLE001 — repo khác, phiên bản khác: im lặng là đúng
        return None
    if not st or src not in _VOICE_CHOSEN:
        return None
    if src in ("workspace", "workspaces") and not os.path.isdir(st):
        return None             # repo giọng chưa init: chưa có trạm giọng nào
    return _expand(st)


def sibling_repo(package):
    """Bản clone repo khác nằm CẠNH repo này (cùng thư mục cha — tên thư mục cha là gì cũng
    được) -> đường repo đó | None.

    Nhận bằng NỘI DUNG, không bằng tên thư mục: có `pyproject.toml` và `<package>/__init__.py`.
    Hai bản clone trở lên cùng khớp ⇒ None (không đoán hộ). Chỉ để GỢI Ý lệnh cài (doctor);
    không phải một tầng phân giải trạm — trạm giọng vẫn do chính repo giọng quyết.
    """
    repo = existing_repo()
    if not repo:
        return None
    me = os.path.normcase(os.path.abspath(repo))
    parent = os.path.dirname(os.path.abspath(repo))
    try:
        names = sorted(os.listdir(parent))
    except OSError:
        return None
    hits = []
    for n in names:
        d = os.path.join(parent, n)
        if os.path.normcase(d) == me:
            continue
        if (os.path.isfile(os.path.join(d, "pyproject.toml"))
                and os.path.isfile(os.path.join(d, package, "__init__.py"))):
            hits.append(d)
    return hits[0] if len(hits) == 1 else None


def voice_station():
    """Trạm giọng: biến chuẩn → biến cũ → repo giọng → OpcOS → None."""
    configured = env(VOICE_STATION_ENV) or env("VOICE_STATION")
    if configured:
        return checked_station(configured)
    engine = env("OMNIVOICE_DIR")
    if engine:
        return checked_station(os.path.dirname(checked_station(engine)))
    selected = _voice_repo_station()
    if selected:
        return selected
    try:
        return _opcos_station_target("agent-voice-studio")
    except (ContractError, StationMissing) as exc:
        reason = " ".join(str(exc).splitlines())
        print(f"Cảnh báo trạm giọng OpcOS: {reason}", file=sys.stderr)
        return None


def voice_engine_dir():
    """Giữ đường engine cũ nếu chính OMNIVOICE_DIR đang chọn trạm giọng."""
    legacy = env("OMNIVOICE_DIR")
    if legacy and not (env(VOICE_STATION_ENV) or env("VOICE_STATION")):
        return checked_station(legacy)
    station = voice_station()
    return os.path.join(station, "omnivoice") if station else None


def filler_source_candidates():
    """Chỗ có thể chứa filler cho short tin (trạm giọng đời cũ giữ ở engine, đời mới ở assets)."""
    out = []
    eng = voice_engine_dir()
    if eng:
        out.append(os.path.join(eng, "assets", "news_short", "fillers"))
    vs = voice_station()
    if vs:
        alt = os.path.join(vs, "assets", "news_short", "fillers")
        if alt not in out:
            out.append(alt)
    return out
