"""Khoá tập mục ở gốc repo — lưới thay cho `check_repo.py` mà CI không chạy.

Chuẩn cấu trúc repo OpcOS v4 quy định gốc repo có gì. `check_repo.py` của OpcOS kiểm việc đó
nhưng chỉ chạy trên máy người duy trì; CI của repo này không có nó. Test này giữ đúng một sự
thật: danh sách tên ở gốc mà Git theo dõi. Thêm, xoá hay đổi tên một mục ở gốc thì test đỏ cho
tới khi `ROOT_ENTRIES` được sửa trong CÙNG commit — tức là mọi thay đổi bố cục gốc đều phải có
chủ đích và hiện ra trong diff, không lọt vào bằng một `git add` vô tình.

Danh sách lấy từ `git ls-files --cached --others --exclude-standard` (giống các cổng phạm vi
repo khác), nên thư mục bị `.gitignore` bỏ qua (`workspaces/`, `runtime/`, `.tmp/`) không tính. Còn file
chưa track mà không bị bỏ qua thì CÓ tính: một file mới ở gốc làm test đỏ ngay, chưa cần `git add`.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Mỗi tên một dòng để diff cho thấy đúng mục nào đổi. Ngoại lệ chuẩn v4 (giữ vì CLI, CI hay
# prompt cài dùng lúc chạy): INSTALL.md, samples/, templates/, upstream.json, GEMINI.md, NOTICE,
# LICENSE-APACHE. hosts/ đã gộp vào GUIDE (SPR-21); START-HERE.md chỉ còn con trỏ một bản phát hành.
ROOT_ENTRIES = {
    ".agents",
    ".claude",
    ".claude-plugin",
    ".codex-plugin",
    ".env.example",
    ".gitattributes",
    ".github",
    ".gitignore",
    "AGENTS.md",
    "CHANGELOG.md",
    "ECOSYSTEM.md",
    "GEMINI.md",
    "GUIDE.md",
    "GUIDE.vi.md",
    "INSTALL.md",
    "LICENSE",
    "LICENSE-APACHE",
    "NOTICE",
    "README.md",
    "README.vi.md",
    "START-HERE.md",
    "docs",
    "locks",
    "opcos-runtime.json",
    "plugin.json",
    "pyproject.toml",
    "samples",
    "scripts",
    "skills",
    "templates",
    "tests",
    "upstream.json",
    "video_studio",
}


def git_root_entries():
    if not (shutil.which("git") and (ROOT / ".git").exists()):
        pytest.skip("repo chưa git init")
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--cached", "--others",
                          "--exclude-standard", "-z"], capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    # File đã xoá trên đĩa nhưng index chưa cập nhật (chưa `git rm`) thì không tính.
    return {p.split("/", 1)[0] for p in out.split("\0") if p and (ROOT / p).exists()}


def test_root_entries_are_exactly_the_declared_set():
    """Bắt: thêm thư mục/file ở gốc ngoài ý muốn, hoặc dời/xoá một mục mà quên sửa danh sách."""
    actual = git_root_entries()
    extra = sorted(actual - ROOT_ENTRIES)
    missing = sorted(ROOT_ENTRIES - actual)
    assert not extra and not missing, (
        f"bố cục gốc lệch ROOT_ENTRIES — thừa {extra}, thiếu {missing}. Có chủ đích thì sửa "
        "ROOT_ENTRIES trong cùng commit.")

