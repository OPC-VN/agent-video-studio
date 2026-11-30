"""Static checks for the procedural line-art assets and routing cases."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "skills/video-library"
ASSETS = LIBRARY / "assets/line-art-motion"
# Skill nét mực đã gộp vào `video-library` (RQ-081 SPR-26): file của nó = assets + reference + thư mục con.
REFERENCE = LIBRARY / "references/line-art-motion.md"
EVALS = ROOT / "tests/evals/video-library/line-art"


def line_art_files():
    return [REFERENCE, *(p for d in (ASSETS, LIBRARY / "references/line-art-motion") for p in d.rglob("*") if p.is_file())]


FORBIDDEN = ("Math.random", "Date.now", "performance.now", "setTimeout", "setInterval", "requestAnimationFrame", "pointermove", "fetch(", "https://", "http://")


def scan_forbidden(text):
    return [item for item in FORBIDDEN if item in text]


def test_scanner_detects_each_forbidden_marker():
    for marker in FORBIDDEN:
        assert marker in scan_forbidden("prefix " + marker + " suffix")
    assert scan_forbidden("seek(t)") == []


def test_assets_are_small_and_deterministic():
    files = [p for p in ASSETS.rglob("*") if p.is_file()]
    assert len(files) == 4 and all(p.suffix == ".mjs" for p in files)
    assert sum(p.stat().st_size for p in files) <= 40960
    for p in files:
        text = p.read_text(encoding="utf-8")
        assert not scan_forbidden(text)


def test_skill_has_no_binary_assets():
    forbidden = {".mp4", ".mov", ".mp3", ".wav", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".woff", ".woff2", ".ttf", ".otf"}
    assert not [p for p in line_art_files() if p.suffix.lower() in forbidden]


def test_provenance_and_distribution_manifest():
    source = "idea from JDhruv14/line-art-animation @c43d698 (MIT)"
    assert source in (ROOT / "NOTICE").read_text(encoding="utf-8")
    rights = json.loads((ROOT / "skills/video-library/assets/effect-library/distribution-rights.json").read_text(encoding="utf-8"))["files"]
    upstream = json.loads((ROOT / "upstream.json").read_text(encoding="utf-8"))["sources"]["line-art-animation-reference"]
    files = {p.relative_to(ROOT).as_posix() for p in ASSETS.glob("*.mjs")}
    assert set(upstream["local_paths"]) == files
    assert upstream["code_copied"] is False and upstream["assets_copied"] is False
    helper = "skills/video-library/assets/line-art-motion/line-art.mjs"
    assert source in rights[helper]["license"]
    catalog = json.loads((ROOT / "skills/video-library/assets/effect-library/entries.json").read_text(encoding="utf-8"))
    components = {e["asset"]["path"]: e for e in catalog if e.get("id", "").startswith("VE-line-art-")}
    assert set(components) == files - {helper}
    for name, entry in components.items():
        assert entry["rights"] == "owned" and entry["license"]["id"] == "MIT"
        assert entry["asset"]["sha256"] == hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    distribution = json.loads((ROOT / "scripts/effect-distribution-manifest.json").read_text(encoding="utf-8"))
    manifest = distribution["files"]
    assert files <= set(distribution["resources"])
    skill_files = {p.relative_to(ROOT).as_posix() for p in line_art_files()}
    assert skill_files <= set(distribution["resources"])
    for name in files:
        assert manifest[name] == hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def test_routing_eval_cases_are_unrun_and_balanced():
    data = json.loads((EVALS / "cases.json").read_text(encoding="utf-8"))
    assert data["status"] == "not_run"
    assert data["skill_name"] == "video-library"
    assert (LIBRARY / data["reference"]) == REFERENCE
    assert (EVALS / "rubric.md").is_file()
    assert sum(c["should_trigger"] for c in data["cases"]) >= 3
    assert sum(not c["should_trigger"] for c in data["cases"]) >= 3
    assert len({c["id"] for c in data["cases"]}) == len(data["cases"])
    for case in data["cases"]:
        assert set(case) >= {"id", "kind", "prompt", "should_trigger", "expected_behaviors", "quality_criteria", "fixtures"}
        assert case["fixtures"] and case["expected_behaviors"] and case["quality_criteria"]
        assert case["kind"] == ("positive" if case["should_trigger"] else "negative")


def test_routing_description_and_negative_cases():
    """Trước SPR-26 test đọc mô tả skill (Use when / Not for, trỏ 2 skill hiệu ứng kia + thư viện). Sau khi gộp:
    file đích mở bằng dòng «Gộp từ», bản đồ thư viện phân biệt 3 reference hiệu ứng, bảng tình huống trỏ reference."""
    first = REFERENCE.read_text(encoding="utf-8").splitlines()[0]
    assert first == f"Gộp từ skill `{REFERENCE.stem}` (RQ-081)"
    library_map = (LIBRARY / "references/library-map.md").read_text(encoding="utf-8")
    for name in ("line-art-motion.md", "lyric-video-effects.md", "photo-ambient-effects.md"):
        assert f"]({name})" in library_map
    routing = (ROOT / "skills/video-routing/SKILL.md").read_text(encoding="utf-8")
    assert "line-art-motion.md" in routing
    data = json.loads((EVALS / "cases.json").read_text(encoding="utf-8"))
    negatives = " ".join(c["prompt"].lower() for c in data["cases"] if not c["should_trigger"])
    for term in ("lời bài hát", "ảnh tĩnh", "thư viện"):
        assert term in negatives
