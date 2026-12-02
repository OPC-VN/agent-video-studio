"""Validate a news brief, materialize media and freeze the render inputs."""
from __future__ import annotations

import hashlib
import html
import io
import ipaddress
import json
import math
import os
import re
import stat
import tempfile
from datetime import date
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit, urlunsplit

from PIL import Image, ImageOps

JOBS = {
    "daily-ai-news": ("ai", "daily", ("website",)),
    "daily-data-news": ("data", "daily", ("website",)),
    "weekly-ai-news": ("ai", "weekly", ("website", "newsletter")),
    "weekly-data-news": ("data", "weekly", ("website", "newsletter")),
    "weekly-repo": ("ai", "repo", ()),
    "opc-news": ("opc", "weekly", ("website",)),
}
PATTERNS = {"IG-04": "flow", "IG-07": "bars", "IG-08": "stat",
            "flow": "flow", "bars": "bars", "stat": "stat", "compare": "compare", "demo": "demo"}
FORMATS = {"JPEG", "PNG", "WEBP"}
IMAGE_BYTES = 12_000_000
MAX_PIXELS = 24_000_000
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")


class Invalid(ValueError):
    """The package or input violates the contract."""


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        return digest.hexdigest()


def read_json(path, limit=2_000_000):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise Invalid("JSON vượt giới hạn")
    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Invalid("JSON không hợp lệ") from exc


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("JSON có khóa trùng")
        result[key] = value
    return result


def ordinary_directory(path):
    path = path.absolute()
    for parent in (*reversed(path.parents), path):
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise Invalid("thư mục phải là đường cục bộ thường, không qua liên kết")
    return path


def output_file(root, name):
    path = root / name
    ordinary_directory(path.parent)
    if os.path.lexists(path):
        local_file(root, name)
    return path


def write_bytes(path, data):
    ordinary_directory(path.parent)
    fd, temporary = tempfile.mkstemp(prefix=".edition-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def write_json(path, value):
    write_bytes(path, canonical(value) + b"\n")


def local_file(root, name):
    if not isinstance(name, str) or "\\" in name or ":" in name or len(name) > 240:
        raise Invalid("đường tệp không hợp lệ")
    parts = name.split("/")
    path = ordinary_directory(root)
    for part in parts:
        if part in {"", ".", ".."} or part != part.strip() or part.endswith(".") or PureWindowsPath(part).is_reserved():
            raise Invalid("đường tệp không hợp lệ")
        path = path / part
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise Invalid("từ chối liên kết hoặc reparse point")
    if not stat.S_ISREG(info.st_mode):
        raise Invalid("đầu vào phải là tệp thường")
    return path


def text(value, maximum=600):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or "\x00" in value:
        raise Invalid("thiếu hoặc sai dữ liệu chữ")
    return value.strip()


def ident(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise Invalid("ID không hợp lệ")
    return value


def mapping(value):
    if not isinstance(value, dict):
        raise Invalid("cần một đối tượng JSON")
    return value


def array(value, minimum, maximum):
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise Invalid("số phần tử không hợp lệ")
    return value


def public_url(value):
    try:
        parsed = urlsplit(text(value, 1500))
        host = parsed.hostname
        if (parsed.scheme != "https" or not host or "." not in host or parsed.username or parsed.password
            or parsed.port not in (None, 443) or "\\" in value or any(c.isspace() for c in value)
            or host.lower().endswith((".local", ".internal", ".localhost"))):
            raise Invalid("cần URL HTTPS công khai")
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            address = None
        if address and not address.is_global:
            raise Invalid("cần URL HTTPS công khai")
        return urlunsplit(("https", host.lower(), parsed.path or "/", parsed.query, ""))
    except ValueError as exc:
        raise Invalid("cần URL HTTPS công khai") from exc


def url_identity(url):
    parts = urlsplit(url)
    return parts.hostname, parts.path.rstrip("/") or "/"


def validate_brief(raw, job):
    doc = mapping(raw)
    if type(doc.get("schema_version")) is not int or doc["schema_version"] != 1 or doc.get("job") != job or job not in JOBS:
        raise Invalid("schema hoặc job sai")
    value = text(doc.get("edition"), 10)
    try:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError
    except ValueError as exc:
        raise Invalid("kỳ phải có dạng YYYY-MM-DD") from exc
    text(doc.get("headline"), 100)
    brand = mapping(doc.get("brand"))
    for key in ("a", "b"):
        text(brand.get(key), 28)
    public_url(brand.get("site"))
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", text(brand.get("accent"), 7)):
        raise Invalid("màu thương hiệu phải là RGB hex")
    editorial = mapping(doc.get("editorial"))
    ident(editorial.get("topic_key"))
    source_ids, source_urls = set(), set()
    for source in array(doc.get("sources"), 1, 40):
        source = mapping(source)
        name = ident(source.get("source_id"))
        url = url_identity(public_url(source.get("original_page")))
        if name in source_ids or url in source_urls:
            raise Invalid("nguồn trùng")
        source_ids.add(name)
        source_urls.add(url)
        text(source.get("fact"))
    scripts = mapping(doc.get("scripts"))
    for variant in ("full", "short"):
        text(scripts.get(variant), 15_000)
    for prior in array(editorial.get("seen"), 0, 200):
        prior = mapping(prior)
        if ident(prior.get("topic_key")) == editorial["topic_key"] or url_identity(public_url(prior.get("url"))) in source_urls:
            raise Invalid("tin trùng lịch sử biên tập")
    return source_ids


def scene_check(scene, sources):
    sid = ident(scene.get("scene_id"))
    text(scene.get("story_point"), 85)
    for variant in ("full", "short"):
        text(scene.get(f"narration_{variant}"), 1800 if variant == "full" else 420)
    need = mapping(scene.get("visual_need"))
    count, required = need.get("count"), need.get("evidence_required")
    if type(count) is not int or not 0 <= count <= 3 or type(required) is not bool or (required and count == 0):
        raise Invalid("số ảnh hoặc điều kiện ảnh bằng chứng sai")
    subject = text(need.get("required_visual"), 250)
    slots = need.get("asset_slots")
    if count == 1 and slots is None:
        slots = [need.get("candidates")]
    if count == 0 and slots is None:
        slots = []
    array(slots, count, count)
    info = mapping(scene.get("infographic"))
    if not isinstance(info.get("pattern"), str) or info["pattern"] not in PATTERNS:
        raise Invalid("loại infographic không hỗ trợ")
    if not all(ident(item) in sources for item in array(info.get("source_ids"), 1, 8)):
        raise Invalid("infographic trỏ nguồn không có")
    layout = mapping(info.get("layout"))
    for variant in ("full", "short"):
        if layout.get(variant) not in {"side-by-side", "stacked"}:
            raise Invalid("bố cục Full/Short không hợp lệ")
    for key in ("frame", "motion", "narration_cue"):
        text(info.get(key), 130)
    if info["motion"] not in {"reveal by step", "fade", "none"}:
        raise Invalid("kiểu chuyển động chưa hỗ trợ")
    if "cue_fraction" in info and (type(info["cue_fraction"]) not in (float, int) or not 0 <= info["cue_fraction"] <= 0.6):
        raise Invalid("mốc infographic phải nằm trong phần đầu thoại")
    for item in array(info.get("data"), 1, 4):
        item = mapping(item)
        text(item.get("label"), 35)
        value = item.get("value")
        if type(value) in (float, int):
            if not -1e15 <= value <= 1e15 or not math.isfinite(value):
                raise Invalid("số liệu không hợp lệ")
            text(item.get("unit"), 24)
        else:
            text(value, 70)
        if "icon" in item:
            ident(item["icon"])
    return sid, subject, required, slots


def public_download(url):
    from video_studio import _netfetch

    try:
        final, _, data = _netfetch.fetch_public(url, max_bytes=IMAGE_BYTES, timeout=12)
        public_url(final)
    except (_netfetch.FetchError, OSError, ValueError) as exc:
        raise Invalid("tải ảnh thất bại hoặc đích chuyển hướng bị từ chối") from exc
    return data


def decode_picture(data):
    if not isinstance(data, bytes) or not 0 < len(data) <= IMAGE_BYTES:
        raise Invalid("dung lượng ảnh không hợp lệ")
    try:
        with Image.open(io.BytesIO(data), formats=sorted(FORMATS)) as image:
            w, h = image.size
            if min(w, h) < 300 or max(w, h) < 800 or w * h > MAX_PIXELS or getattr(image, "is_animated", False):
                raise Invalid("ảnh quá nhỏ, quá lớn hoặc không phải ảnh tĩnh")
            normalized = ImageOps.exif_transpose(image).convert("RGB")
            w, h = normalized.size
            pixels = normalized.convert("L").resize((9, 8), Image.Resampling.LANCZOS).tobytes()
            dhash = sum(1 << (y * 8 + x) for y in range(8) for x in range(8)
                        if pixels[y * 9 + x] > pixels[y * 9 + x + 1])
            out = io.BytesIO()
            normalized.save(out, format="PNG")
            content = out.getvalue()
            if len(content) > IMAGE_BYTES:
                raise Invalid("ảnh chuẩn hóa vượt dung lượng")
            return content, (w, h), dhash
    except (OSError, Image.DecompressionBombError) as exc:
        raise Invalid("file ảnh không giải mã được") from exc


def choose_candidate(item, root, sid, subject, evidence, downloader):
    item = mapping(item)
    if item.get("reviewed_for") != sid or item.get("visual_subject") != subject:
        raise Invalid("ảnh chưa được agent xác nhận đúng cảnh và chủ thể")
    kind = item.get("kind")
    if kind not in {"evidence", "illustration"} or (evidence and kind != "evidence"):
        raise Invalid("ảnh minh họa không thay được ảnh bằng chứng")
    page, url = public_url(item.get("page")), public_url(item.get("media_url"))
    credit, rights = text(item.get("credit"), 85), text(item.get("rights_basis"), 350)
    if rights.casefold() in {"unknown", "unclear", "n/a", "tbd", "chưa rõ"}:
        raise Invalid("thiếu căn cứ quyền sử dụng")
    reviewed_hash = item.get("reviewed_sha256")
    if reviewed_hash is not None and (not isinstance(reviewed_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", reviewed_hash)):
        raise Invalid("SHA-256 đã duyệt không hợp lệ")
    local = item.get("local_file")
    if (local is None or evidence) and reviewed_hash is None:
        raise Invalid("ảnh bằng chứng hoặc ảnh tải mạng cần SHA-256 của đúng file đã duyệt")
    if local is not None:
        if not isinstance(local, str) or Path(local).suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise Invalid("đường tệp nguồn phải là tệp ảnh được hỗ trợ")
        path = local_file(root, local)
        with path.open("rb") as stream:
            data = stream.read(IMAGE_BYTES + 1)
    elif downloader:
        data = downloader(url)
    else:
        raise Invalid("ảnh chưa có cục bộ và lượt này không tải mạng")
    normalized, size, visual = decode_picture(data)
    if reviewed_hash is not None and sha(data) != reviewed_hash:
        raise Invalid("file tải về khác ảnh đã duyệt")
    return normalized, visual, {
        "page": page, "url": url, "credit": credit, "rights_basis": rights, "kind": kind,
        "sha256": sha(normalized), "original_sha256": sha(data), "size": size, "visual_hash": f"{visual:016x}",
    }


def prepare(brief, root, out, job, downloader=None):
    write_json(out / "asset-report.json", {"status": "CHECKING"})
    sources = validate_brief(brief, job)
    scenes = array(brief.get("scenes"), 2, 20)
    ids, seen_urls, seen_hashes, seen_visuals = set(), set(), set(), set()
    # An operator may supply the earlier editions' verified fingerprints with the brief.
    for earlier in array(brief.get("prior_assets", []), 0, 500):
        earlier = mapping(earlier)
        seen_urls.add(url_identity(public_url(earlier.get("url"))))
        digest, signature = earlier.get("sha256"), earlier.get("visual_hash")
        if not (isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest)
                and isinstance(signature, str) and re.fullmatch(r"[0-9a-f]{16}", signature)):
            raise Invalid("dấu kiểm ảnh lịch sử không hợp lệ")
        seen_hashes.add(digest)
        seen_visuals.add(int(signature, 16))
    report, assets, files = [], [], {}
    total_bytes = 0
    for index, scene in enumerate(scenes, 1):
        entry = {"scene": f"#{index}", "assets": [], "errors": []}
        report.append(entry)
        try:
            sid, subject, evidence, slots = scene_check(mapping(scene), sources)
            entry["scene"] = sid
            if sid.casefold() in ids:
                raise Invalid("ID cảnh trùng")
            ids.add(sid.casefold())
        except Invalid as exc:
            entry["errors"].append(str(exc))
            continue
        for seq, candidates in enumerate(slots, 1):
            attempts = []
            if not isinstance(candidates, list) or len(candidates) > 6:
                entry["errors"].append(f"slot {seq}: danh sách ứng viên sai")
                continue
            for number, candidate in enumerate(candidates, 1):
                try:
                    image, signature, record = choose_candidate(candidate, root, sid, subject, evidence, downloader)
                    url, digest = url_identity(record["url"]), record["sha256"]
                    if url in seen_urls or digest in seen_hashes or any((old ^ signature).bit_count() <= 3 for old in seen_visuals):
                        raise Invalid("URL hoặc file ảnh trùng")
                except (Invalid, OSError) as exc:
                    attempts.append({"candidate": number, "error": str(exc) if isinstance(exc, Invalid) else "file ảnh không đọc được"})
                    continue
                seen_urls.add(url)
                seen_hashes.add(digest)
                seen_visuals.add(signature)
                relative = f"assets/{sid}-{seq}.png"
                record.update(scene=sid, slot=seq, candidate=number, file=relative)
                total_bytes += len(image)
                if total_bytes > 120_000_000:
                    raise Invalid("tổng dung lượng ảnh của kỳ vượt giới hạn")
                files[relative] = image
                assets.append(record)
                entry["assets"].append({"slot": seq, "picked": number, "failed_attempts": attempts})
                break
            else:
                if evidence or scene["visual_need"].get("allow_internal_graphic") is not True:
                    entry["errors"].append(f"slot {seq}: thiếu ảnh hợp lệ")
                entry["assets"].append({"slot": seq, "picked": None, "failed_attempts": attempts})
    if any(row["errors"] for row in report):
        write_json(out / "asset-report.json", {"status": "HOLD", "scenes": report})
        return None
    asset_dir = out / "assets"
    asset_dir.mkdir(exist_ok=True)
    ordinary_directory(asset_dir)
    for relative, payload in files.items():
        write_bytes(out / relative, payload)
    manifest = {"schema_version": 1, "job": job, "edition": brief["edition"],
                "brief_sha256": sha(canonical(brief)), "assets": assets}
    write_json(out / "brief.json", brief)
    write_json(out / "assets.json", manifest)
    storyboard_path = out / "storyboard.html"
    write_bytes(storyboard_path, storyboard(brief, assets).encode())
    write_json(out / "asset-report.json", {"status": "ASSETS_READY", "scenes": report})
    write_json(out / "input-lock.json", {"assets_sha256": sha(canonical(manifest)),
                                         "brief_sha256": manifest["brief_sha256"],
                                         "storyboard_sha256": file_hash(storyboard_path)})
    return manifest


def storyboard(brief, assets):
    esc = html.escape
    sections = []
    for scene in brief["scenes"]:
        sid = scene["scene_id"]
        info = scene["infographic"]
        visuals = "".join(
            f'<figure><img src="{esc(asset["file"])}" alt="{esc(scene["visual_need"]["required_visual"])}">'
            f'<figcaption>{esc(asset["credit"])} · {esc(asset["rights_basis"])} · {esc(asset["page"])}</figcaption></figure>'
            for asset in assets if asset["scene"] == sid)
        data = "".join(f'<li>{esc(i["label"])} · {esc(str(i["value"]))} {esc(i.get("unit", ""))}</li>' for i in info["data"])
        plan = scene.get("motion_plan")
        direction = ""
        if isinstance(plan, dict):
            fields = (("Dạng hình", "visual_mode"), ("Câu hỏi hình trả lời", "visual_purpose"),
                      ("Bố cục", "composition"), ("Hành động theo lời", "signature_motion"))
            notes = "".join(f'<dt>{label}</dt><dd>{esc(plan[key])}</dd>'
                            for label, key in fields if isinstance(plan.get(key), str) and plan[key].strip())
            if notes:
                direction = f"<dl>{notes}</dl>"
        sections.append(
            f'<section><h2>{esc(scene["story_point"])} <small>{sid}</small></h2>'
            f'<p><b>Full</b> {esc(scene["narration_full"])}</p><p><b>Short</b> {esc(scene["narration_short"])}</p>'
            f'<p>{esc(info["frame"])} · {esc(info["narration_cue"])}</p>{direction}<ul>{data}</ul>'
            f'<div class="images">{visuals or "<p>Đồ họa nội bộ từ dữ kiện trong cảnh.</p>"}</div></section>')
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>Storyboard</title><style>body{background:#091223;color:#f1f6ff;font:16px system-ui;padding:24px;max-width:1050px;margin:auto}'
            'section{border-top:1px solid #4d6d89;padding:12px 0}small,figcaption{color:#aac2d6}'
            '.images{display:flex;flex-wrap:wrap;gap:15px}figure{margin:0;width:300px;max-width:100%}img{width:100%;height:auto}'
            'figcaption{overflow-wrap:anywhere}dt{font-weight:700}dd{margin:0 0 6px}</style></head>'
            f'<body><h1>{esc(brief["headline"])}</h1>{"".join(sections)}</body></html>')


def locked_inputs(root):
    files = [local_file(root, name) for name in ("brief.json", "assets.json", "input-lock.json", "asset-report.json")]
    brief, manifest, lock, report = map(read_json, files)
    if (report.get("status") != "ASSETS_READY" or sha(canonical(brief)) != lock["brief_sha256"]
        or sha(canonical(manifest)) != lock["assets_sha256"]
        or file_hash(local_file(root, "storyboard.html")) != lock["storyboard_sha256"]):
        raise Invalid("manifest đầu vào đổi hoặc chưa đạt")
    source_ids = validate_brief(brief, brief["job"])
    scenes = {sid: (required, len(slots)) for sid, _, required, slots in
              (scene_check(scene, source_ids) for scene in brief["scenes"])}
    slots_seen = set()
    for asset in manifest["assets"]:
        sid, slot = asset["scene"], asset["slot"]
        if (sid not in scenes or type(slot) is not int or not 1 <= slot <= scenes[sid][1]
            or (sid, slot) in slots_seen or asset["file"] != f"assets/{sid}-{slot}.png"):
            raise Invalid("manifest trỏ sai cảnh hoặc tệp ảnh")
        slots_seen.add((sid, slot))
        text(asset["credit"], 85)
        if file_hash(local_file(root, asset["file"])) != asset["sha256"]:
            raise Invalid("ảnh thay đổi sau cổng")
    if any(required and any((sid, slot) not in slots_seen for slot in range(1, total + 1))
           for sid, (required, total) in scenes.items()):
        raise Invalid("manifest thiếu ảnh bằng chứng")
    return brief, manifest, lock
