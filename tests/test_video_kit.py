"""Lưới cho skill chính `video-kit` và 4 kit của nó (RQ-081, SPR-29).

`video-kit` là skill làm **tập mới của một chuỗi** theo bộ mẫu (kit). Mỗi kit là một reference cấp một
`references/<kit>.md` viết theo `assets/kit-template.md`, có tài sản máy đọc `assets/<kit>/kit.json` hợp
`assets/kit.schema.json`. Tài sản tập cũ của người dùng nằm ở trạm (`<trạm>/library/kits/<kit>/`), không vào Git.

Canh ở đây những thứ hỏng **im lặng** khi dời file và đổi tên skill:

1. kit thiếu mục bắt buộc của khuôn, hoặc `kit.json` sai kiểu;
2. script tự định vị (`build.py`, `.mjs`, `build_*.example.py`, `osm_overlay.py`) trỏ đường cũ sau `git mv`;
3. kit trỏ đường (khuôn, thư viện, skill engine) không còn;
4. dữ liệu trạm (`episodes.jsonl`, `kit.local.json`) lọt vào cây `skills/`;
5. tập cũ ở trạm không vào gói sao lưu.
"""
import ast
import importlib.util
import json
import os
import re
from pathlib import Path

import pytest

from video_studio import station
from video_studio.effect_library.template import CONTRACT_HEADINGS

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
KIT = SKILLS / "video-kit"
LIBRARY = SKILLS / "video-library"

KITS = ("vlog", "real-estate", "lyric", "news", "animated-film", "zoom-presentation", "tech-3d")
# 6 mục hợp đồng của khuôn template hiệu ứng (`CONTRACT_HEADINGS`) cộng mục dành riêng cho kit.
EXTRA_HEADING = "Tập cũ và tài sản kế thừa"
KIT_HEADINGS = (
    "Nguồn gốc và quyền",
    "Bất biến sáng tạo",
    "Hợp đồng câu chuyện và thay thế",
    "Thời gian và khung hình",
    "Yêu cầu vật liệu",
    "Kiểm duyệt",
    EXTRA_HEADING,
)
KIT_KEYS = ("kit", "series", "ratio", "duration_s", "engine_skill", "storyboard", "brief",
            "library_entries", "style", "voice", "rights")
REAL_ESTATE_MODES = ("location", "land-plot", "short-map")
HEADING = re.compile(r"^##\s+(?:\d+\.\s+)?(.+?)\s*$", re.M)


def _headings(path: Path):
    return [m.group(1) for m in HEADING.finditer(path.read_text(encoding="utf-8"))]


def _frontmatter(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    out = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            key, sep, val = line.partition(":")
            if sep and not line.startswith((" ", "\t")):
                out[key.strip()] = val.strip().strip('"').strip("'")
    return out


def test_kit_headings_match_effect_template_contract():
    """Danh sách mục của kit = 6 mục hợp đồng của khuôn template hiệu ứng + mục tập cũ."""
    assert KIT_HEADINGS == (*CONTRACT_HEADINGS, EXTRA_HEADING)


def test_video_kit_skill_exists_and_routes_series():
    skill = KIT / "SKILL.md"
    assert skill.is_file(), "skills/video-kit/SKILL.md chưa có (SPR-29)"
    fm = _frontmatter(skill)
    assert fm.get("name") == "video-kit"
    desc = fm.get("description", "")
    assert desc.startswith("Make the next video of a series: "), desc[:60]
    assert "video-mimic" in desc, "mô tả thiếu câu loại trừ trỏ `video-mimic` (học video của người khác)"
    text = skill.read_text(encoding="utf-8")
    links = set(re.findall(r"\]\(([^)#\s]+)", text))
    for kit in KITS:
        assert f"references/{kit}.md" in links, f"SKILL.md chưa link kit {kit}"
    assert "assets/kit-template.md" in links
    for link in links:
        if "://" not in link:
            assert (skill.parent / link).is_file(), f"link gãy trong video-kit/SKILL.md: {link}"


def test_backup_hint_for_personal_export():
    """`export --personal` bỏ `library/`; SKILL.md phải nói cần `--include library` khi chuyển máy."""
    text = (KIT / "SKILL.md").read_text(encoding="utf-8")
    assert "export --personal" in text and "--include library" in text


@pytest.mark.parametrize("kit", KITS)
def test_every_kit_follows_template(kit):
    path = KIT / "references" / f"{kit}.md"
    assert path.is_file(), f"video-kit/references/{kit}.md chưa có"
    have = _headings(path)
    missing = [h for h in KIT_HEADINGS if h not in have]
    assert missing == [], f"{kit}.md thiếu mục của kit-template.md: {missing}"


def test_kit_template_has_every_heading():
    path = KIT / "assets" / "kit-template.md"
    assert path.is_file(), "assets/kit-template.md chưa có"
    missing = [h for h in KIT_HEADINGS if h not in _headings(path)]
    assert missing == [], f"kit-template.md thiếu mục: {missing}"


def _check(value, schema, where="$"):
    """Kiểm tối thiểu theo JSON Schema: type, enum, required, properties, additionalProperties, items,
    minItems, minimum, pattern. Không thêm thư viện `jsonschema` (pyproject không có phụ thuộc)."""
    errors = []
    types = {"object": dict, "array": list, "string": str, "boolean": bool,
             "number": (int, float), "integer": int}
    t = schema.get("type")
    if t:
        ok = isinstance(value, types[t]) and not (t in ("number", "integer") and isinstance(value, bool))
        if not ok:
            return [f"{where}: cần {t}, có {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} ngoài {schema['enum']}")
    if "pattern" in schema and isinstance(value, str) and not re.search(schema["pattern"], value):
        errors.append(f"{where}: {value!r} không khớp {schema['pattern']}")
    if "minimum" in schema and isinstance(value, (int, float)) and value < schema["minimum"]:
        errors.append(f"{where}: {value} < {schema['minimum']}")
    if isinstance(value, dict):
        for key in schema.get("required", ()):
            if key not in value:
                errors.append(f"{where}: thiếu khoá {key}")
        props = schema.get("properties", {})
        for key, sub in value.items():
            if key in props:
                errors += _check(sub, props[key], f"{where}.{key}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{where}: khoá lạ {key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{where}: ít hơn {schema['minItems']} phần tử")
        if "items" in schema:
            for i, item in enumerate(value):
                errors += _check(item, schema["items"], f"{where}[{i}]")
    return errors


def _schema():
    path = KIT / "assets" / "kit.schema.json"
    assert path.is_file(), "assets/kit.schema.json chưa có"
    return json.loads(path.read_text(encoding="utf-8"))


def test_schema_requires_the_contract_keys():
    schema = _schema()
    assert tuple(schema["required"]) == KIT_KEYS
    assert set(schema["properties"]) == set(KIT_KEYS)
    assert schema.get("additionalProperties") is False


def test_checker_catches_bad_values():
    """Đối chứng âm: bộ kiểm tối thiểu không rỗng (khoá lạ, thiếu khoá, sai kiểu đều bị bắt)."""
    schema = _schema()
    good = json.loads((KIT / "assets" / "vlog" / "kit.json").read_text(encoding="utf-8"))
    assert _check(good, schema) == []
    assert _check({**good, "bonus": 1}, schema)
    assert _check({k: v for k, v in good.items() if k != "rights"}, schema)
    assert _check({**good, "duration_s": "60"}, schema)


@pytest.mark.parametrize("kit", KITS)
def test_every_kit_has_valid_kit_json(kit):
    path = KIT / "assets" / kit / "kit.json"
    assert path.is_file(), f"assets/{kit}/kit.json chưa có"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data.get("kit") == kit
    assert _check(data, _schema()) == []


@pytest.mark.parametrize("kit", KITS)
def test_kit_links_resolve(kit):
    """Mọi đường trong `kit.json` (khuôn, thư viện, skill engine) và mọi link tương đối của file kit có thật."""
    data = json.loads((KIT / "assets" / kit / "kit.json").read_text(encoding="utf-8"))
    assert (SKILLS / data["engine_skill"] / "SKILL.md").is_file(), data["engine_skill"]
    paths = [data["storyboard"], data["brief"], *data["library_entries"]]
    missing = [p for p in paths if not (SKILLS / p).exists()]
    assert missing == [], f"kit.json của {kit} trỏ đường không có (tính từ skills/): {missing}"
    entry = KIT / "references" / f"{kit}.md"
    text = entry.read_text(encoding="utf-8")
    bad = []
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if "://" in link:
            continue
        if not (entry.parent / link).resolve().exists():
            bad.append(link)
    for tok in re.findall(r"`(skills/[^`\s*<>]+)`", text):
        if not (ROOT / tok).exists():
            bad.append(tok)
    assert bad == [], f"{kit}.md trỏ đường không có: {bad}"


def test_episodes_template_is_valid_jsonl():
    path = KIT / "assets" / "episodes-template.jsonl"
    assert path.is_file(), "assets/episodes-template.jsonl chưa có"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert rows and all(isinstance(r, dict) for r in rows)
    assert {"episode", "date", "kit"} <= set(rows[0])


def test_real_estate_modes():
    """`real-estate.md`: 3 cách dựng + mục «Phối cách dựng»; mỗi cách có file riêng trong `real-estate/`."""
    path = KIT / "references" / "real-estate.md"
    assert path.is_file(), "real-estate.md chưa có"
    text = path.read_text(encoding="utf-8")
    for mode in REAL_ESTATE_MODES:
        assert f"`{mode}`" in text, f"real-estate.md thiếu cách dựng `{mode}`"
        assert (KIT / "references" / "real-estate" / f"{mode}.md").is_file(), f"real-estate/{mode}.md chưa có"
    assert any("Phối cách dựng" in h for h in _headings(path)), "thiếu mục «Phối cách dựng»"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_real_estate_scripts_resolve():
    """Script tự định vị không gãy sau `git mv`: thư mục assets của `build.py` đủ file, mọi `import`/`new URL`
    tương đối trong `.mjs` trỏ file có thật, `osm_overlay._geo()` tìm được `geo_cfg.py`, `build_*.example.py`
    chèn đường `sys.path` vào thư mục có thật."""
    scripts = KIT / "scripts" / "real-estate" / "short-map"
    build = _load(scripts / "build.py", "short_map_build")
    assets = Path(build.assets_dir())
    for name in ("style.css", "scene.js", "composition.html"):
        assert (assets / name).is_file(), f"{assets}/{name} không có"

    mjs = [*(KIT / "scripts").rglob("*.mjs"), *(KIT / "assets").rglob("*.mjs")]
    assert mjs, "không có .mjs nào của kit"
    rel_import = re.compile(r"""(?:from\s+|import\s+|new URL\(\s*)['"](\.{1,2}/[^'"]+)['"]""")
    bad = []
    for f in mjs:
        for rel in rel_import.findall(f.read_text(encoding="utf-8")):
            if not (f.parent / rel).resolve().exists():
                bad.append(f"{f.relative_to(ROOT).as_posix()} → {rel}")
    assert bad == [], f"đường tương đối trong .mjs trỏ file không có: {bad}"

    overlay = _load(KIT / "assets" / "real-estate" / "location" / "osm_overlay.py", "osm_overlay_kit")
    old = os.environ.pop("GEO_CFG_PATH", None)
    try:
        geo = overlay._geo()
    finally:
        if old is not None:
            os.environ["GEO_CFG_PATH"] = old
    assert hasattr(geo, "to_frame"), "osm_overlay._geo() không nạp được geo_cfg.py"

    examples = sorted((KIT / "assets" / "real-estate" / "location").glob("build_*.example.py"))
    assert len(examples) == 4, [e.name for e in examples]
    pat_sk = re.compile(r'SK = os\.environ\.get\("REAL_ESTATE_ASSETS"\) or os\.path\.normpath\(os\.path\.join\(HERE, ([^)]*)\)\)')
    pat_ins = re.compile(r"sys\.path\.insert\(0, os\.path\.join\(SK, ([^)]*)\)\)")
    bad, checked = [], 0
    for f in examples:
        text = f.read_text(encoding="utf-8")
        m = pat_sk.search(text)
        if not m:
            continue  # `build_composition.example.py` không tự định vị
        checked += 1
        sk = Path(os.path.normpath(os.path.join(f.parent, *ast.literal_eval("(" + m.group(1) + ",)"))))
        for parts in pat_ins.findall(text):
            target = sk.joinpath(*ast.literal_eval("(" + parts + ",)"))
            if not target.is_dir():
                bad.append(f"{f.name}: {target}")
    assert checked == 3, f"phải kiểm đúng 3 ví dụ tự định vị (draft2, v2, v3), kiểm được {checked}: regex không còn khớp?"
    assert bad == [], f"build_*.example.py chèn sys.path vào thư mục không có: {bad}"


def test_no_station_data_in_repo():
    """Dữ liệu trạm không vào cây `skills/`: `episodes.jsonl`, `kit.local.json` (khuôn `episodes-template.jsonl` thì được)."""
    found = [p.relative_to(ROOT).as_posix() for name in ("episodes.jsonl", "kit.local.json")
             for p in SKILLS.rglob(name)]
    assert found == [], f"dữ liệu trạm nằm trong repo: {found}"


def test_backup_lists_kit_episodes(tmp_path):
    """RK8: tập cũ ở trạm (`library/kits/<kit>/episodes.jsonl`) vào gói sao lưu; gói cá nhân chỉ mang theo khi
    có `--include library`."""
    episodes = tmp_path / "library" / "kits" / "vlog" / "episodes.jsonl"
    episodes.parent.mkdir(parents=True)
    episodes.write_text('{"episode": 1}\n', encoding="utf-8")
    (tmp_path / "cache").mkdir()
    (tmp_path / "cache" / "junk.bin").write_bytes(b"x")
    rels = [rel for _full, rel in station.backup_files(str(tmp_path))]
    assert "library/kits/vlog/episodes.jsonl" in rels
    assert not any(r.startswith("cache/") for r in rels)
    personal = [rel for _full, rel in station.personal_files(str(tmp_path))]
    assert "library/kits/vlog/episodes.jsonl" not in personal
    personal = [rel for _full, rel in station.personal_files(str(tmp_path), include=("library",))]
    assert "library/kits/vlog/episodes.jsonl" in personal


VLOG_CATALOG = ("layout-library", "transitions-mode-switch", "visual-vocabulary", "pattern-index",
                "asset-sourcing", "audio-patterns", "idea-to-visual", "library-contract",
                "text-and-infographic-motion")


def test_vlog_files_landed_in_both_homes():
    """Kit `vlog` nhận 3 file reference + 7 khuôn + `pace_check.py`; thư viện nhận 9 reference catalog + `build_index.py`."""
    kit = KIT / "references" / "vlog"
    for name in ("vlog-design.md", "workflow.md", "example-storyboard.md"):
        assert (kit / name).is_file(), f"video-kit/references/vlog/{name} chưa có"
    templates = sorted(p.name for p in (KIT / "assets" / "vlog").glob("*.md"))
    assert len(templates) == 7, templates
    assert (KIT / "scripts" / "pace_check.py").is_file()
    cat = LIBRARY / "assets" / "vlog-catalog"
    for name in VLOG_CATALOG:
        assert (cat / f"{name}.md").is_file(), f"video-library/assets/vlog-catalog/{name}.md chưa có"
    assert (cat / "build_index.py").is_file()
    first = next(ln for ln in (kit / "vlog-design.md").read_text(encoding="utf-8").splitlines() if ln.strip())
    assert re.match(r"^Gộp từ skill `[a-z0-9-]+` \(RQ-081\)", first), first
