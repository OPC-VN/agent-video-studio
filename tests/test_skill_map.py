"""Bản đồ kích hoạt của 31 skill và metadata của 10 skill tự viết (RQ-081, SPR-28 TK1, SC10).

`video-routing/references/skill-map.md` ghi, cho mỗi skill: kích hoạt khi nào, mở reference nào, trỏ tới
khuôn / thư viện / kit / engine nào. Bản đồ hỏng **im lặng** khi thêm, gộp hay đổi tên skill, nên test này
canh bốn điều:

1. **Đủ và đúng số.** Bảng đầu có đúng một dòng cho mỗi skill có `SKILL.md` (số lấy từ cây thư mục, không ghi
   cứng); mỗi kit cấp một của `video-kit` có một dòng ở **bảng thứ hai**, không lẫn vào bảng đầu.
2. **Cột kích hoạt không trôi khỏi mô tả.** Ô «Kích hoạt khi» bằng 32 ký tự đầu của `description`
   (phần agent thấy đầu tiên trong danh mục skill).
3. **Không chỉ vào chỗ không có.** Mọi đường reference, asset, khuôn, kit, skill engine ghi trong bản đồ có thật.
4. **10 skill tự viết đúng chuẩn.** Mọi `references/*.md` cấp một được link từ `SKILL.md` kèm «khi nào đọc»;
   `metadata.version` = bản của plugin, `metadata.author` = `agent-video-studio` (DN22 = A), không còn
   `studio_status: "draft"`.

Quy ước đường trong bản đồ (nêu ở đầu `skill-map.md`): cột «Mở reference» tính từ thư mục của skill ở dòng đó;
mọi cột khác tính từ `skills/`; tên skill để trần trong dấu code; lệnh `video-studio <x>` ở cột Engine không bị
dò. Skill HyperFrames (distill từ upstream) ghi «theo upstream» ở cột reference và không bị dò reference.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
MAP = SKILLS / "video-routing" / "references" / "skill-map.md"
ROUTING = SKILLS / "video-routing" / "SKILL.md"
KITS = SKILLS / "video-kit" / "references"

CORE = {"video-routing", "video-mimic", "video-library", "video-kit"}
TIER_CORE, TIER_ACTION, TIER_ENGINE = "chính", "hành động", "engine"
AUTHOR = "agent-video-studio"
UPSTREAM_NOTE = "theo upstream"

# Cột của bảng đầu (tên ô tiêu đề → tên ngắn dùng trong test).
COL = {
    "Skill": "skill",
    "Tầng": "tier",
    "Kích hoạt khi (32 ký tự đầu mô tả)": "trigger",
    "Mở reference (khi nào)": "refs",
    "Khuôn / asset": "assets",
    "Thư viện / kit trỏ tới": "libs",
    "Engine": "engine",
}
KIT_COL = {
    "Kit": "kit",
    "Mở khuôn": "template",
    "Thư viện mở": "libs",
    "Engine": "engine",
}
# «khi nào» trên dòng link: từ báo điều kiện (chữ Việt không dấu cũng tính).
WHEN_WORD = re.compile(r"\b(khi|when|nếu|if|trước khi|trước bước|lần đầu|bắt đầu)\b", re.I)
WHEN_HEADER = re.compile(r"^(khi nào|when|đọc khi)", re.I)
# Reference mới viết trong RQ-081 và dài hơn 100 dòng phải có `## Contents` / `## Mục lục` (SK-15).
NEW_REFERENCES = (
    "skills/video-routing/references/skill-map.md",
    "skills/video-kit/references/animated-film.md",
    "skills/video-library/references/hyperframes-port.md",
)


def _skill_names():
    return sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))


def _distilled():
    data = json.loads((ROOT / "upstream.json").read_text(encoding="utf-8"))
    return set(data["sources"]["hyperframes-skills"]["skills"])


def _own():
    return [n for n in _skill_names() if n not in _distilled()]


def _plugin_version():
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def _scalar(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        return json.loads(raw)
    if raw.startswith("'") and raw.endswith("'") and len(raw) >= 2:
        return raw[1:-1].replace("''", "'")
    return raw


def _frontmatter(path: Path) -> dict:
    """Frontmatter một cấp lồng: `metadata: {version, author}` đọc thành dict. Đủ cho mọi `SKILL.md` của repo."""
    lines = path.read_text(encoding="utf-8").splitlines()
    out, parent = {}, None
    if not lines or lines[0].strip() != "---":
        return out
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if not line.strip():
            continue
        indented = line.startswith((" ", "\t"))
        key, sep, val = line.strip().partition(":")
        if not sep:
            continue
        if indented and parent is not None:
            out[parent][key.strip()] = _scalar(val)
        elif not val.strip():
            parent = key.strip()
            out[parent] = {}
        else:
            parent = None
            out[key.strip()] = _scalar(val)
    return out


def _tables(path: Path):
    """Mọi bảng markdown của file: `[(tiêu đề, [dòng dạng dict])]`, theo thứ tự xuất hiện."""
    lines = path.read_text(encoding="utf-8").splitlines()
    found, i = [], 0
    while i < len(lines):
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if line.lstrip().startswith("|") and re.match(r"^\s*\|[\s:|-]+\|\s*$", nxt):
            header = _cells(line)
            rows, j = [], i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(dict(zip(header, _cells(lines[j]))))
                j += 1
            found.append((header, rows))
            i = j
        else:
            i += 1
    return found


def _cells(line: str):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _map_tables():
    """`(bảng skill, bảng kit)` đã đổi tên cột sang tên ngắn; lỗi rõ khi thiếu bảng."""
    assert MAP.is_file(), "video-routing/references/skill-map.md chưa có (SPR-28 TK1)"
    skill_rows = kit_rows = None
    for header, rows in _tables(MAP):
        if "Skill" in header and "Tầng" in header:
            assert list(COL) == header, f"bảng skill sai cột: {header}"
            skill_rows = [{COL[k]: v for k, v in r.items()} for r in rows]
        elif "Kit" in header:
            assert list(KIT_COL) == header, f"bảng kit sai cột: {header}"
            kit_rows = [{KIT_COL[k]: v for k, v in r.items()} for r in rows]
    assert skill_rows is not None, "skill-map.md chưa có bảng skill (cột «Skill», «Tầng»)"
    assert kit_rows is not None, "skill-map.md chưa có bảng kit thứ hai (cột «Kit»)"
    return skill_rows, kit_rows


def _tokens(cell: str):
    return re.findall(r"`([^`]+)`", cell or "")


def _name(cell: str) -> str:
    toks = _tokens(cell)
    return toks[0] if toks else cell.strip()


def _kit_names():
    return sorted(p.stem for p in KITS.glob("*.md"))


# --- 1. đủ và đúng số --------------------------------------------------------------------------------------


def test_map_covers_every_skill():
    rows, _ = _map_tables()
    names = [_name(r["skill"]) for r in rows]
    assert len(names) == len(set(names)), f"bản đồ có skill lặp: {sorted({n for n in names if names.count(n) > 1})}"
    on_disk = _skill_names()
    assert sorted(set(on_disk) - set(names)) == [], f"skill chưa có dòng trong bản đồ: {sorted(set(on_disk) - set(names))}"
    assert sorted(set(names) - set(on_disk)) == [], f"bản đồ có dòng cho skill không có trên đĩa: {sorted(set(names) - set(on_disk))}"
    assert len(names) == len(on_disk)


def test_map_tiers_match_the_tree():
    rows, _ = _map_tables()
    tier = {_name(r["skill"]): r["tier"] for r in rows}
    own, distilled = set(_own()), _distilled()
    wrong = {}
    for name, got in tier.items():
        want = TIER_ENGINE if name in distilled else TIER_CORE if name in CORE else TIER_ACTION
        if got != want:
            wrong[name] = (got, want)
    assert wrong == {}, f"cột «Tầng» sai (ghi, đúng ra): {wrong}"
    assert {n for n in own if n not in CORE} == {n for n, t in tier.items() if t == TIER_ACTION}
    assert len(distilled) == sum(1 for t in tier.values() if t == TIER_ENGINE)


def test_map_kits_in_second_table():
    rows, kits = _map_tables()
    assert sorted(_name(r["kit"]) for r in kits) == _kit_names(), (
        f"bảng kit phải có đúng một dòng cho mỗi kit cấp một của video-kit: {_kit_names()}")
    in_first = sorted(_name(r["skill"]) for r in rows if _name(r["skill"]) in _kit_names())
    assert in_first == [], f"kit lẫn vào bảng skill (đặt ở bảng thứ hai): {in_first}"


# --- 2. cột kích hoạt khớp mô tả ---------------------------------------------------------------------------


def test_map_trigger_matches_description():
    rows, _ = _map_tables()
    bad = {}
    for r in rows:
        name = _name(r["skill"])
        path = SKILLS / name / "SKILL.md"
        if not path.is_file():
            continue
        want = _frontmatter(path)["description"][:32].strip()
        if r["trigger"].strip() != want:
            bad[name] = (r["trigger"], want)
    assert bad == {}, f"cột «Kích hoạt khi» lệch 32 ký tự đầu của description (ghi, đúng ra): {bad}"


def test_descriptions_within_limit_and_name_matches_folder():
    over, wrong = {}, []
    for n in _skill_names():
        fm = _frontmatter(SKILLS / n / "SKILL.md")
        if fm.get("name") != n:
            wrong.append(n)
        if len(fm.get("description", "")) > 1024:
            over[n] = len(fm["description"])
    assert wrong == [], f"`name` khác tên thư mục: {wrong}"
    assert over == {}, f"description dài hơn 1.024 ký tự: {over}"


# --- 3. đích có thật ---------------------------------------------------------------------------------------


def _is_path(tok: str) -> bool:
    return "/" in tok or re.search(r"\.(md|json|py|mjs|jsonl)$", tok) is not None


def _check_target(tok: str, base: Path, where: str, missing: list):
    if tok.startswith("video-studio ") or tok.startswith("kit:"):
        if tok.startswith("kit:") and tok[4:] not in _kit_names():
            missing.append(f"{where}: {tok}")
        return
    if _is_path(tok):
        target = base / tok.split("#")[0]
        if not target.exists():
            missing.append(f"{where}: {tok}")
    elif tok not in _skill_names():
        missing.append(f"{where}: {tok} (không phải skill)")


def test_map_targets_exist():
    rows, kits = _map_tables()
    missing = []
    for r in rows:
        name = _name(r["skill"])
        if r["refs"].strip() != UPSTREAM_NOTE:
            for tok in _tokens(r["refs"]):
                _check_target(tok, SKILLS / name, f"{name}/refs", missing)
        for col in ("assets", "libs", "engine"):
            for tok in _tokens(r[col]):
                _check_target(tok, SKILLS, f"{name}/{col}", missing)
    for r in kits:
        kit = _name(r["kit"])
        for col in ("template", "libs", "engine"):
            for tok in _tokens(r[col]):
                _check_target(tok, SKILLS, f"kit {kit}/{col}", missing)
        manifest = SKILLS / "video-kit" / "assets" / kit / "kit.json"
        if not manifest.is_file():
            missing.append(f"kit {kit}: thiếu {manifest.relative_to(ROOT).as_posix()}")
        if (SKILLS / "video-kit" / "references" / f"{kit}.md").is_file() is False:
            missing.append(f"kit {kit}: thiếu file kit")
    assert missing == [], f"bản đồ trỏ vào chỗ không có: {missing}"


def test_map_is_linked_from_routing_with_when_to_read():
    """`video-routing/SKILL.md` link bản đồ kèm «khi nào đọc» (đúng bộ kiểm của 10 skill), và bản đồ không dài mà thiếu mục lục."""
    assert MAP.is_file()
    text = ROUTING.read_text(encoding="utf-8")
    assert _link_lines(text, "references/skill-map.md"), "video-routing/SKILL.md chưa link references/skill-map.md"
    assert _has_when(text, "references/skill-map.md"), "dòng link bản đồ thiếu «khi nào đọc»"
    body = MAP.read_text(encoding="utf-8")
    assert "## Contents" in body or "## Mục lục" in body or len(body.splitlines()) <= 100


# --- 4. 10 skill tự viết đúng chuẩn ------------------------------------------------------------------------


def _link_lines(text: str, rel: str):
    """Các dòng của `SKILL.md` có markdown link tới `rel`, kèm tiêu đề bảng gần nhất nếu dòng nằm trong bảng."""
    out, header = [], None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.lstrip().startswith("|"):
            if i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                header = _cells(line)
        else:
            header = None
        if f"]({rel})" in line or f"]({rel}#" in line:
            out.append((line, header if line.lstrip().startswith("|") else None))
    return out


def _has_when(text: str, rel: str) -> bool:
    for line, header in _link_lines(text, rel):
        if header is not None and any(WHEN_HEADER.match(c) for c in header):
            return True
        rest = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", line)
        if WHEN_WORD.search(rest):
            return True
    return False


@pytest.mark.parametrize("name", _own())
def test_self_authored_refs_linked(name):
    skill = SKILLS / name
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    refs = sorted(p.name for p in (skill / "references").glob("*.md")) if (skill / "references").is_dir() else []
    unlinked = [r for r in refs if not _link_lines(text, f"references/{r}")]
    assert unlinked == [], f"{name}/SKILL.md chưa link reference cấp một: {unlinked}"
    no_when = [r for r in refs if not _has_when(text, f"references/{r}")]
    assert no_when == [], (
        f"{name}/SKILL.md link reference mà thiếu «khi nào đọc» (trên dòng link, hoặc bảng có cột «Khi nào đọc»): {no_when}")


@pytest.mark.parametrize("name", _own())
def test_self_authored_metadata(name):
    fm = _frontmatter(SKILLS / name / "SKILL.md")
    meta = fm.get("metadata")
    assert isinstance(meta, dict), f"{name}: thiếu khối metadata"
    assert meta.get("version") == _plugin_version(), f"{name}: metadata.version {meta.get('version')!r} ≠ {_plugin_version()}"
    assert meta.get("author") == AUTHOR, f"{name}: metadata.author {meta.get('author')!r} ≠ {AUTHOR}"
    assert "studio_status" not in meta, f"{name}: còn studio_status (bản nháp cũ)"


def test_distilled_skills_stay_untouched_by_metadata():
    """21 skill HyperFrames không có `metadata.author` của repo này (DN1: giữ nguyên upstream)."""
    stamped = [n for n in sorted(_distilled()) if (_frontmatter(SKILLS / n / "SKILL.md").get("metadata") or {}).get("author") == AUTHOR]
    assert stamped == [], f"skill HyperFrames bị đóng dấu tác giả repo: {stamped}"


@pytest.mark.parametrize("rel", NEW_REFERENCES)
def test_new_long_reference_has_contents(rel):
    path = ROOT / rel
    assert path.is_file(), f"{rel} chưa có"
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) > 100:
        head = "\n".join(lines[:40])
        assert "## Contents" in head or "## Mục lục" in head, f"{rel} dài {len(lines)} dòng, thiếu ## Contents ở đầu"


def test_hyperframes_registry_points_to_video_library_without_moving_its_trigger():
    """DN23 (ca 6): một câu thêm vào description của `hyperframes-registry`, 32 ký tự đầu giữ nguyên."""
    desc = _frontmatter(SKILLS / "hyperframes-registry" / "SKILL.md")["description"]
    assert desc.startswith("Search, install and wire registry"), desc[:40]
    assert "video-library" in desc, "description của hyperframes-registry chưa trỏ `video-library` (DN23)"


def test_when_to_read_check_has_a_negative_control():
    """Đối chứng âm (review SPR-28 RF4): dòng link không nói khi nào thì phải đỏ, dòng có «khi …» hoặc bảng «Khi nào đọc» thì xanh."""
    assert not _has_when("Xem [x](references/a.md) để biết thêm các bước.", "references/a.md")
    assert not _has_when("| [x](references/a.md) | tài liệu về cách cắt |", "references/a.md")
    assert _has_when("Khi cần chọn công cụ: [x](references/a.md).", "references/a.md")
    assert _has_when("| Khi nào đọc | Reference |\n|---|---|\n| cắt cảnh | [x](references/a.md) |", "references/a.md")
