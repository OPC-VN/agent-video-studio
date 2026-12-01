"""HyperFrames canvas 2D and three.js compositions render to the same frames twice (RQ-081 SPR-27 TK1, SC6).

The structural tests run everywhere. The render test needs Node, the pinned HyperFrames engine,
ffmpeg and the pinned runtime libs in the station (`video-studio libs fetch gsap three --yes`),
so it only runs with RENDER_DETERMINISM_TEST=1. It renders each fixture twice, decodes five
frames from each video and compares SHA-256 of the raw pixels.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from video_studio import _env, render, runtime_libs

ROOT = Path(__file__).resolve().parents[1]
# conftest isolates HOME and the station per test; the real render needs both back (the engine
# keeps its browser under HOME), so read them once at import time, before any fixture runs.
REAL_ENV = {k: os.environ[k] for k in ("HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "VIDEO_STATION") if k in os.environ}
FIXTURES = ROOT / "tests" / "fixtures" / "render-determinism"
KINDS = {"canvas2d": ["gsap"], "three": ["gsap", "three"]}
FRAME_TIMES = (0.2, 0.6, 1.0, 1.4, 1.8)
# Time sources and randomness that would make a frame depend on the wall clock.
FORBIDDEN = re.compile(r"Math\.random|Date\.now|new Date|performance\.now|requestAnimationFrame|THREE\.Clock|repeat\s*:\s*-1")


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_fixture_is_a_pure_function_of_seek_time(kind):
    html = (FIXTURES / kind / "index.html").read_text(encoding="utf-8")
    assert not FORBIDDEN.findall(re.sub(r"<!--.*?-->", "", html, flags=re.S))
    assert "window.__timelines" in html and "paused: true" in html
    assert 'data-start="0"' in html and 'data-duration="2"' in html
    runtime_libs.assert_no_remote_code(html)
    assert "gsap" in runtime_libs.detect(html)
    assert ("./three.module.js" in html) == ("three" in KINDS[kind])


def test_three_is_pinned_in_the_runtime_lock_and_the_ledger():
    lock = runtime_libs.load_lock()
    package = lock["packages"]["three"]
    entry = json.loads((ROOT / "upstream.json").read_text(encoding="utf-8"))["sources"]["threejs-runtime"]
    assert package["version"] == entry["version"] == "0.187.0"
    assert package["tarball_sha256"] == entry["pinned_sha256"]
    assert package["license"]["id"] == entry["license"] == "MIT"
    assert [m["dest"] for m in lock["libs"]["three"]["members"]] == ["three.module.js", "three.core.js"]
    assert "three" not in lock["libs"]["gsap"]["requires"]


def _frame_hashes(video):
    ffmpeg = _env.ffmpeg_exe()
    out = {}
    for t in FRAME_TIMES:
        raw = subprocess.run([ffmpeg, "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             check=True, capture_output=True, timeout=120).stdout
        assert len(raw) == 1920 * 1080 * 3, f"frame at {t}s has {len(raw)} bytes"
        out[t] = (hashlib.sha256(raw).hexdigest(), len(set(raw[i:i + 3] for i in range(0, len(raw), 3 * 997))))
    return out


def _render(kind, root, tag):
    project = root / f"{kind}-{tag}"
    project.mkdir(parents=True)
    shutil.copy(FIXTURES / kind / "index.html", project / "index.html")
    runtime_libs.stage(KINDS[kind], str(project))
    render.render_project(str(project), "out.mp4", timeout=900, retries=1)
    return project / "out.mp4"


@pytest.mark.skipif(os.environ.get("RENDER_DETERMINISM_TEST") != "1",
                    reason="needs Node, HyperFrames, ffmpeg and the pinned libs; set RENDER_DETERMINISM_TEST=1")
@pytest.mark.parametrize("kind", sorted(KINDS))
def test_two_renders_give_the_same_five_frames(kind, tmp_path, monkeypatch):
    for name, value in REAL_ENV.items():
        monkeypatch.setenv(name, value)
    missing = [s["name"] for s in runtime_libs.status() if s["name"] in KINDS[kind] and s["state"] != "ok"]
    if missing:
        pytest.skip(f"run: video-studio libs fetch {' '.join(missing)} --yes")
    first, second = _frame_hashes(_render(kind, tmp_path, "a")), _frame_hashes(_render(kind, tmp_path, "b"))
    evidence = os.environ.get("RENDER_DETERMINISM_EVIDENCE")
    if evidence:
        with open(evidence, "a", encoding="utf-8") as f:
            for t in FRAME_TIMES:
                f.write(f"{kind} t={t} run1={first[t][0]} run2={second[t][0]} {'SAME' if first[t][0] == second[t][0] else 'DIFF'}\n")
    assert {t: h for t, (h, _) in first.items()} == {t: h for t, (h, _) in second.items()}
    assert len({h for h, _ in first.values()}) == len(FRAME_TIMES), "frames must differ over time (motion)"
    assert all(colours > 8 for _, colours in first.values()), "frame looks blank"
