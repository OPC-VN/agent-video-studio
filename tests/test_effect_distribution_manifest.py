"""Bản kê phân phối phải khớp cây mã. Phép kiểm vài giây, không dựng wheel/sdist."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "effect_distribution_builder_manifest", ROOT / "scripts/build_effect_distribution.py"
)
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)

REFRESH = ("Sinh lại băm (Windows): python scripts/refresh_effect_distribution_hashes.py, "
           "rà scripts/effect-distribution-manifest.candidate.json rồi đưa nó thay "
           "scripts/effect-distribution-manifest.json.")


def test_manifest_hashes_match_source_tree():
    files = json.loads((ROOT / builder.MANIFEST).read_text(encoding="utf-8"))["files"]
    stale = [name for name, expected in files.items()
             if not (ROOT / name).is_file()
             or hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected]
    assert not stale, "Băm trong bản kê lệch với cây mã:\n  " + "\n  ".join(stale) + "\n" + REFRESH


@pytest.mark.skipif(os.name != "nt", reason="builder reads with native Windows filesystem primitives")
def test_manifest_closure_on_source_tree():
    # Bắt cả tệp được trỏ tới mà chưa khai (đường mới phải thêm tay sau khi rà quyền).
    builder._inputs(ROOT)
