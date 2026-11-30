"""Một nơi ghi tên thư mục skill thư viện (RQ-081 SPR-26 TK1, rủi ro RK1).

Lệnh tìm hiệu ứng, bản phân phối, preview và script Prompt Motion đều mở file trong
`skills/<skill thư viện>/assets/…`. Ghi cứng tên thư mục ở từng chỗ thì lần đổi tên skill sẽ làm gãy
im lặng chỗ nào bị sót. Test này canh hai điều:

1. Code và script (`video_studio/`, `scripts/`) không ghi tên trần của skill thư viện, hay của 3 skill
   hiệu ứng gộp vào nó, ngoài chính `video_studio/_paths.py`.
2. Hằng trong `_paths.py` trỏ đúng file có thật trong repo.
"""
import re
from pathlib import Path

from video_studio import _paths

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "video_studio" / "_paths.py"
SCAN_DIRS = ("video_studio", "scripts")
CODE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".ps1", ".sh"}
# Tên thư mục skill thư viện trước SPR-26 và 3 skill hiệu ứng gộp vào nó ở SPR-26 TK3.
OLD_NAMES = ("video-theme-library", "lyric-video-effects", "line-art-motion", "photo-ambient-effects")


def _names():
    return sorted({_paths.LIBRARY_SKILL, *OLD_NAMES})


def _hits(root: Path, names, home: Path):
    pat = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, names)) + r")(?![\w-])")
    out = []
    for d in SCAN_DIRS:
        for path in sorted((root / d).rglob("*")):
            if not path.is_file() or path.suffix.lower() not in CODE_SUFFIXES or "__pycache__" in path.parts:
                continue
            if path.resolve() == home.resolve():
                continue
            for no, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if pat.search(line):
                    out.append(f"{path.relative_to(root).as_posix()}:{no}")
    return out


def test_no_hardcoded_library_skill_name():
    hits = _hits(ROOT, _names(), HOME)
    assert hits == [], f"ghi cứng tên skill thư viện; dùng hằng của video_studio/_paths.py: {hits}"


def test_scan_catches_hardcoded_name(tmp_path):
    """Đối chứng dương: tên trần trong code bị bắt, kể cả dạng tách phần; hằng ở `_paths.py` thì không."""
    (tmp_path / "video_studio").mkdir()
    (tmp_path / "scripts").mkdir()
    home = tmp_path / "video_studio" / "_paths.py"
    home.write_text('LIBRARY_SKILL = "video-theme-library"\n', encoding="utf-8")
    (tmp_path / "video_studio" / "ok.py").write_text("from ._paths import LIBRARY_SKILL\n", encoding="utf-8")
    assert _hits(tmp_path, OLD_NAMES, home) == []
    (tmp_path / "scripts" / "bad.py").write_text('p = ("skills", "photo-ambient-effects")\n', encoding="utf-8")
    (tmp_path / "video_studio" / "bad.mjs").write_text("const p = 'skills/video-theme-library/x';\n",
                                                        encoding="utf-8")
    assert sorted(_hits(tmp_path, OLD_NAMES, home)) == ["scripts/bad.py:1", "video_studio/bad.mjs:1"]


def test_library_constants_point_to_real_files():
    assert (ROOT / "skills" / _paths.LIBRARY_SKILL / "SKILL.md").is_file()
    assert _paths.EFFECT_LIBRARY_PARTS[:2] == ("skills", _paths.LIBRARY_SKILL)
    assert _paths.PROMPT_MOTION_PARTS[:2] == ("skills", _paths.LIBRARY_SKILL)
    for rel in (_paths.EFFECT_CATALOG, _paths.EFFECT_RIGHTS, _paths.PROMPT_MOTION_INDEX):
        assert (ROOT / rel).is_file(), rel
    ambient = ROOT.joinpath(*_paths.AMBIENT_ASSETS_PARTS)
    from video_studio.templates.effect_preview import PREVIEW_ASSET_HASHES
    for name in PREVIEW_ASSET_HASHES:
        assert (ambient / name).is_file(), ambient / name
