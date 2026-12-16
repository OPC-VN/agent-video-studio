"""doctor.py — `video-studio doctor`: kiểm máy + trạm đủ để dựng video chưa, thiếu thì chỉ bước cài.

    video-studio doctor                    # bảng người đọc (stderr) + tóm tắt
    video-studio doctor --json             # một dòng JSON cuối stdout cho bên gọi
    video-studio doctor --hf 0.8.51        # kiểm với một bản HyperFrames khác bản đang ghim
    video-studio doctor --check-updates    # hỏi npm bản mới nhất + tuổi bản ghim — CHỈ BÁO
    video-studio doctor --offline          # không gọi npx/npm (không mạng, không tải)

Kiểm: python · node ≥ 22 · npx · `npx hyperframes@<bản> doctor` · telemetry (chỉ in lệnh tắt,
NOT_CHECKED) · Chromium của HyperFrames
(`~/.cache/hyperframes`) · ffmpeg + ffprobe + bộ lọc chữ (`drawtext`/`subtitles`/`ass`) · font Inter · trạm (`VIDEO_STATION`, tên cũ
`VIDEO_ROOT` bị nhắc đổi) · `station.json` · hai nguồn sự thật (F17) · repo giọng (tuỳ chọn,
cho narrate) · video-use (tuỳ chọn, cho edit).

Mã thoát: 0 dùng được (có thể kèm cảnh báo) · 2 phải SỬA CẤU HÌNH (bản HyperFrames không hợp
lệ, `two-sources`, `gitignore` thủng) · 3 phải CÀI TIẾP (node, npx, ffmpeg, trạm) — kèm hướng
dẫn phần còn thiếu. Mỗi check tự khai mã của mình; đỏ nhiều check thì lấy mã NẶNG NHẤT.

Bốn mức của một dòng (`level` trong JSON · nhãn cho người đọc):

    ok           PASS         đã kiểm, đạt
    warn         WARN         đã kiểm, thiếu phần tuỳ chọn hoặc nên sửa — không chặn
    error        FAIL         đã kiểm, hỏng — mã thoát ≠ 0
    not_checked  NOT_CHECKED  CHƯA kiểm được (không mạng, thiếu thứ đứng trước, hoặc doctor
                              không bao giờ tự làm việc đó — như render thật). KHÔNG phải lỗi,
                              nhưng cũng KHÔNG phải xác nhận: đừng đọc nó thành PASS.
    skip         SKIP         không áp dụng cho máy/chế độ này (chưa `git init`, bản cài wheel)
"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

from . import API_VERSION, __version__, _env, contract

MIN_NODE = 22
# Bản ghim già hơn ngần này ngày thì `--check-updates` cảnh báo, kể cả khi chỉ lệch patch.
# HyperFrames ra ~1,5 bản/ngày: cảnh báo theo TỪNG bản patch là tiếng ồn hằng ngày, và cảnh
# báo mà ai cũng bỏ qua thì bằng không có. Hai ngưỡng dưới đây là hai câu hỏi khác nhau:
# "đã lỡ một thay đổi có thể phá vỡ chưa" (minor) và "đã bao lâu không ai nhìn lại bản ghim"
# (30 ngày).
PIN_MAX_AGE_DAYS = 30
# Chromium mà từng bản HyperFrames ghim (đọc từ mã nguồn upstream). Bản không có trong bảng:
# chỉ kiểm "có ít nhất một bản", để `hyperframes doctor` nói phần còn lại.
KNOWN_CHROMIUM = {"0.7.94": "152.0.7928.2", "0.8.51": "152.0.7977.30",
                  "0.8.54": "152.0.7977.30"}

HINT_NODE = ("cài Node ≥ 22 — Windows: `winget install OpenJS.NodeJS.LTS`; macOS: `brew install node`; "
             "hoặc nodejs.org. Không nằm trên PATH thì đặt NODE_DIR")
HINT_FFMPEG = ("cài ffmpeg CÓ libfreetype + libass — Windows: `winget install Gyan.FFmpeg`; macOS: "
               "`brew install ffmpeg-full` (keg-only, doctor tự dò /opt/homebrew/opt/ffmpeg-full/bin; "
               "`brew install ffmpeg` bản core thiếu drawtext/subtitles). Không nằm trên PATH thì "
               "đặt FFMPEG_DIR")
HINT_FONT = ("cài font Inter — macOS: `brew install --cask font-inter`; Windows: tải từ rsms.me/inter "
             "rồi Install; hoặc đặt VIDEO_FONT cho font khác")
HINT_YTDLP = ("chỉ cần cho `reference fetch` với URL đã được phép — Windows: "
              "`winget install yt-dlp.yt-dlp`; macOS: `brew install yt-dlp`; hoặc đặt YTDLP_DIR. "
              "Không tự cài.")
INSTALL_HINT = ("Cài trạm video: Node ≥ 22 + ffmpeg → `pip install -e <repo agent-video-studio>` → "
                "`video-studio init` → `video-studio doctor`. Trạm có sẵn từ trước: "
                "`video-studio init --station <trạm> --migrate --dry-run`.")
CLOUD_MARKERS = ("onedrive", "google drive", "googledrive", "my drive", "icloud", "dropbox",
                 "mobile documents", "cloudstorage")


def _check(name, ok, detail="", level="error", hint="", code=None):
    """Một dòng kết quả kiểm. `code` = mã thoát mà check này ĐÒI khi nó đỏ.

    Mặc định là 3 ("cài thêm đi") vì đa số check là thiếu công cụ. Nhưng `two-sources` và
    `gitignore` không phải thiếu gì cả — chúng là CẤU HÌNH sai, và cài thêm bao nhiêu lần
    cũng không chữa được. Cùng điều kiện ấy ở `station.py` đã là `ContractError` = mã 2; để
    `doctor` trả 3 thì lịch chạy đọc hai mã khác nhau cho cùng một sự thật.
    """
    return {"name": name, "ok": bool(ok), "level": "ok" if ok else level,
            "detail": detail, "hint": "" if ok else hint,
            "code": int(code or contract.STATION_MISSING)}


def _skip(name, detail):
    """Không áp dụng ở đây (không có gì để kiểm) — khác với `_not_checked`."""
    return {"name": name, "ok": True, "level": "skip", "detail": detail, "hint": "",
            "code": contract.OK}


def _not_checked(name, detail, hint=""):
    """Có thứ để kiểm nhưng lượt này KHÔNG kiểm được. `ok` = True vì nó không chặn mã thoát —
    bên gọi muốn biết "đã chứng minh chưa" thì đọc `level`/danh sách `not_checked`."""
    return {"name": name, "ok": True, "level": "not_checked", "detail": detail, "hint": hint,
            "code": contract.OK}


def _run(argv, timeout=60):
    """Chạy lệnh ngoài: argv là LIST, không shell, stdin đóng, có timeout."""
    return subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=timeout)


def _vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3])


def _major(v):
    t = _vtuple(v)
    return t[0] if t else None


# ── từng nhóm kiểm ─────────────────────────────────────────────────────────────────────

def node_checks(version, offline):
    out = []
    node = _env.node_exe()
    if not node:
        out.append(_check("node", False, "không thấy node", hint=HINT_NODE))
    else:
        try:
            r = _run([node, "--version"], timeout=30)
            v = (r.stdout or "").strip()
        except (OSError, subprocess.SubprocessError) as e:
            v = f"lỗi: {e}"
        maj = _major(v)
        out.append(_check("node", maj is not None and maj >= MIN_NODE, f"{node} {v}",
                          hint=f"HyperFrames cần Node ≥ {MIN_NODE} — {HINT_NODE}"))
    npx = _env.npx_exe()
    out.append(_check("npx", bool(npx), npx or "không thấy npx", hint=HINT_NODE))
    spec = _env.hyperframes_spec(version)
    if offline:
        out.append(_not_checked("hyperframes-doctor", "--offline: không gọi npx",
                                hint=f"có mạng thì chạy lại không --offline (gọi `npx --yes {spec} doctor`)"))
    elif not npx:
        out.append(_not_checked("hyperframes-doctor", "thiếu npx — cài Node trước"))
    else:
        try:
            r = _run([npx, "--yes", spec, "doctor"], timeout=300)
            ok, tail = r.returncode == 0, ((r.stderr or "") + (r.stdout or "")).strip()[-300:]
        except (OSError, subprocess.SubprocessError) as e:
            ok, tail = False, str(e)
        out.append(_check("hyperframes-doctor", ok, spec if ok else f"{spec}: {tail}", level="warn",
                          hint=f"đọc kết quả `npx --yes {spec} doctor` để biết thiếu gì"))
    return out


def chromium_check(version):
    cache = _env.hyperframes_cache()
    roots = [os.path.join(cache, "chrome", "chrome-headless-shell"),
             os.path.join(cache, "chrome-headless-shell")]
    found = sorted({n for r in roots if os.path.isdir(r) for n in os.listdir(r)
                    if os.path.isdir(os.path.join(r, n))})
    ensure = f"`npx --yes hyperframes@{version} browser ensure`"
    need = KNOWN_CHROMIUM.get(version)
    if not found:
        return _check("chromium", False, cache, level="warn",
                      hint=f"chưa có Chromium của HyperFrames — {ensure}")
    if need and not any(n.endswith(need) for n in found):
        return _check("chromium", False, ", ".join(found), level="warn",
                      hint=f"bản {version} cần Chromium {need} — {ensure}")
    return _check("chromium", True, ", ".join(found))


def _font_dirs():
    home = os.path.expanduser("~")
    dirs = [os.path.join(_env.hyperframes_cache(), "fonts")]
    if os.name == "nt":
        dirs += [os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"),
                 os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
    elif sys.platform == "darwin":
        dirs += [os.path.join(home, "Library", "Fonts"), "/Library/Fonts", "/System/Library/Fonts"]
    else:
        dirs += [os.path.join(home, ".local", "share", "fonts"), os.path.join(home, ".fonts"),
                 "/usr/share/fonts", "/usr/local/share/fonts"]
    return dirs


def font_check():
    want = (_env.env("VIDEO_FONT") or "Inter").lower().replace(" ", "")
    for d in _font_dirs():
        if not os.path.isdir(d):
            continue
        for dp, dn, fn in os.walk(d):
            if dp.count(os.sep) - d.count(os.sep) >= 2:
                dn[:] = []                  # đủ sâu cho bố cục thư mục font thông dụng
            for n in dn + fn:
                if n.lower().replace(" ", "").startswith(want):
                    return _check("font", True, os.path.join(dp, n))
    return _check("font", False, f"không thấy font '{want}'", level="warn", hint=HINT_FONT)


def filter_check(ff):
    """ffmpeg có ĐỦ bộ lọc chữ không — có lệnh chưa đủ (Mac mini 01/10/2026: `brew install
    ffmpeg` core không có libfreetype/libass, video truyện chết ở pass 1 sau 7 giờ đọc).

    WARN chứ không FAIL: render bản tin đi qua HyperFrames (Chromium vẽ chữ), không cần các bộ
    lọc này. Thứ cần là `edit` (đốt phụ đề bằng `subtitles`) — `edit` tự chặn TRƯỚC khi dựng
    khi thiếu (`edit/render.py: require_filters`), nên ở đây chỉ cần nói trước."""
    if not ff:
        return _skip("ffmpeg-filters", "chưa có ffmpeg (xem dòng ffmpeg)")
    have = _env.ffmpeg_filters(ff)
    if have is None:
        return _not_checked("ffmpeg-filters", f"không đọc được `{ff} -filters`", hint=HINT_FFMPEG)
    missing = [f for f in _env.TEXT_FILTERS if f not in have]
    if not missing:
        return _check("ffmpeg-filters", True, ", ".join(_env.TEXT_FILTERS))
    return _check("ffmpeg-filters", False,
                  f"thiếu {', '.join(missing)} — `edit` đốt phụ đề sẽ FAIL; render bản tin "
                  f"(HyperFrames) không cần", level="warn", hint=HINT_FFMPEG)


def tool_checks():
    ff, fp = _env.ffmpeg_exe(), _env.ffprobe_exe()
    return [_check("ffmpeg", bool(ff), ff or "không thấy ffmpeg", hint=HINT_FFMPEG),
            _check("ffprobe", bool(fp), fp or "không thấy ffprobe", hint=HINT_FFMPEG),
            filter_check(ff)]


def reference_checks():
    """Hai công cụ tuỳ chọn của `reference`: chỉ cảnh báo, không bao giờ làm doctor đỏ."""
    from .edit import transcribe
    from .reference import fetch                  # nhập lười: cùng luật với `reference fetch`
    yt = _env.ytdlp_exe()
    refused = fetch.exe_refused(yt) if yt else None
    detail = f"{yt} — fetch sẽ từ chối: {refused}" if refused else (yt or "không thấy yt-dlp")
    return [_check("yt-dlp", yt and not refused, detail, level="warn", hint=HINT_YTDLP),
            _check("faster-whisper", transcribe.available(),
                   "đã cài" if transcribe.available() else "chưa cài (chỉ cần khi video không có phụ đề)",
                   level="warn", hint=transcribe.INSTALL_HINT)]


def runtime_libs_checks() -> list[dict]:
    """Kiểm thư viện trong trạm bằng status cục bộ, không tải hoặc ghi file."""
    from . import runtime_libs

    st, _ = _env.resolve_station()
    if not st or not os.path.isdir(st):
        return [_skip("runtime-libs", "chưa có trạm để kiểm")]
    checks = []
    for lib in runtime_libs.status(st):
        name, state = lib["name"], lib["state"]
        check_name = f"runtime-libs/{name}"
        if state == "ok":
            checks.append(_check(check_name, True, f"{lib['version']} đã cấp"))
        elif state == "missing":
            checks.append(_check(check_name, False, "chưa cấp", level="warn",
                                 hint=f"chạy `video-studio libs fetch {name}` để xem kế hoạch; "
                                      f"sau khi người dùng đồng ý, chạy `video-studio libs fetch {name} --yes`"))
        elif state == "mismatch":
            lock = runtime_libs.load_lock()
            files = []
            for dependency in runtime_libs.resolve([name], lock):
                for member in runtime_libs.members(dependency, lock):
                    path = runtime_libs.station_path(dependency, member["dest"], st)
                    files.append(f"{path} (SHA-256: {member['file_sha256']})")
            checks.append(_check(check_name, False, "không đọc an toàn hoặc SHA-256 lệch khoá",
                                 hint="kiểm tra các file và SHA-256 theo khoá: " + "; ".join(files)
                                      + f". Xoá đúng file bị lỗi rồi chạy `video-studio libs fetch {name}`",
                                 code=contract.CONTRACT_ERROR))
        else:
            raise contract.ContractError(f"Trạng thái runtime lib không hợp lệ: {state}")
    return checks


def _under_station(st, p):
    """Đường tuyệt đối (venv ngoài trạm, FR7.2) dùng nguyên; đường tương đối tính từ trạm."""
    p = str(p)
    return p if os.path.isabs(p) else os.path.join(st, *p.replace("\\", "/").split("/"))


def station_checks(st, src):
    if not st:
        # Bản cài wheel, không biến: không có tầng mặc định nào để đoán.
        return [_check("station", False, f"(chưa chọn — {src})", hint=_env.UNSET_HINT)]
    hint = ("chưa có trạm video — `video-studio init` (mặc định tạo workspaces/ trong repo; "
            "trạm ngoài: đặt WS_AGENT_VIDEO_STUDIO hoặc `init --station DIR`). " + _env.OLD_DATA_HINT)
    out = [_check("station", os.path.isdir(st), f"{st} ({src})", hint=hint)]
    if src in ("VIDEO_STATION", "VIDEO_ROOT"):
        out.append(_check("env-name", False, src, level="warn",
                          hint="tên biến cũ — đặt WS_AGENT_VIDEO_STUDIO=<gốc trạm>"))
    if os.path.isdir(st):
        sj = os.path.join(st, _env.STATION_FILE)
        info, err = _env.read_json(sj)
        if err:
            out.append(_check("station-json", False, err,
                              hint="sửa tay hoặc xoá station.json rồi `video-studio init`"))
        elif not os.path.isfile(sj):
            legacy = _env.has_marker(st)
            out.append(_check("station-json", False, sj, level="warn", hint=(
                f"trạm đời cũ chưa có station.json — xem kế hoạch: `video-studio init --station \"{st}\" "
                "--migrate --dry-run`, đọc kỹ rồi bỏ --dry-run" if legacy else
                f"`{_env.init_command(st)}`")))
        elif _major(info.get("contract")) != _major(API_VERSION):
            out.append(_check("station-json", False, f"contract {info.get('contract')} ≠ {API_VERSION}",
                              level="warn", hint="trạm dựng bởi bản hợp đồng khác — kiểm lại rồi chạy init"))
        else:
            out.append(_check("station-json", True, f"{sj} (contract {info.get('contract')})"))
        vu = (info.get("video_use") or {}) if isinstance(info.get("video_use"), dict) else {}
        vdir = _under_station(st, vu["dir"]) if vu.get("dir") else None
        vpy = _under_station(st, vu["python"]) if vu.get("python") else None
        out.append(_check("video-use", bool(vdir and os.path.isdir(vdir) and vpy and os.path.isfile(vpy)),
                          vdir or "(chưa khai trong station.json)", level="warn",
                          hint="tuỳ chọn — chỉ cần cho `video-studio edit` bằng bản vendored"))
    return out


def opcos_station_check(src):
    """Nhắc về đích OpcOS. Cài riêng hoặc đã chọn trạm nhúng thì không cần nhắc."""
    repo = _env.repo_root()
    if repo and _env.local_config(repo).get("mode") == "embedded":
        return []
    try:
        path = _env.opcos_station_target()
    except (contract.ContractError, contract.StationMissing) as exc:
        return [_check("opcos-station", False, " ".join(str(exc).splitlines()), level="warn")]
    if not path:
        return []
    if not _env.has_marker(path):
        return [_check("opcos-station", False, f"{path} chưa là trạm OpcOS",
                       level="warn", hint="muốn dùng trạm OpcOS: tạo trạm đó trước (`video-studio init "
                                          f"--station \"{path}\"`)")]
    if src in ("workspaces", "workspace", "default", "unset"):
        return [_check("opcos-station", False, f"{path} là trạm OpcOS nhưng chưa được chọn ({src})",
                       level="warn", hint=f"`video-studio init --mode separate --station \"{path}\"`")]
    return []


def two_sources_check():
    repo = _env.repo_root()
    ws = _env.embedded_station(repo) if repo else None
    if not ws or not os.path.isdir(ws):
        return []
    others = [n for n in (_env.STATION_ENV, "VIDEO_STATION", "VIDEO_ROOT") if _env.env(n)]
    if _env.local_config(repo).get("mode") == "separate":
        others.append("studio.local.json=separate")
    out = [_check("two-sources", not others, f"{ws} + {', '.join(others)}" if others else ws,
                  hint="hai nguồn sự thật cho một repo: giữ MỘT trạm — gộp dữ liệu rồi xoá "
                       "workspaces/ hoặc gỡ biến/trạm ngoài",
                  code=contract.CONTRACT_ERROR)]
    note = _env.old_layout_note(repo)
    if note:
        out.append(_check("old-layout", False, note, level="warn",
                          hint="bố cục cũ `workspace/` (số ít) vẫn dùng được; đổi tên/dời sang "
                               "`workspaces/` khi tiện"))
    low = repo.lower()
    cloud = [m for m in CLOUD_MARKERS if m in low]
    out.append(_check("cloud-sync", not cloud, repo, level="warn",
                      hint="repo nằm trong thư mục đồng bộ đám mây — project và nháp sẽ lên cloud; "
                           "dời repo ra ngoài"))
    return out


IGNORE_MUST = ("workspaces", ".env", "studio.local.json")


def embedded_guard_checks():
    """Chế độ `embedded` đặt trạm TRONG repo ⇒ kiểm hai lớp rào còn nguyên: `.gitignore` thật
    sự chặn, và hook `pre-commit` đã cài.

    Kiểm bằng `git check-ignore` chứ không bằng cách đọc `.gitignore`: một dòng `!` ở dưới có
    thể mở lại cả thư mục đã chặn phía trên, và chỉ git mới biết luật nào thắng.
    """
    repo = _env.repo_root()
    ws = _env.embedded_station(repo) if repo else None
    if not ws or not os.path.isdir(ws):
        return []
    if not os.path.isdir(os.path.join(repo, ".git")):
        return [_skip("gitignore", "repo chưa `git init` — chưa có gì để chặn")]
    git = shutil.which("git")
    if not git:
        return [_skip("gitignore", "không có git trên PATH")]
    leaked = []
    for rel in IGNORE_MUST:
        r = _run([git, "-C", repo, "check-ignore", "-q", "--no-index", rel], timeout=30)
        if r.returncode != 0:
            leaked.append(rel)
    out = [_check("gitignore", not leaked,
                  ("git KHÔNG chặn: " + ", ".join(leaked)) if leaked else
                  "git chặn " + ", ".join(IGNORE_MUST),
                  hint="chế độ embedded để dữ liệu trạm trong repo — khôi phục các dòng "
                       "workspaces/, .env, studio.local.json trong .gitignore trước khi commit",
                  code=contract.CONTRACT_ERROR)]
    hook = os.path.join(repo, ".git", "hooks", "pre-commit")
    out.append(_check("pre-commit", os.path.isfile(hook), hook, level="warn",
                      hint="lớp rào thứ hai chưa có — chạy lại `video-studio init` để cài "
                           "(hook sẵn có không bao giờ bị đè)"))
    return out


def voice_check():
    ok = importlib.util.find_spec("voice_studio") is not None
    hint = ("tuỳ chọn — chỉ cần cho lồng tiếng: `pip install -e \"<repo agent-voice-studio>[engine]\"` "
            "vào CÙNG venv (INSTALL.md mục 5b)")
    if not ok:
        # Bản clone repo giọng nằm cạnh repo này (nhận bằng nội dung, thư mục cha tên gì cũng
        # được) ⇒ in đúng đường của máy này thay cho chỗ trống.
        sib = _env.sibling_repo("voice_studio")
        if sib:
            hint = (f"tuỳ chọn — thấy repo giọng cạnh repo này: `python -m pip install -e "
                    f"\"{sib}[engine]\"` bằng python của CÙNG venv (INSTALL.md mục 5b)")
    return _check("voice-studio", ok, "voice_studio importable" if ok else "chưa cài", level="warn",
                  hint=hint)


UPSTREAM_FILE = "upstream.json"
SKILLS_SOURCE = "hyperframes-skills"
# Skill distill nằm phẳng cạnh skill tự viết trong `skills/<tên>/`; nhận ra nó bằng dòng nguồn
# neo ở đầu thân bài, không dò chuỗi con — skill tự viết cũng có thể nhắc hay link upstream.
_DISTILL_SOURCE_LINE = re.compile(r"^> \*\*Nguồn:\*\* `heygen-com/hyperframes`", re.MULTILINE)


def _distilled_on_disk(skills_root):
    """Tên các `skills/<n>/SKILL.md` có dòng nguồn neo; file đọc lỗi thì bỏ qua, không ném."""
    found = set()
    for n in (os.listdir(skills_root) if os.path.isdir(skills_root) else []):
        path = os.path.join(skills_root, n, "SKILL.md")
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            continue
        if _DISTILL_SOURCE_LINE.search(text):
            found.add(n)
    return found


def skills_check():
    """Đối chiếu `upstream.json` (bản đã ghim của từng skill distill) với cây `skills/` trên đĩa.

    Đây là cổng chống DRIFT, không phải cổng mạng: thêm một thư mục skill mà quên ghi nguồn, hay
    ghi nguồn cho một skill đã xoá, đều là sổ sách sai — và sổ sai thì `--check-updates` sau này
    so với một danh sách không có thật.

    Thiếu = có trong `upstream.json` mà `<path>/SKILL.md` không có; thừa = `skills/<n>/SKILL.md`
    mang dòng nguồn neo HyperFrames mà không có trong `upstream.json`.
    """
    repo = _env.package_repo()
    path = os.path.join(repo, UPSTREAM_FILE) if repo else None
    if not path or not os.path.isfile(path):
        return _skip("skills-upstream", f"không thấy {UPSTREAM_FILE} (bản cài wheel)")
    data, err = _env.read_json(path)
    if err:
        return _check("skills-upstream", False, f"{UPSTREAM_FILE} hỏng: {err}", level="warn",
                      hint="sửa tay rồi chạy lại")
    src = (data.get("sources") or {}).get(SKILLS_SOURCE) or {}
    entries = src.get("skills") or {}
    if not isinstance(entries, dict):           # sổ sửa tay ghi danh sách tên: vẫn đối chiếu được
        entries = {n: {} for n in entries if isinstance(n, str)}
    listed = set(entries)

    def _present(name):
        rec = entries.get(name)
        rel = (rec.get("path") if isinstance(rec, dict) else None) or f"skills/{name}"
        return os.path.isfile(os.path.join(repo, *rel.split("/"), "SKILL.md"))

    ref = src.get("ref") or "?"
    missing = sorted(n for n in listed if not _present(n))
    extra = sorted(_distilled_on_disk(os.path.join(repo, "skills")) - listed)
    if missing or extra:
        return _check("skills-upstream", False,
                      f"lệch sổ: thiếu trên đĩa {missing} · chưa ghi nguồn {extra}", level="warn",
                      hint=f"cập nhật {UPSTREAM_FILE} hoặc thư mục skills/<tên>/ cho khớp")
    return _check("skills-upstream", True, f"{len(listed)} skill distill @ {ref}",
                  hint="")


def _published(npm, version):
    """Ngày phát hành (chuỗi ISO) của một bản trên npm — None nếu không hỏi được.

    Hỏi CẢ bảng `time` rồi tra trong đó, chứ không hỏi `time.<bản>`: npm hiểu dấu chấm trong
    `time.0.8.54` là đường dẫn lồng nhau (`time` → `0` → `8` → `54`) nên trả về rỗng **mã 0** —
    im lặng đúng kiểu làm cổng xanh giả.
    """
    try:
        r = _run([npm, "view", "hyperframes", "time", "--json"], timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    try:
        table = json.loads(r.stdout or "")
    except ValueError:
        return None
    return table.get(version) if isinstance(table, dict) else None


def _age_days(iso):
    """Tuổi (ngày) của một mốc ISO — `None` nếu không đọc được.

    `None` nghĩa là KHÔNG BIẾT, và bên gọi (`update_check`) xử nó là "không stale": không
    đọc được ngày thì không có căn cứ để kêu, nhưng cũng không phải bằng chứng là bản mới.
    Luật lệch-bản vẫn áp bình thường — chỉ riêng cổng tuổi là im.
    """
    try:
        t = datetime.datetime.strptime(str(iso)[:19], "%Y-%m-%dT%H:%M:%S")
    except (TypeError, ValueError):
        return None
    t = t.replace(tzinfo=datetime.timezone.utc)
    return max(0, int((datetime.datetime.now(datetime.timezone.utc) - t).total_seconds() // 86400))


def update_check(version, offline):
    """-> (check|None, updates dict).

    Cảnh báo khi **lệch từ minor trở lên** HOẶC **bản ghim đã quá `PIN_MAX_AGE_DAYS` ngày**.
    Lệch patch trên một bản ghim còn mới chỉ được ghi nhận, không cảnh báo.
    """
    blank = {"pinned": version, "latest": None, "behind": None, "pinned_age_days": None}
    if offline:
        return _not_checked("hyperframes-update", "--offline: không hỏi npm"), blank
    npm = _env.npm_exe()
    if not npm:
        return _check("hyperframes-update", False, "không thấy npm", level="warn",
                      hint=HINT_NODE), blank
    try:
        r = _run([npm, "view", "hyperframes", "version"], timeout=60)
        latest = (r.stdout or "").strip().splitlines()[-1].strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError, IndexError):
        latest = ""
    if not _vtuple(latest):
        return _check("hyperframes-update", False, "không đọc được bản mới nhất từ npm", level="warn",
                      hint="kiểm mạng / npm"), blank
    a, b = _vtuple(version), _vtuple(latest)
    behind = None
    if b > a:
        behind = "major" if b[0] != a[0] else "minor" if b[1] != a[1] else "patch"
    age = _age_days(_published(npm, version))
    upd = {"pinned": version, "latest": latest, "behind": behind, "pinned_age_days": age}
    stale = age is not None and age > PIN_MAX_AGE_DAYS
    ok = behind in (None, "patch") and not stale
    detail = f"ghim {version} · mới nhất {latest}"
    if age is not None:
        detail += f" · bản ghim {age} ngày tuổi"
    if behind is None:
        # Bản ghim CHÍNH LÀ bản mới nhất — chỉ có thể tới đây vì quá hạn xem lại. Câu
        # "có bản {latest} — nâng…" lúc này khuyên nâng lên ĐÚNG BẢN ĐANG CHẠY: lời khuyên
        # vô nghĩa làm người đọc mất lòng tin vào cả cổng. Điều đáng nói là hạn, không phải bản.
        hint = (f"bản ghim {version} đang LÀ bản mới nhất, nhưng đã {age} ngày không ai xem "
                "lại — rà changelog upstream rồi quyết định giữ hay đổi (doctor không tự nâng)")
    else:
        why = (f"lệch {behind}" if behind != "patch"
               else f"bản ghim đã quá {PIN_MAX_AGE_DAYS} ngày")
        hint = (f"{why}; có bản {latest} — nâng là việc CÓ CHỦ ĐÍCH: render hồi quy rồi mới "
                "đổi HYPERFRAMES_VERSION / station.json (doctor không tự nâng)")
    return _check("hyperframes-update", ok, detail, level="warn", hint=hint), upd


# ── ráp lại ────────────────────────────────────────────────────────────────────────────

def _sample_path_arg(path):
    if os.name == "nt":  # GUIDE dùng PowerShell, dấu nháy đơn giữ nguyên cả ký tự $.
        escaped = str(path)
        for quote in "'\u2018\u2019\u201a\u201b":
            escaped = escaped.replace(quote, quote * 2)
        return "'" + escaped + "'"
    return shlex.quote(str(path))


def _render_hint():
    source = Path(_env.package_repo()).resolve()
    sample = source / "samples" / "news-mini"
    spec, brand = sample / "spec.json", sample / "brand.json"
    if (source / "pyproject.toml").is_file() and spec.is_file() and brand.is_file():
        return ("doctor không tự render — dựng bài mẫu để chứng minh cả chuỗi: "
                "`video-studio render --project news "
                f"--input {_sample_path_arg(spec)} --brand {_sample_path_arg(brand)} "
                "--out out/news-mini --json`")
    return ("doctor không tự render — lấy bản clone theo hướng dẫn bài mẫu: "
            f"https://github.com/OPC-VN/agent-video-studio/blob/v{__version__}/GUIDE.vi.md")


def render_check():
    """Bản kiểm máy luôn để render ở trạng thái chưa kiểm cho tới khi có bản dựng thật."""
    return _not_checked("render", "chưa render thử trong lượt kiểm này", hint=_render_hint())


def telemetry_check(version):
    """HyperFrames CLI bật telemetry theo mặc định, và chính dòng `hyperframes-doctor` ở trên đã
    gọi `npx hyperframes`. Doctor không đọc trạng thái telemetry (không gọi thêm lệnh nào) —
    chỉ nói thẳng là chưa kiểm và in đúng lệnh tắt, để người cài quyết định."""
    spec = _env.hyperframes_spec(version)
    return _not_checked("telemetry", "doctor không đọc trạng thái telemetry của HyperFrames",
                        hint=f"muốn tắt (một lần mỗi máy): `npx --yes {spec} telemetry disable` "
                             "(INSTALL.md mục 7)")


def run_checks(hf=None, offline=False, check_updates=False):
    checks = [_check("python", sys.version_info >= (3, 10), sys.version.split()[0],
                     hint="cần Python ≥ 3.10")]

    def report_config_upgrade(ok, detail):
        checks.append(_check(_env.LOCAL_CONFIG, ok, detail, level="warn"))

    st, src = _env.resolve_station(report_upgrade=report_config_upgrade)
    version = _env.check_version(hf, "--hf") if hf else _env.hyperframes_version(st)
    checks += node_checks(version, offline)
    checks.append(telemetry_check(version))
    checks.append(chromium_check(version))
    checks += tool_checks()
    checks += reference_checks()
    checks += runtime_libs_checks()
    checks.append(font_check())
    checks += station_checks(st, src)
    checks += opcos_station_check(src)
    checks += two_sources_check()
    checks += embedded_guard_checks()
    checks.append(voice_check())
    checks.append(skills_check())
    checks.append(render_check())
    updates = None
    if check_updates:
        c, updates = update_check(version, offline)
        checks.append(c)
    return st, version, checks, updates


# Nhãn người đọc — cùng bộ chữ với các studio anh em, để một người đọc quen một bảng là đọc
# được mọi bảng. `level` trong JSON giữ nguyên chữ thường (hợp đồng cho bên gọi).
MARKS = {"ok": "PASS", "warn": "WARN", "error": "FAIL", "not_checked": "NOT_CHECKED",
         "skip": "SKIP"}


class _DoctorFailed(contract.StationMissing):
    """Có ít nhất một check đỏ. `code` = mã NẶNG NHẤT trong các check đỏ.

    `max()` chứ không phải "thấy cái nào lấy cái đó": thiếu node (3) mà lại còn cấu hình sai
    (2) thì cài node xong vẫn chưa chạy được, nên bên gọi cần nghe "còn phải sửa cấu hình".
    """

    def __init__(self, result):
        super().__init__("trạm video chưa đủ: " + ", ".join(result["errors"]))
        self.result = result
        self.code = max([c["code"] for c in result["checks"] if c["level"] == "error"]
                        or [contract.STATION_MISSING])


def doctor(args):
    st, version, checks, updates = run_checks(args.hf, args.offline, args.check_updates)
    for c in checks:
        line = f"[{MARKS[c['level']]}] {c['name']:<18} {c['detail']}"
        if c["hint"]:
            line += f"\n         → {c['hint']}"
        contract.log(line)
    result = {"video_studio": API_VERSION, "station": st, "hyperframes": version, "checks": checks,
              "errors": [c["name"] for c in checks if c["level"] == "error"],
              "warnings": [c["name"] for c in checks if c["level"] == "warn"],
              "not_checked": [c["name"] for c in checks if c["level"] == "not_checked"]}
    if updates is not None:
        result["updates"] = updates
    if result["errors"]:
        contract.log("\n" + INSTALL_HINT)
        raise _DoctorFailed(result)
    return result


def build_parser(prog="video-studio doctor"):
    ap = argparse.ArgumentParser(prog=prog, description="Kiểm máy và trạm video.")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--hf", metavar="VER", help="kiểm với bản HyperFrames này (x.y.z)")
    ap.add_argument("--check-updates", action="store_true",
                    help="hỏi npm bản HyperFrames mới nhất — chỉ báo, không nâng")
    ap.add_argument("--offline", action="store_true", help="không gọi npx/npm")
    return ap


def main(argv=None):
    """Như mọi lệnh khác, nhưng `doctor` tự dựng dòng JSON vì nó mang theo cả bảng `checks`.

    `except Exception` ở cuối là BẮT BUỘC, không phải cẩn thận thừa: `doctor` là lệnh đi sờ
    vào máy thật (`os.walk` thư mục font, `git check-ignore`, `npm view`), nên một `OSError`
    — liên kết mềm gãy trong thư mục font chẳng hạn — hoàn toàn có thể xảy ra. Trước đây nó
    lọt ra ngoài thành traceback trần: `--json` KHÔNG có dòng JSON nào, và bên gọi theo hợp
    đồng `docs/CONTRACT.md` §2 (đọc dòng cuối stdout) thì vỡ chứ không phải đọc được lỗi.
    """
    args, code = contract.parse(build_parser(), argv)
    if args is None:
        return code
    try:
        result = doctor(args)
    except KeyboardInterrupt:
        raise
    except _DoctorFailed as e:
        if args.json:
            contract.emit({"ok": False, "code": e.code, "error": str(e), **e.result})
        return e.code
    except Exception as e:      # noqa: BLE001 — biên của CLI: mọi lỗi phải thành mã + JSON
        code = contract.classify(e)
        msg = str(e) or e.__class__.__name__
        contract.log(f"[video-studio] LỖI ({code}): {msg}")
        if code == contract.ENGINE_ERROR:
            contract.log(traceback.format_exc().rstrip())
        if args.json:
            contract.emit({"ok": False, "code": code, "error": msg})
        return code
    if args.json:
        contract.emit({"ok": True, **result})
    return contract.OK


if __name__ == "__main__":
    sys.exit(main())
