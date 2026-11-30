"""Mọi link tương đối trong `skills/**/*.md` phải mở được.

Agent mở một reference không thấy file thì dễ tự bịa nội dung — link gãy trong skill hỏng
im lặng, nhất là sau khi dời thư mục (RQ-080: làm phẳng 21 skill HyperFrames).
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")
DOCS = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").rglob("*.md"))


def test_the_net_is_not_empty():
    assert len(DOCS) > 40, "lưới link phải quét cả cây skills/, không phải một tập rỗng"


@pytest.mark.parametrize("rel", DOCS)
def test_relative_links_in_skills_resolve(rel):
    doc = ROOT / rel
    missing = []
    for target, _anchor in LINK.findall(doc.read_text(encoding="utf-8")):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (doc.parent / target).exists():
            missing.append(target)
    assert not missing, f"{rel}: link tương đối gãy {missing}"
