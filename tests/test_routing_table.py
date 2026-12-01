"""Lưới cho bảng tình huống của `video-routing` và bố cục skill của RQ-081 (SPR-24 trở đi).

Bốn thứ được canh ở đây, vì cả bốn đều hỏng **im lặng** khi gộp, đổi tên hay thêm skill:

1. **Bảng tình huống phủ đủ cây skill, theo hai chiều.** Skill có trên đĩa mà không có dòng trong
   bảng thì agent không được dẫn tới; tên trong bảng mà không còn trên đĩa thì agent bị dẫn vào ngõ cụt.
2. **Trần kích thước.** Thân `SKILL.md` (bỏ frontmatter, cùng cách đo ST3 của `studio.py check`) của
   skill chính ≤ 8.192 B; skill tự viết khác vượt trần phải nằm trong danh sách nợ và không được to thêm.
3. **Không có `SKILL.md` lồng.** `scripts/skill_counts.py` đếm mọi `SKILL.md` bằng `rglob`, nên một
   reference đặt tên `SKILL.md` làm sai số đếm skill ở tài liệu.
4. **Skill đã gộp đi hẳn, không để lại tên trần.** Tên cũ đọc từ dòng «Gộp từ skill `<cũ>`» ở đầu file
   đích, nên test không phải chép tên cũ (dò tên cũ chính là việc của test).

Định nghĩa skill: thư mục trong `skills/` **có** `SKILL.md` (sau `git mv` có thể còn thư mục chỉ có
`__pycache__`).
"""
import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ROUTING = SKILLS / "video-routing" / "SKILL.md"
BODY_MAX = 8192

# Skill chính và sprint đưa vào (PLAN RQ-081 mục 6). Skill chưa có thì ca của nó bỏ qua, ghi lý do;
# sau SPR-29 không còn ca bỏ qua nào.
CORE_SKILLS = {
    "video-routing": "SPR-24",
    "video-mimic": "SPR-25",
    "video-library": "SPR-26",
    "video-kit": "SPR-29",
}

# Nợ trần (DN12): skill tự viết, chưa là skill chính, thân `SKILL.md` đang vượt 8.192 B.
# Số = byte thân đo bằng `_body_bytes` trên `main` 3552bf7 (30/11/2026); là giới hạn cứng, không được to thêm.
# Trả nợ ở RQ sau; gỡ dòng khi skill bị gộp, đổi tên hay xuống dưới trần.
# PLAN còn ghi `avatar-create` và skill bóc ngược (nay là `video-mimic`, SPR-25) theo cỡ cả file; đo theo thân
# thì hai skill này dưới trần (7.876 B, 7.341 B) nên không vào nợ, chịu trần 8.192 B như mọi skill khác.
SIZE_DEBT = {
    "video-long-to-shorts": 9369,
    "land-plot-map-video": 9212,         # vào kit `real-estate` ở SPR-29
    "real-estate-location-video": 8724,  # vào kit `real-estate` ở SPR-29
    "video-scene-generation": 8597,
    "video-edit": 8236,
}

# File đích của skill đã gộp → sprint gộp. Tên skill cũ đọc từ dòng «Gộp từ skill `<cũ>`» đầu file.
MERGED_INTO = {
    "skills/video-routing/references/storyboard-general.md": "SPR-24",
    "skills/video-routing/references/storyboard-remix.md": "SPR-24",
    "skills/video-mimic/references/video-reference-analysis.md": "SPR-25",
    # skill bóc ngược đổi tên thành `video-mimic`; `SKILL.md` cũ của nó thành reference phương pháp sâu
    "skills/video-mimic/references/video-reverse-engineer.md": "SPR-25",
    "skills/video-library/references/lyric-video-effects.md": "SPR-26",
    "skills/video-library/references/line-art-motion.md": "SPR-26",
    "skills/video-library/references/photo-ambient-effects.md": "SPR-26",
    # kit của `video-kit`: `SKILL.md` cũ của mỗi skill thành reference cấp hai của kit (SPR-29)
    "skills/video-kit/references/vlog/vlog-design.md": "SPR-29",
    "skills/video-kit/references/real-estate/location.md": "SPR-29",
    "skills/video-kit/references/real-estate/land-plot.md": "SPR-29",
    "skills/video-kit/references/real-estate/short-map.md": "SPR-29",
}

# Skill đổi tên: tên mới → (file đích giữ `SKILL.md` cũ, sprint). Tên cũ đọc từ dòng «Gộp từ» của file đích.
RENAMED = {
    "video-mimic": ("skills/video-mimic/references/video-reverse-engineer.md", "SPR-25"),
}
# Skill đổi tên tại chỗ: `SKILL.md` cũ được viết lại, không thành reference nào, nên không có dòng «Gộp từ» để đọc
# tên cũ (STRUCTURE-V4 mục 2). Tên mới → (tên cũ, sprint); tên cũ vào lưới SC4 như skill đã gộp.
RENAMED_IN_PLACE = {
    "video-library": ("video-theme-library", "SPR-26"),
}
MERGED_LINE = re.compile(r"^Gộp từ skill `([a-z0-9-]+)` \(RQ-081\)")

# Nơi dò tên trần của skill đã gộp (SC4). CHANGELOG là lịch sử, được giữ tên cũ.
SCAN_DIRS = ("skills", "video_studio", "scripts", "tests", "docs", "templates", "samples")
SCAN_ROOT_FILES = ("README.md", "README.vi.md", "GUIDE.md", "GUIDE.vi.md", "AGENTS.md", "INSTALL.md",
                   "ECOSYSTEM.md", "NOTICE", "upstream.json", ".env.example", "opcos-runtime.json")
TEXT_SUFFIXES = {".md", ".py", ".json", ".jsonl", ".js", ".mjs", ".cjs", ".html", ".css", ".txt",
                 ".yaml", ".yml", ".toml", ".ps1", ".sh", ""}


def _skill_names():
    return sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md"))


def _distilled():
    data = json.loads((ROOT / "upstream.json").read_text(encoding="utf-8"))
    return set(data["sources"]["hyperframes-skills"]["skills"])


def _body_bytes(path: Path) -> int:
    """Byte của thân `SKILL.md`: bỏ khối frontmatter `---` đầu file (giống ST3 của `studio.py check`)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    return len("\n".join(lines[start:]).encode("utf-8"))


def _routing_table():
    """Các dòng của bảng tình huống: bảng đầu tiên có cột tiêu đề «Skill vào».

    Trả về danh sách dict `{cột: ô}`; báo lỗi rõ khi chưa có bảng.
    """
    lines = ROUTING.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and "Skill vào" in cells:
            header = cells
            rows = []
            for row in lines[i + 2:]:
                if not row.lstrip().startswith("|"):
                    break
                vals = [c.strip() for c in row.strip().strip("|").split("|")]
                rows.append(dict(zip(header, vals)))
            return rows
    pytest.fail("video-routing/SKILL.md chưa có bảng tình huống (bảng có cột «Skill vào»)")


def _tokens(cell: str):
    return re.findall(r"`([^`]+)`", cell or "")


def _table_skills():
    return {t for row in _routing_table() for t in _tokens(row.get("Skill vào"))}


def test_every_skill_listed_in_routing_table():
    """Mọi skill có dòng trong cột «Skill vào». Một dòng `hyperframes` gom 20 skill HyperFrames chủ đề."""
    listed = _table_skills()
    covered = set(listed)
    if "hyperframes" in listed:
        covered |= _distilled()
    missing = [n for n in _skill_names() if n not in covered]
    assert missing == [], f"skill chưa có dòng trong bảng tình huống của video-routing: {missing}"


def test_every_name_in_table_exists():
    names = set(_skill_names())
    ghost = sorted(t for t in _table_skills() if t not in names)
    assert ghost == [], f"bảng tình huống trỏ skill không có trên đĩa: {ghost}"


def test_routing_table_links_resolve():
    """Link markdown trong `video-routing/SKILL.md` trỏ file có thật **trong** thư mục skill (ST6),
    và mỗi tên file `.md` ở cột «Đọc tiếp» có thật trong một skill của cột «Skill vào» cùng dòng."""
    text = ROUTING.read_text(encoding="utf-8")
    folder = ROUTING.parent.resolve()
    bad = []
    for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if "://" in link:
            continue
        target = (ROUTING.parent / link).resolve()
        if folder not in target.parents or not target.is_file():
            bad.append(link)
    assert bad == [], f"link gãy hoặc ra ngoài thư mục skill: {bad}"
    stale = []
    for row in _routing_table():
        homes = [SKILLS / s for s in _tokens(row.get("Skill vào")) if (SKILLS / s).is_dir()]
        for name in _tokens(row.get("Đọc tiếp")):
            if not name.endswith(".md") or "/" in name or "<" in name:
                continue
            if not any(any(h.rglob(name)) for h in homes):
                stale.append(f"{name} ({', '.join(_tokens(row.get('Skill vào')))})")
    assert stale == [], f"«Đọc tiếp» nêu file không có trong skill của dòng: {stale}"


@pytest.mark.parametrize("name", sorted(CORE_SKILLS))
def test_core_skill_size(name):
    path = SKILLS / name / "SKILL.md"
    if not path.is_file():
        pytest.skip(f"skill chính {name} chưa có (đưa vào ở {CORE_SKILLS[name]})")
    size = _body_bytes(path)
    assert size <= BODY_MAX, f"thân {name}/SKILL.md {size} B > {BODY_MAX} B; dời chi tiết xuống references/"


def test_self_authored_size_debt():
    """Skill tự viết chưa là skill chính: thân ≤ 8.192 B, hoặc có tên trong `SIZE_DEBT` và không to thêm."""
    own = [n for n in _skill_names() if n not in _distilled() and n not in CORE_SKILLS]
    over = {}
    for name in own:
        size = _body_bytes(SKILLS / name / "SKILL.md")
        limit = SIZE_DEBT.get(name, BODY_MAX)
        if size > limit:
            over[name] = (size, limit)
    assert over == {}, f"thân SKILL.md vượt trần/nợ (byte, giới hạn): {over}"
    stale = sorted(n for n in SIZE_DEBT if n not in own)
    assert stale == [], f"SIZE_DEBT còn tên không phải skill tự viết đang có (gỡ dòng): {stale}"
    paid = sorted(n for n in SIZE_DEBT if n in own and _body_bytes(SKILLS / n / "SKILL.md") <= BODY_MAX)
    assert paid == [], f"SIZE_DEBT còn tên đã xuống dưới trần (gỡ dòng): {paid}"


def test_no_skill_md_inside_references():
    nested = sorted(str(p.relative_to(ROOT)).replace("\\", "/")
                    for p in SKILLS.rglob("SKILL.md") if p.parent.parent != SKILLS)
    assert nested == [], f"file tên SKILL.md nằm sâu hơn skills/<tên>/ (skill_counts đếm nhầm): {nested}"


def _merged():
    """`[(tên cũ, đường đích, sprint)]`; lỗi rõ khi đích chưa có hoặc thiếu dòng «Gộp từ»."""
    out, problems = [], []
    for rel, sprint in MERGED_INTO.items():
        path = ROOT / rel
        if not path.is_file():
            problems.append(f"{rel}: chưa có ({sprint})")
            continue
        first = next((ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()), "")
        m = MERGED_LINE.match(first)
        if not m:
            problems.append(f"{rel}: dòng đầu không phải «Gộp từ skill `<cũ>` (RQ-081)»")
            continue
        out.append((m.group(1), rel, sprint))
    return out, problems


def test_merged_skills_gone():
    merged, problems = _merged()
    assert problems == [], problems
    alive = [f"{old} → {rel}" for old, rel, _ in merged if not _skill_gone(SKILLS, old)]
    assert alive == [], f"skill đã gộp vẫn còn thư mục skill: {alive}"
    assert len({old for old, _, _ in merged}) == len(merged), "hai file đích ghi cùng một skill cũ"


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


@pytest.mark.parametrize("new", sorted(RENAMED))
def test_renamed_skill_in_place(new):
    """Skill đổi tên: thư mục mới có `SKILL.md` với `name:` = tên mới; tên cũ (dòng «Gộp từ») hết là skill."""
    rel, sprint = RENAMED[new]
    skill = SKILLS / new / "SKILL.md"
    assert skill.is_file(), f"{new}/SKILL.md chưa có ({sprint})"
    assert _frontmatter(skill).get("name") == new
    merged, problems = _merged()
    olds = [old for old, r, _ in merged if r == rel]
    assert olds, f"{rel}: chưa có dòng «Gộp từ skill `<cũ>` (RQ-081)» ({sprint}); {problems}"
    assert _skill_gone(SKILLS, olds[0]), f"skill cũ {olds[0]} vẫn còn (skills/{olds[0]}/SKILL.md)"


@pytest.mark.parametrize("new", sorted(RENAMED_IN_PLACE))
def test_renamed_in_place(new):
    """Skill đổi tên tại chỗ: thư mục mới có `SKILL.md` với `name:` = tên mới; tên cũ hết là skill."""
    old, sprint = RENAMED_IN_PLACE[new]
    skill = SKILLS / new / "SKILL.md"
    assert skill.is_file(), f"{new}/SKILL.md chưa có ({sprint})"
    assert _frontmatter(skill).get("name") == new
    assert _skill_gone(SKILLS, old), f"skill cũ {old} vẫn còn (skills/{old}/SKILL.md)"


def _skill_gone(skills: Path, name: str) -> bool:
    """Skill `name` hết là skill: không còn `skills/<name>/SKILL.md`.

    Theo định nghĩa skill ở đầu file, không xét thư mục: sau `git mv` thư mục cũ có thể còn `__pycache__`
    không theo dõi (gặp trên checkout chính sau SPR-25, SPR-26 TK0).
    """
    return not (skills / name / "SKILL.md").exists()


def test_skill_gone_ignores_leftover_pycache(tmp_path):
    """Hồi quy SPR-26 TK0: thư mục skill cũ chỉ còn `__pycache__` → đã hết là skill; còn `SKILL.md` → chưa."""
    leftover = tmp_path / "old-skill" / "assets" / "__pycache__"
    leftover.mkdir(parents=True)
    (leftover / "tool.cpython-312.pyc").write_bytes(b"pyc")
    assert _skill_gone(tmp_path, "old-skill")
    assert _skill_gone(tmp_path, "never-existed")
    (tmp_path / "old-skill" / "SKILL.md").write_text("---\nname: old-skill\n---\n", encoding="utf-8")
    assert not _skill_gone(tmp_path, "old-skill")


MIMIC = SKILLS / "video-mimic" / "SKILL.md"
MIMIC_METHODS = ("references/video-reference-analysis.md", "references/video-reverse-engineer.md")


def test_mimic_description():
    """SPR-25 TK3: mô tả mở bằng tín hiệu «Mimic a sample video, not copy: » và loại trừ việc cắt short
    (trỏ `video-long-to-shorts`)."""
    assert MIMIC.is_file(), "video-mimic/SKILL.md chưa có (SPR-25)"
    desc = _frontmatter(MIMIC).get("description", "")
    assert desc.startswith("Mimic a sample video, not copy: "), desc[:60]
    assert "video-long-to-shorts" in desc, "mô tả thiếu câu loại trừ trỏ `video-long-to-shorts`"


def test_mimic_methods():
    """`video-mimic/SKILL.md` link 2 reference phương pháp (nhanh, sâu) và có bảng «khi nào dùng phương pháp
    nào»: bảng có cột «Phương pháp» và một cột bắt đầu bằng «Khi nào», mỗi phương pháp một dòng có link."""
    assert MIMIC.is_file(), "video-mimic/SKILL.md chưa có (SPR-25)"
    text = MIMIC.read_text(encoding="utf-8")
    links = set(re.findall(r"\]\(([^)#\s]+)", text))
    missing = [m for m in MIMIC_METHODS if m not in links]
    assert missing == [], f"SKILL.md chưa link reference phương pháp: {missing}"
    for m in MIMIC_METHODS:
        assert (MIMIC.parent / m).is_file(), f"{m} không có"
    lines = text.splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and "Phương pháp" in cells and any(c.startswith("Khi nào") for c in cells):
            body = []
            for row in lines[i + 2:]:
                if not row.lstrip().startswith("|"):
                    break
                body.append(row)
            rowed = [m for m in MIMIC_METHODS if any(f"]({m})" in r for r in body)]
            assert rowed == list(MIMIC_METHODS), f"bảng chọn phương pháp thiếu dòng link: {set(MIMIC_METHODS) - set(rowed)}"
            return
    pytest.fail("video-mimic/SKILL.md chưa có bảng chọn phương pháp (cột «Phương pháp» + «Khi nào …»)")


def _ignored(root: Path):
    """Tập đường tương đối (dạng `/`) bị `.gitignore` bỏ qua dưới `root`; `None` khi không phải repo Git.

    SC4 nói về nội dung repo, nên file bị `.gitignore` bỏ qua (nháp `docs/plans/`, `.tmp/` …, chỉ có ở
    checkout chính) không được làm đỏ test. Bản xuất `git archive` không có `.git` → `None`, lúc đó mọi
    file trên đĩa đều là file của repo.
    """
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True,
                              timeout=60).stdout

    try:
        top = git("rev-parse", "--show-toplevel").decode("utf-8", "surrogateescape").strip()
        if Path(top).resolve() != root.resolve():
            return None  # `root` nằm trong repo khác (vd. bản xuất giải nén dưới một checkout): coi như không có Git
        out = git("ls-files", "-z", "--others", "--ignored", "--exclude-standard")
    except (OSError, subprocess.SubprocessError):
        return None
    return {p for p in out.decode("utf-8", "surrogateescape").split("\0") if p}


def _scan_files(root: Path = ROOT):
    ignored = _ignored(root)

    def keep(p: Path) -> bool:
        return ignored is None or p.relative_to(root).as_posix() not in ignored

    for rel in SCAN_ROOT_FILES:
        if (root / rel).is_file() and keep(root / rel):
            yield root / rel
    for d in SCAN_DIRS:
        for p in (root / d).rglob("*"):
            if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES and "__pycache__" not in p.parts \
                    and "node_modules" not in p.parts and keep(p):
                yield p


def _bare_hits(olds, root: Path = ROOT):
    """`["đường:dòng"]` có tên trần của skill cũ `olds`, bỏ qua dòng «Gộp từ» và chính file test này."""
    # Tên file reference giữ tên cũ (`video-reverse-engineer.md`, thư mục `video-reference-analysis/beat-map.md`) là
    # ngoại lệ của SC4: không bắt khi tên đứng ngay sau `references/`, ngay trước `.md`, hoặc ngay trước
    # `/<một file>.md` khác `SKILL.md`. Thư mục asset giữ tên cũ ở chỗ mới (`video-library/assets/line-art-motion/`,
    # STRUCTURE-V4 mục 2) cũng vậy: không bắt khi tên đứng ngay sau `assets/`. Đường cũ thật (`skills/<cũ>/SKILL.md`,
    # `skills/<cũ>/assets/…`) vẫn bị bắt.
    pat = re.compile(r"(?<![\w-])(?<!references/)(?<!assets/)(" + "|".join(map(re.escape, olds))
                     + r")(?![\w-])(?!\.md)(?!/(?!SKILL\.md)[\w.-]+\.md)")
    hits = []
    for path in _scan_files(root):
        if path.resolve() == Path(__file__).resolve():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for no, line in enumerate(text.splitlines(), 1):
            if pat.search(line) and not MERGED_LINE.match(line):
                hits.append(f"{path.relative_to(root).as_posix()}:{no}")
    return hits


def test_merged_names_have_no_bare_mentions():
    """SC4: tên trần của skill đã gộp hoặc đổi tên không còn ngoài CHANGELOG và chính dòng «Gộp từ»."""
    merged, problems = _merged()
    assert problems == [], problems
    olds = [old for old, _, _ in merged] + [old for old, _ in RENAMED_IN_PLACE.values()]
    if not olds:
        return
    hits = _bare_hits(olds)
    assert hits == [], f"còn tên trần của skill đã gộp: {hits[:40]}"


def test_bare_mention_scan_skips_gitignored_files(tmp_path):
    """Hồi quy SPR-25 TK0: file bị `.gitignore` (nháp `docs/plans/` chỉ có ở checkout chính) không làm đỏ
    SC4; file Git theo dõi, và file mới chưa `git add`, thì vẫn bị bắt (đối chứng dương)."""
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True, timeout=60)

    try:
        git("init", "-q")
    except (OSError, subprocess.SubprocessError):
        pytest.skip("không chạy được git")
    (tmp_path / ".gitignore").write_text("docs/plans/\n", encoding="utf-8")
    (tmp_path / "docs" / "plans").mkdir(parents=True)
    (tmp_path / "docs" / "plans" / "PLAN.md").write_text("dùng old-merged-skill ở đây\n", encoding="utf-8")
    (tmp_path / "docs" / "guide.md").write_text("không có tên cũ\n", encoding="utf-8")
    git("add", ".gitignore", "docs/guide.md")
    assert _bare_hits(["old-merged-skill"], tmp_path) == []
    (tmp_path / "docs" / "tracked.md").write_text("vẫn trỏ old-merged-skill\n", encoding="utf-8")
    git("add", "docs/tracked.md")
    assert _bare_hits(["old-merged-skill"], tmp_path) == ["docs/tracked.md:1"]
    (tmp_path / "docs" / "new.md").write_text("file mới chưa add: old-merged-skill\n", encoding="utf-8")
    assert sorted(_bare_hits(["old-merged-skill"], tmp_path)) == ["docs/new.md:1", "docs/tracked.md:1"]


def test_bare_mention_scan_allows_new_homes_only(tmp_path):
    """SC4 (SPR-26): tên cũ làm tên file/thư mục ở chỗ mới (`references/<cũ>.md`, `references/<cũ>/x.md`,
    `assets/<cũ>/x.js`) không bị bắt; đường cũ (`skills/<cũ>/assets/…`, `skills/<cũ>/SKILL.md`) và tên trần thì bị bắt."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "ok.md").write_text(
        "skills/video-library/assets/old-fx/a.js\n[x](references/old-fx.md)\n[y](old-fx/recipes.md)\n", encoding="utf-8")
    assert _bare_hits(["old-fx"], tmp_path) == []
    (tmp_path / "docs" / "bad.md").write_text(
        "skills/old-fx/assets/a.js\nskills/old-fx/SKILL.md\ndùng skill `old-fx`\n", encoding="utf-8")
    assert _bare_hits(["old-fx"], tmp_path) == ["docs/bad.md:1", "docs/bad.md:2", "docs/bad.md:3"]
