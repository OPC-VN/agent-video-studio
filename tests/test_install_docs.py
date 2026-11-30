"""Tài liệu cài đặt agent-first: một prompt, một nguồn, không lệnh nguy hiểm, không lệnh ma.

`INSTALL.md` ở gốc repo là bản GỐC của prompt copy-dán. README, cặp GUIDE (và trang cài của
website khi có) chỉ chép lại; test này bắt mọi chỗ chép lệch. Nó cũng khoá luật an toàn của
runbook — không tải-rồi-chạy, không đổi chính sách máy — và đối chiếu mọi lệnh, cờ, tên dòng
`doctor` mà runbook nhắc với MÃ thật, vì agent làm theo từng chữ: một lệnh đã đổi tên trong tài
liệu là một bước cài hỏng mà không ai thấy trước.
"""
import html
import re
from pathlib import Path

import pytest

from video_studio import cli

ROOT = Path(__file__).resolve().parent.parent
OFFICIAL_REPO = "https://github.com/OPC-VN/agent-video-studio"
RAW_INSTALL_URL = "https://raw.githubusercontent.com/OPC-VN/agent-video-studio/main/INSTALL.md"
PROMPT_START = {
    "vi": "Hãy cài Agent Video Studio lên máy này",
    "en": "Install Agent Video Studio on this machine",
}
# Nơi chép prompt: file Markdown (khối ```text) hoặc trang web (<pre id="prompt-<lang>">).
COPIES = {
    "vi": ["README.vi.md", "GUIDE.vi.md"],
    "en": ["README.md", "GUIDE.md"],
}
PAGE = "docs/install/index.html"
MAX_PROMPT_LINES = 12
USER_DOCS = ["INSTALL.md", "GUIDE.vi.md", "GUIDE.md", "README.md", "README.vi.md", "AGENTS.md"]
# Tài liệu đọc thêm: cặp GUIDE và mọi `docs/*.md` (glob, nên tài liệu mới tự vào lưới link).
GUIDE_DOCS = ["GUIDE.md", "GUIDE.vi.md"] + sorted(
    p.relative_to(ROOT).as_posix() for p in (ROOT / "docs").glob("*.md"))


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def normalize(text):
    return "\n".join(line.rstrip() for line in text.strip("\n").split("\n"))


def fenced_blocks(markdown, lang=r"[\w-]*"):
    return re.findall(rf"^```{lang}\n(.*?)^```", markdown, flags=re.M | re.S)


def html_pre_blocks(page):
    blocks = {}
    for i, m in enumerate(re.finditer(r"<pre([^>]*)>(.*?)</pre>", page, flags=re.S)):
        ident = re.search(r'id="([^"]+)"', m.group(1))
        blocks[ident.group(1) if ident else f"#{i}"] = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
    return blocks


def prompt_in(rel, lang):
    text = read(rel)
    if rel.endswith(".html"):
        found = html_pre_blocks(text).get(f"prompt-{lang}")
        assert found is not None, f"{rel}: thiếu <pre id=\"prompt-{lang}\">"
        return normalize(found)
    hits = [b for b in fenced_blocks(text) if b.startswith(PROMPT_START[lang])]
    assert len(hits) == 1, f"{rel}: cần đúng 1 khối prompt {lang}, thấy {len(hits)}"
    return normalize(hits[0])


def canonical(lang):
    return prompt_in("INSTALL.md", lang)


def _copies():
    out = [(lang, rel) for lang, rels in COPIES.items() for rel in rels]
    if (ROOT / PAGE).is_file():
        out += [("vi", PAGE), ("en", PAGE)]
    return out


# ── một prompt, một nguồn ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("lang,rel", _copies())
def test_prompt_copies_match_install_md(lang, rel):
    assert prompt_in(rel, lang) == canonical(lang), (
        f"Prompt {lang} trong {rel} lệch bản gốc INSTALL.md — chép lại nguyên văn khối trong INSTALL.md.")


@pytest.mark.parametrize("lang", sorted(PROMPT_START))
def test_prompt_points_to_the_single_official_source(lang):
    prompt = canonical(lang)
    urls = set(re.findall(r"https?://\S+", prompt))
    assert urls == {OFFICIAL_REPO, RAW_INSTALL_URL}, f"prompt chỉ được trỏ repo chính thức: {sorted(urls)}"
    assert (ROOT / RAW_INSTALL_URL.rsplit("/main/", 1)[1]).is_file(), "raw URL phải trỏ file có thật"
    assert len(prompt.splitlines()) <= MAX_PROMPT_LINES, "prompt quá dài để dán vào ô chat hẹp"


@pytest.mark.parametrize("lang", sorted(PROMPT_START))
def test_prompt_names_both_operating_systems(lang):
    prompt = canonical(lang)
    assert "Windows" in prompt and "macOS" in prompt


# ── luật an toàn ───────────────────────────────────────────────────────────────────────

def _command_blocks(rel):
    text = read(rel)
    return list(html_pre_blocks(text).values()) if rel.endswith(".html") else fenced_blocks(text)


@pytest.mark.parametrize("rel", USER_DOCS)
def test_no_download_and_execute(rel):
    bad = [ln.strip() for block in _command_blocks(rel) for ln in block.splitlines()
           if re.search(r"\biex\b|Invoke-Expression|DownloadString|\|\s*(ba)?sh\b", ln, re.I)]
    assert not bad, f"{rel}: lệnh tải-rồi-chạy bị cấm:\n  " + "\n  ".join(bad)


def test_install_md_never_changes_machine_policy():
    text = read("INSTALL.md")
    for bad in ("Set-ExecutionPolicy", "spctl --master-disable", "xattr -d com.apple.quarantine"):
        assert bad not in text, f"INSTALL.md không được đổi chính sách máy: {bad}"


def test_install_md_gives_both_os_their_own_commands():
    """Mỗi bước có lệnh thì có cả khối PowerShell lẫn khối sh — agent trên Mac không được phải
    dịch lệnh Windows trong đầu (và ngược lại)."""
    text = read("INSTALL.md")
    ps, sh = fenced_blocks(text, "powershell"), fenced_blocks(text, "sh")
    assert len(ps) >= 3 and len(sh) >= 3 and abs(len(ps) - len(sh)) <= 1, (len(ps), len(sh))
    assert not any(re.search(r"(?m)^\s*(cmd /c|\S+\.exe\b)", b) for b in sh), "khối macOS có lệnh Windows"


# ── lệnh / cờ / dòng doctor mà runbook nhắc phải có thật ────────────────────────────────

def _mentioned_commands(text):
    # `(?<![\w-])`: "agent-video-studio" (tên repo trong đường dẫn) không phải lệnh.
    # `.\.venv\Scripts\video-studio init` và `.venv/bin/video-studio init` thì có.
    return set(re.findall(r"(?<![\w-])video-studio ([a-z]+)\b", text))


@pytest.mark.parametrize("rel", ["INSTALL.md", "GUIDE.vi.md", "GUIDE.md", "AGENTS.md"])
def test_every_command_the_docs_mention_exists(rel):
    ghost = _mentioned_commands(read(rel)) - set(cli.COMMANDS)
    assert not ghost, f"{rel} nhắc lệnh không có trong video-studio: {sorted(ghost)}"


def test_every_init_flag_in_install_md_exists():
    src = read("video_studio/station.py").split("def init_main(")[1]
    real = set(re.findall(r'ap\.add_argument\("(--[a-z-]+)"', src))
    lines = [ln for ln in read("INSTALL.md").splitlines() if "video-studio init" in ln or "init --" in ln]
    used = set(re.findall(r"(--[a-z][a-z-]+)", "\n".join(lines)))
    assert used and used <= real, f"INSTALL.md dùng cờ init không có: {sorted(used - real)}"


def _doctor_check_names():
    src = read("video_studio/doctor.py")
    return set(re.findall(r'_(?:check|skip|not_checked)\(\s*"([a-z-]+)"', src))


def test_doctor_lines_in_install_md_are_real_checks():
    names = set(re.findall(r"`\[[A-Z_]+\] ([a-z-]+)", read("INSTALL.md")))
    names |= {n for row in re.findall(r"`\[[A-Z_]+\] ([a-z /`-]+)`", read("INSTALL.md"))
              for n in re.split(r"[ /`]+", row) if n}
    assert names, "INSTALL.md phải có bảng đọc dòng doctor"
    ghost = names - _doctor_check_names()
    assert not ghost, f"INSTALL.md giải thích dòng doctor không tồn tại: {sorted(ghost)}"


def test_doctor_labels_in_install_md_are_the_real_labels():
    from video_studio import doctor
    used = set(re.findall(r"`\[([A-Z_]+)\]", read("INSTALL.md")))
    assert used and used <= set(doctor.MARKS.values()), used - set(doctor.MARKS.values())


# ── liên kết ───────────────────────────────────────────────────────────────────────────

# Cặp GUIDE nằm ở cả USER_DOCS lẫn GUIDE_DOCS: giữ thứ tự, bỏ trùng để mỗi file một tham số.
LINKED_DOCS = list(dict.fromkeys(USER_DOCS + GUIDE_DOCS + [".claude/CLAUDE.md", "GEMINI.md", "START-HERE.md"]))


def test_link_check_covers_guides_and_docs():
    """Bắt: lưới link co lại im lặng (glob `docs/*.md` rỗng sau khi dời thư mục, GUIDE rơi khỏi danh sách)."""
    assert {"GUIDE.md", "GUIDE.vi.md", "docs/CONTRACT.md", "docs/WORKSPACE.md"} <= set(LINKED_DOCS)


def _heading_anchors(path):
    """Neo GitHub của mọi tiêu đề Markdown trong `path` (tiêu đề trùng tên không xét hậu tố -1)."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return {_anchor(h) for h in re.findall(r"^#{1,6} .+$", text, flags=re.M)}


@pytest.mark.parametrize("rel", LINKED_DOCS)
def test_relative_links_exist(rel):
    """Bắt: link tương đối trỏ file không có, hoặc trỏ neo `file.md#…` mà tiêu đề đích đã đổi tên
    (từ SPR-21 nhiều link trỏ mục của GUIDE, ví dụ `GUIDE.vi.md#3-cài-tay`)."""
    doc = ROOT / rel
    missing = []
    for target in re.findall(r"\]\(([^)\s]+)\)", read(rel)):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        path, _, frag = target.partition("#")
        dest = doc.parent / path
        if path and not dest.exists():
            missing.append(target)
        elif frag and dest.suffix == ".md" and f"#{frag}" not in _heading_anchors(dest):
            missing.append(target)
    assert not missing, f"{rel}: link tương đối gãy {missing}"


@pytest.mark.parametrize("rel", ["GUIDE.md", "GUIDE.vi.md"])
def test_in_page_anchors_exist(rel):
    """Bắt: neo trong trang (`[mục 3](#3-cài-tay)`) gãy khi tiêu đề GUIDE đổi tên hay đánh số lại."""
    own = _heading_anchors(ROOT / rel)
    broken = [t for t in re.findall(r"\]\((#[^)\s]+)\)", read(rel)) if t not in own]
    assert not broken, f"{rel}: neo trong trang gãy {broken}"


@pytest.mark.parametrize("rel", ["README.md", "README.vi.md", "GUIDE.vi.md", "GUIDE.md", "AGENTS.md"])
def test_entry_docs_point_to_install_md(rel):
    assert "INSTALL.md" in read(rel), f"{rel} chưa trỏ tới INSTALL.md"


@pytest.mark.parametrize("rel", [".claude/CLAUDE.md", "GEMINI.md"])
def test_host_files_only_point_to_agents_md(rel):
    """.claude/CLAUDE.md / GEMINI.md là con trỏ, không phải bản luật thứ hai để trôi."""
    text = read(rel)
    assert "AGENTS.md" in text and len(text.splitlines()) <= 6


def test_start_here_is_only_a_pointer_to_the_guide():
    """START-HERE.md đã gộp vào cặp GUIDE (SPR-21); còn con trỏ một bản phát hành. Bắt: nội dung
    cài mọc lại ở đây rồi trôi khỏi GUIDE. Bản phát hành sau gỡ file này cùng test này."""
    text = read("START-HERE.md")
    assert "GUIDE.vi.md" in text and "GUIDE.md" in text and len(text.splitlines()) <= 6


@pytest.mark.parametrize("rel", ["docs/index.md", "docs/index.vi.md"])
def test_docs_index_pair_lists_every_doc(rel):
    """Cặp trang vào `docs/` (SPR-21). Bắt: thêm tài liệu `docs/*.md` mới mà quên ghi vào trang vào,
    hoặc trang vào mất link sang bản ngôn ngữ kia."""
    text = read(rel)
    other = "index.vi.md" if rel == "docs/index.md" else "index.md"
    assert f"]({other})" in text, f"{rel} chưa trỏ bản ngôn ngữ kia ({other})"
    listed = set(re.findall(r"\]\(([^)#\s]+\.md)\)", text))
    docs = {p.name for p in (ROOT / "docs").glob("*.md")} - {"index.md", "index.vi.md"}
    assert docs <= listed, f"{rel} thiếu tài liệu: {sorted(docs - listed)}"


def test_claude_md_lives_in_dot_claude_and_imports_agents_md():
    """`claude plugin validate --strict` đỏ khi có `CLAUDE.md` ở gốc plugin; `@import` tính đường từ file chứa nó."""
    assert not (ROOT / "CLAUDE.md").exists()
    assert "@../AGENTS.md" in read(".claude/CLAUDE.md").splitlines()


# Trang `hosts/<host>/README.md` cũ đã gộp thành mục «Ứng dụng AI» của cặp GUIDE (SPR-21).
# (host, tiêu đề mục trong GUIDE.vi.md, tiêu đề mục trong GUIDE.md) — neo GitHub sinh từ tiêu đề.
HOST_SECTIONS = [
    ("claude", "### Claude Code", "### Claude Code"),
    ("codex", "### Codex", "### Codex"),
    ("claude-desktop", "### Claude Desktop (tab chat)", "### Claude Desktop (chat tab)"),
    ("antigravity", "### Google Antigravity", "### Google Antigravity"),
]


def _anchor(heading):
    """Neo GitHub của một tiêu đề: chữ thường, bỏ dấu câu (giữ chữ có dấu), khoảng trắng → '-'."""
    text = heading.lstrip("#").strip().lower()
    return "#" + re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


@pytest.mark.parametrize("host,vi,en", HOST_SECTIONS, ids=[h[0] for h in HOST_SECTIONS])
def test_every_host_has_a_guide_section_and_is_listed(host, vi, en):
    """Bắt: một host rơi khỏi mục «Ứng dụng AI», hoặc bảng chọn host trỏ neo không có thật."""
    for rel, heading in (("GUIDE.vi.md", vi), ("GUIDE.md", en)):
        text = read(rel)
        assert heading in text.splitlines(), f"{rel} thiếu mục {heading!r}"
        assert f"]({_anchor(heading)})" in text, f"bảng host của {rel} chưa trỏ {_anchor(heading)}"


# ── trang /install/ của website ────────────────────────────────────────────────────────

def test_install_page_exists_and_is_linked_from_the_home_page():
    assert (ROOT / PAGE).is_file(), "website phải có trang /install/"
    assert 'href="install/"' in read("docs/index.html"), "trang chính phải dẫn sang /install/"


def test_install_page_is_host_neutral_and_honest_about_claude_desktop():
    page = read(PAGE)
    for host in ("Claude Code", "Codex", "Antigravity", "Claude Desktop"):
        assert host in page, f"trang cài thiếu host {host}"
    assert "NOT_CHECKED" in page and "uninstall" in page


def test_install_page_links_only_to_real_repo_files():
    """Pages chỉ phục vụ `docs/`, nên trang trỏ file ở gốc repo qua URL GitHub — file đó phải có."""
    missing = []
    for path in re.findall(r"github\.com/OPC-VN/agent-video-studio/(?:blob|tree)/main/([^\"#]+)",
                           read(PAGE)):
        if not (ROOT / path).exists():
            missing.append(path)
    # Neo tới mục của một file Markdown (SPR-21: «GUIDE.vi.md#3-cài-tay») phải là tiêu đề có thật.
    for path, frag in re.findall(r"github\.com/OPC-VN/agent-video-studio/blob/main/([^\"#]+\.md)#([^\"]+)",
                                 read(PAGE)):
        if (ROOT / path).exists() and f"#{frag}" not in _heading_anchors(ROOT / path):
            missing.append(f"{path}#{frag}")
    assert not missing, f"trang /install/ trỏ file không có: {missing}"
