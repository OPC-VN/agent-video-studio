"""styles.py — phong cách phim từ thư viện lemo-opuscar: chỉ mục MIT trong repo, nội dung tải về runtime.

Chỉ mục (`style-index.json` trong thư mục tài sản của thư viện, `_paths.FILM_STYLES_PARTS`) giữ MỘT TẬP KHOÁ cho phép của `style.json`
(trường MIT theo `REUSE.toml` bảng 1): không `line`, không `film`, không chữ Trung. Nội dung từng
phong cách (`STYLE.md`, giấy phép CC-BY-NC-4.0 kèm quyền làm phim) KHÔNG vào repo: `styles fetch --yes`
tải nó vào runtime của người dùng, `<R>/engines/agent-video-studio/lemo-opuscar/`.

Fetch tự viết, không chạy gì của thư viện: SHA ghim ở `locks/lemo-opuscar.json`, `git fetch --depth 1
--filter=blob:none` + sparse non-cone chỉ gồm `style.json`, `STYLE.md`, `LICENSE`, `REUSE.toml`, loại hai slug
và `_template`; hook tắt bằng môi trường sạch (`GIT_*` bị xoá, `core.hooksPath` trỏ thư mục rỗng), không
`setup.sh`, không submodule, symlink thành tệp thường. Lệnh: `video-studio styles fetch | list | show`.
Mã thoát theo `docs/CONTRACT.md`: slug sai/bị loại, SHA lệch, thiếu `--yes` → 2; thiếu git hay chưa fetch → 3;
mạng/git hỏng → 1.
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from importlib import resources
from pathlib import Path

from . import _env, _paths, contract
from .contract import ContractError, EngineError, StationMissing

CATEGORY = "engines"
RESOURCE = "lemo-opuscar"
INDEX_KEYS = ("slug", "en", "aka", "category_en", "uses", "by", "needs_image", "frame_sec", "dur", "style_md")
_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SHA = re.compile(r"^[0-9a-f]{40}$")
_GIT_TIMEOUT = 900
_CJK = re.compile(r"[\u2e80-\u9fff\uac00-\ud7af\uf900-\ufaff\u3040-\u30ff]")
_STYLE_MD = re.compile(r"^styles/([a-z0-9]+(?:-[a-z0-9]+)*)/STYLE\.md$")
_ALLOWED_FILES = re.compile(r"^(?:LICENSE|REUSE\.toml|styles/[a-z0-9]+(?:-[a-z0-9]+)*/(?:style\.json|STYLE\.md))$")


# ── khoá ─────────────────────────────────────────────────────────────────────────────────

def lock_path():
    return str(resources.files("video_studio").joinpath("locks", "lemo-opuscar.json"))


def _bad(where):
    raise ContractError(f"Khoá lemo-opuscar không hợp lệ: {where}")


def load_lock(path=None):
    try:
        with open(path or lock_path(), encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError, TypeError) as exc:
        raise ContractError(f"Không đọc được khoá lemo-opuscar: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema") != "agent-video-studio-lock/1":
        _bad("schema")
    if data.get("resource") != f"{CATEGORY}/{RESOURCE}":
        _bad("resource")
    up = data.get("upstream")
    if not isinstance(up, dict):
        _bad("upstream")
    if not isinstance(up.get("sha"), str) or not _SHA.fullmatch(up["sha"]):
        _bad("upstream.sha")
    if not isinstance(up.get("url"), str) or not up["url"].startswith("https://github.com/"):
        _bad("upstream.url")
    for key in ("sparse", "exclude_slugs", "skip_dirs"):
        if not isinstance(up.get(key), list) or any(not isinstance(x, str) or not x for x in up[key]):
            _bad(f"upstream.{key}")
    if any(not _SLUG.fullmatch(s) for s in up["exclude_slugs"]):
        _bad("upstream.exclude_slugs")
    return data


# ── đường ────────────────────────────────────────────────────────────────────────────────

def dest_dir():
    """Thư mục runtime của thư viện; ném StationMissing khi máy không có gốc runtime nào."""
    value = _env.runtime_resource(CATEGORY, RESOURCE, repo_fallback=True)
    if not value:
        raise StationMissing("Không tìm thấy gốc runtime: đặt OPCOS_RUNTIME hoặc dùng bản clone repo "
                             "(runtime/ cạnh repo).")
    return value


def index_path():
    """Chỉ mục trong gói `_bundled` nếu có, không thì trong bản clone repo."""
    package = Path(__file__).resolve().parent
    bundled = package / "_bundled" / Path(*_paths.FILM_STYLES_PARTS) / "style-index.json"
    return str(bundled if bundled.is_file() else package.parent / Path(*_paths.FILM_STYLES_PARTS) / "style-index.json")


# ── chỉ mục ──────────────────────────────────────────────────────────────────────────────

def _entry(style, slug, excluded):
    def text_list(name):
        value = style.get(name, [])
        if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
            raise ContractError(f"style.json của {slug}: {name!r} phải là danh sách chữ")
        return list(value)

    for name in ("en", "category_en"):
        if not isinstance(style.get(name), str) or not style[name]:
            raise ContractError(f"style.json của {slug}: thiếu {name!r}")
    for name in ("frame_sec", "dur"):
        if isinstance(style.get(name), bool) or not isinstance(style.get(name), (int, float)):
            raise ContractError(f"style.json của {slug}: {name!r} phải là số")
    by = style.get("by")
    if by is not None:
        if not isinstance(by, dict) or not isinstance(by.get("name"), str):
            raise ContractError(f"style.json của {slug}: 'by' không hợp lệ")
        by = {"name": by["name"], "url": by["url"]} if isinstance(by.get("url"), str) else {"name": by["name"]}
    aka = [a for a in text_list("aka") if not _CJK.search(a)]      # chữ Hán là ngôn ngữ thứ ba: không vào chỉ mục
    return {"slug": slug, "en": style["en"], "aka": aka, "category_en": style["category_en"],
            "uses": text_list("uses"), "by": by, "needs_image": "image-generation" in text_list("needs"),
            "frame_sec": style["frame_sec"], "dur": style["dur"],
            "style_md": None if slug in excluded else f"styles/{slug}/STYLE.md"}


def build_index(styles_dir, excluded=None):
    """Đọc `<styles_dir>/*/style.json` → danh sách mục, CHỈ giữ `INDEX_KEYS`, xếp theo `num`.

    `_template` (thư mục bắt đầu bằng `_`) không phải phong cách. Slug bị loại vẫn có mục (để người đọc
    biết nó tồn tại) nhưng `style_md` là None."""
    lock = load_lock()["upstream"]
    excluded = tuple(lock["exclude_slugs"] if excluded is None else excluded)
    rows = []
    for child in sorted(Path(styles_dir).iterdir()):
        if child.name in lock["skip_dirs"] or child.name.startswith("_") or not (child / "style.json").is_file():
            continue
        if not _SLUG.fullmatch(child.name):
            raise ContractError(f"Tên thư mục phong cách không hợp lệ: {child.name!r}")
        with open(child / "style.json", encoding="utf-8") as f:
            style = json.load(f)
        if not isinstance(style, dict) or style.get("slug") != child.name:
            raise ContractError(f"style.json của {child.name}: slug không khớp tên thư mục")
        num = str(style.get("num", "")).strip()
        rows.append((int(num) if num.isdigit() else 10 ** 6, child.name, _entry(style, child.name, excluded)))
    rows.sort(key=lambda r: (r[0], r[1]))
    return [entry for _, _, entry in rows]


def load_index():
    try:
        with open(index_path(), encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        raise ContractError(f"Không đọc được chỉ mục phong cách phim: {exc}") from exc
    if not isinstance(data, list) or any(not isinstance(e, dict) or set(e) != set(INDEX_KEYS) for e in data):
        raise ContractError("Chỉ mục phong cách phim sai khuôn khoá")
    for e in data:
        ok = (isinstance(e["slug"], str) and _SLUG.fullmatch(e["slug"])
              and all(isinstance(e[k], str) for k in ("en", "category_en"))
              and all(isinstance(e[k], list) and all(isinstance(x, str) for x in e[k]) for k in ("aka", "uses"))
              and isinstance(e["needs_image"], bool)
              and all(isinstance(e[k], (int, float)) and not isinstance(e[k], bool) for k in ("frame_sec", "dur"))
              and (e["by"] is None or (isinstance(e["by"], dict) and isinstance(e["by"].get("name"), str)
                                       and isinstance(e["by"].get("url", ""), str)))
              and (e["style_md"] is None or (isinstance(e["style_md"], str)
                                            and (m := _STYLE_MD.fullmatch(e["style_md"])) and m.group(1) == e["slug"])))
        if not ok:
            raise ContractError(f"Chỉ mục phong cách phim: mục {e.get('slug')!r} sai kiểu hoặc sai đường style_md")
    return data


# ── fetch ────────────────────────────────────────────────────────────────────────────────

def _git_env(template_dir, allow_file=False):
    """Môi trường git sạch: không biến GIT_* nào của người gọi, không cấu hình hệ thống hay người dùng."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
                "GIT_TEMPLATE_DIR": template_dir,
                "GIT_ALLOW_PROTOCOL": "https:file" if allow_file else "https"})
    return env


def _run(git, args, cwd, env, hooks, stdin=None, check=True):
    argv = [git, "-c", f"core.hooksPath={hooks}", "-c", "core.symlinks=false", "-c", "core.fsmonitor=false",
            "-c", "gc.auto=0", "-c", "advice.detachedHead=false", "-c", "submodule.recurse=false",
            "-c", "fetch.recurseSubmodules=false", *args]
    try:
        done = subprocess.run(argv, cwd=cwd, env=env, input=stdin, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=_GIT_TIMEOUT)
    except subprocess.TimeoutExpired as exc:
        raise EngineError(f"git quá {_GIT_TIMEOUT}s chưa xong: {' '.join(args[:2])}") from exc
    if check and done.returncode != 0:
        tail = "\n".join((done.stderr or "").strip().splitlines()[-6:])
        raise EngineError(f"git {' '.join(args[:2])} hỏng (mã {done.returncode}): {tail}")
    return done.stdout.strip()


def _rmtree(path):
    """Xoá cây thư mục kể cả tệp chỉ-đọc của `.git` (Windows không xoá được nếu không bỏ cờ trước)."""
    def clear(func, target, _exc):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    shutil.rmtree(path, onerror=clear)


def _tracked(git, cwd, env, hooks):
    out = _run(git, ["ls-files", "-z"], cwd, env, hooks)
    return [p for p in out.split("\0") if p]


def _patterns(up):
    # `!/styles/x/` (thư mục, không `**`) không loại gì ở chế độ non-cone: đo trên git 2.53; `/**` thì có.
    return [*up["sparse"], *(f"!/styles/{name}/**" for name in [*up["skip_dirs"], *up["exclude_slugs"]])]


def _listing(dest):
    return sorted(p.relative_to(dest).as_posix() for p in Path(dest).rglob("*")
                  if p.is_file() and ".git" not in p.relative_to(dest).parts)


def fetch(dest=None, *, source=None, sha=None):
    """Tải thư viện ở SHA ghim vào `dest`. -> {"sha", "dest", "already", "files"}.

    Không ghi đè: `dest` đã có bản fetch cùng SHA → `already`; khác SHA hay không rỗng → ContractError."""
    lock = load_lock()["upstream"]
    source = source or lock["url"]
    sha = sha or lock["sha"]
    if not _SHA.fullmatch(sha):
        raise ContractError("SHA phải là 40 ký tự thập lục phân")
    git = shutil.which("git")
    if not git:
        raise StationMissing("Không thấy `git` trên PATH. Cài git rồi chạy lại: video-studio styles fetch --yes")
    dest = Path(dest if dest is not None else dest_dir())
    if dest.is_symlink() or dest.is_file():
        raise ContractError(f"Đích {dest} không phải thư mục")
    hooks = tempfile.mkdtemp(prefix="vs-nohooks-")
    try:
        env = _git_env(hooks, allow_file=not source.startswith("https://"))   # `file` chỉ cho kiểm thử
        if dest.exists() and any(dest.iterdir()):
            if not (dest / ".git").is_dir():
                raise ContractError(f"Đích {dest} không rỗng và không phải bản fetch của lệnh này; "
                                    "không ghi đè — dọn thư mục rồi chạy lại.")
            head = _run(git, ["rev-parse", "HEAD"], dest, env, hooks)
            if head != sha:
                raise ContractError(f"Đích {dest} đang ở SHA {head[:12]}, khoá cần {sha[:12]}; không ghi đè — "
                                    "xoá thư mục đó rồi chạy lại.")
            return {"sha": sha, "dest": str(dest), "already": True, "files": _listing(dest)}
        dest.parent.mkdir(parents=True, exist_ok=True)
        stage = Path(tempfile.mkdtemp(prefix=".fetch-lemo-", dir=dest.parent))
        try:
            _run(git, ["init", "-q", "."], stage, env, hooks)
            _run(git, ["remote", "add", "origin", source], stage, env, hooks)
            _run(git, ["sparse-checkout", "set", "--no-cone", "--stdin"], stage, env, hooks,
                 stdin="\n".join(_patterns(lock)) + "\n")
            _run(git, ["fetch", "--depth", "1", "--filter=blob:none", "--no-recurse-submodules", "origin", sha],
                 stage, env, hooks)
            _run(git, ["checkout", "-q", "--detach", "FETCH_HEAD"], stage, env, hooks)
            head = _run(git, ["rev-parse", "HEAD"], stage, env, hooks)
            if head != sha:
                raise ContractError(f"Nguồn trả SHA {head[:12]}, khoá ghim {sha[:12]}")
            files = _listing(stage)
            blocked = set(lock["exclude_slugs"]) | set(lock["skip_dirs"])
            stray = [p for p in files if not _ALLOWED_FILES.fullmatch(p) or p.split("/")[1:2] and p.split("/")[1] in blocked]
            if stray:
                raise ContractError("Có tệp ngoài đường cho phép sau fetch: " + ", ".join(stray[:5]))
            if dest.exists():
                dest.rmdir()
            os.replace(stage, dest)
        except BaseException:
            _rmtree(stage)
            raise
        return {"sha": sha, "dest": str(dest), "already": False, "files": files}
    finally:
        shutil.rmtree(hooks, ignore_errors=True)


# ── lệnh ─────────────────────────────────────────────────────────────────────────────────

def _excluded():
    return load_lock()["upstream"]["exclude_slugs"]


def _available(entry, dest):
    return dest is not None and bool(entry["style_md"]) and os.path.isfile(os.path.join(dest, *entry["style_md"].split("/")))


def _parser():
    ap = argparse.ArgumentParser(prog="video-studio styles", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="action", required=True)
    f = sub.add_parser("fetch", help="tải nội dung các phong cách vào runtime (cần --yes)")
    f.add_argument("--yes", action="store_true", help="đồng ý tải từ nguồn đã ghim")
    ls = sub.add_parser("list", help="liệt kê chỉ mục (không cần tải)")
    ls.add_argument("--category", help="lọc theo nhóm (chứa chuỗi, không phân biệt hoa thường)")
    ls.add_argument("--q", help="lọc theo chữ trong slug, tên, tên khác, loại video, nhóm")
    ls.add_argument("--available", action="store_true", help="chỉ phong cách đã tải về máy")
    sh = sub.add_parser("show", help="hồ sơ một phong cách + đường tới STYLE.md đã tải")
    sh.add_argument("slug")
    for cmd in (f, ls, sh):
        cmd.add_argument("--json", action="store_true")
    return ap


def _list(args):
    index = load_index()
    try:
        dest = dest_dir()
    except StationMissing:
        dest = None                       # chỉ mục nằm trong gói: không có runtime thì chỉ là «chưa tải»
    items = []
    for entry in index:
        hay = " ".join([entry["slug"], entry["en"], *entry["aka"], *entry["uses"], entry["category_en"]]).lower()
        if args.category and args.category.lower() not in entry["category_en"].lower():
            continue
        if args.q and args.q.lower() not in hay:
            continue
        item = dict(entry, available=_available(entry, dest))
        if args.available and not item["available"]:
            continue
        items.append(item)
    if not args.json:
        for e in items:
            print(f"{e['slug']:<26} {e['category_en']:<24} {e['en']}" + ("" if e["available"] else "  [chưa tải]"))
        print(f"{len(items)} phong cách", file=sys.stderr)
    return {"items": items}


def _show(args):
    slug = args.slug
    if not _SLUG.fullmatch(slug):
        raise ContractError(f"Slug không hợp lệ: {slug!r}")
    entry = next((e for e in load_index() if e["slug"] == slug), None)
    if entry is None:
        raise ContractError(f"Không có phong cách {slug!r}; xem: video-studio styles list")
    if slug in _excluded():
        raise ContractError(f"Phong cách {slug!r} bị loại khỏi bản tải (xem exclude_reasons trong khoá); "
                            "chọn phong cách khác: video-studio styles list")
    path = os.path.join(dest_dir(), *entry["style_md"].split("/"))
    if not os.path.isfile(path):
        raise StationMissing("Chưa tải nội dung phong cách: video-studio styles fetch --yes")
    if not args.json:
        print(json.dumps(entry, ensure_ascii=False, indent=2))
        print(path)
    return {"style": entry, "style_md_path": path}


def _fetch(args):
    result = fetch()
    if not args.json:
        print(f"{'đã có sẵn' if result['already'] else 'đã tải'}: {len(result['files'])} tệp, SHA {result['sha'][:12]}, {result['dest']}")
    return result


def main(argv=None):
    args, code = contract.parse(_parser(), argv)
    if code is not None:
        return code
    if args.action == "fetch" and not args.yes:
        up = load_lock()["upstream"]
        try:
            where = dest_dir()
        except StationMissing as exc:
            where = f"(chưa xác định: {exc})"
        plan = {"url": up["url"], "sha": up["sha"], "sparse": _patterns(up), "dest": where,
                "license_docs": up["license_docs"]}
        contract.log("Chưa tải gì; kiểm tra kế hoạch và chạy lại với --yes:", json.dumps(plan, ensure_ascii=False))
        if args.json:
            contract.emit({"ok": False, "code": 2, "error": "needs_confirmation", "plan": plan})
        return 2
    action = {"fetch": _fetch, "list": _list, "show": _show}[args.action]
    return contract.run(action, args, args.json)
