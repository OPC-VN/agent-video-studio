"""Skill chỉ ở MỘT nơi: `skills/<tên>/SKILL.md`, phẳng một cấp, không bản chép cho host.

Plugin Claude/Codex đọc skill qua `"skills": "./skills/"` trong manifest và chỉ quét một cấp:
skill lồng sâu hơn thì người cài plugin không thấy. Bản chép trong `.claude/skills` hay
`.agents/skills` thì làm mỗi skill hiện hai lần khi mở thư mục repo, và lệch nguồn im lặng.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_no_host_adapter_folders():
    assert not (ROOT / ".claude" / "skills").exists(), ".claude/skills là bản chép skill thứ hai"
    assert not (ROOT / ".agents" / "skills").exists(), ".agents/skills là bản chép skill thứ hai"


def test_every_skill_is_one_level_deep():
    nested = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("skills/**/SKILL.md")
              if len(p.relative_to(ROOT).parts) != 3]
    assert nested == [], f"skill lồng sâu hơn skills/<tên>/SKILL.md, plugin không thấy: {nested}"
    assert all(p.relative_to(ROOT).parts[0] == "skills" and p.relative_to(ROOT).parts[2] == "SKILL.md"
               for p in ROOT.glob("skills/**/SKILL.md"))


def test_no_adapter_generator():
    assert not (ROOT / "scripts" / "build_host_adapters.py").exists(), \
        "script sinh adapter là đường tạo bản chép skill thứ hai"
