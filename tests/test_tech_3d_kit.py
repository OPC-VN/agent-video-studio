"""Kit `tech-3d` và ba mức tự do (RQ-084).

Chạy mọi nơi, không cần Node, trình duyệt hay ffmpeg. Render thật hai lượt và so khung là bằng chứng của đợt làm.
"""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "skills" / "video-kit"
STARTER = KIT / "assets" / "tech-3d" / "starter"
JS = ("engine.js", "film.js", "scenes.js", "cast.js")
FORBIDDEN = re.compile(r"Math\.random|Date\.now|new Date|performance\.now|requestAnimationFrame|THREE\.Clock|T\.Clock|repeat\s*:\s*-1")


def _js(name):
    return (STARTER / "assets" / name).read_text(encoding="utf-8")


def _script(name):
    spec = importlib.util.spec_from_file_location("tech_3d_" + name, KIT / "scripts" / "tech-3d" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _timeline():
    text = _js("timeline.js")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


@pytest.mark.parametrize("name", JS)
def test_frames_depend_only_on_seek_time(name):
    code = re.sub(r"//.*", "", _js(name))
    assert FORBIDDEN.findall(code) == []
    assert not re.search(r"""from\s+["']https?:|import\s+["']https?:|url\(\s*["']?https?:""", code)


def test_timeline_is_registered_synchronously():
    """Đăng ký sau `await` làm engine tua mà phim đứng yên: mọi khung giống nhau, không báo lỗi."""
    html = re.sub(r"<!--.*?-->", "", (STARTER / "index.html").read_text(encoding="utf-8"), flags=re.S)
    assert 'data-composition-id="film"' in html and 'window.__timelines["film"] = timeline' in html
    assert "await" not in html and "export function film(" in _js("film.js")
    assert "PCFSoftShadowMap" not in re.sub(r"//.*", "", _js("engine.js"))


def test_new_project_brings_a_real_font_and_refuses_to_overwrite(tmp_path, monkeypatch):
    """Font tự tải của engine thiếu chữ Việt, nên project phải có tệp font; repo không chứa font."""
    new = _script("new_project")
    assert not list(STARTER.rglob("*.ttf")) and 'url("assets/fonts/font.ttf")' in (STARTER / "index.html").read_text(encoding="utf-8")
    font = tmp_path / "f.ttf"
    font.write_bytes(b"font")
    project = tmp_path / "p"
    assert new.main([str(project), "--font", str(font)]) == 0
    assert (project / "assets" / "fonts" / "font.ttf").read_bytes() == b"font" and (project / "assets" / "engine.js").is_file()
    assert "<title>p</title>" in (project / "index.html").read_text(encoding="utf-8")
    assert new.main([str(project), "--font", str(font)]) == 2
    monkeypatch.setattr(new, "fetch", lambda *_: (_ for _ in ()).throw(OSError("mất mạng")))
    assert new.main([str(tmp_path / "q")]) == 1 and not (tmp_path / "q").exists()


def test_mix_attaches_one_audio_tag_with_id(tmp_path):
    pytest.importorskip("numpy")
    mix, page = _script("mix"), tmp_path / "index.html"
    assert "<audio" not in (STARTER / "index.html").read_text(encoding="utf-8"), "bộ kiểm của engine đọc cả thẻ trong chú thích"
    page.write_text((STARTER / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    mix.attach(page, 10.0)
    mix.attach(page, 12.5)
    assert re.findall(r"<audio[^>]*>", page.read_text(encoding="utf-8")) == [
        '<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="12.5" data-track-index="1">']


def test_toolbox_layers_hold_no_story():
    """Tầng 1 không mang chuyện, nhân vật hay lời của phim nào; tầng 1 không phụ thuộc dàn nhân vật tuỳ chọn."""
    core = _js("engine.js") + _js("film.js")
    assert "cast.js" not in core and "scenes.js" not in re.sub(r"//.*", "", core)
    everything = core + "".join(_js(n) for n in JS[2:]) + (KIT / "references" / "tech-3d.md").read_text(encoding="utf-8")
    assert not re.search(r"\bAGI\b|\bASI\b|AI 2027|[A-Z]:\\\\?Users", everything)


def test_shipped_timeline_matches_script_and_page():
    timeline = _script("timeline")
    fresh, shipped = timeline.build(timeline.load_script(STARTER)), _timeline()
    assert fresh == shipped, "script.json đổi mà chưa chạy lại timeline.py"
    page = (STARTER / "index.html").read_text(encoding="utf-8")
    assert f'data-duration="{round(shipped["dur"], 3)}"' in page
    lines = shipped["lines"]
    for line, word in re.findall(r'word\("(\w+)", "([^"]+)"', _js("scenes.js")):
        assert any(word in w[0] for w in lines[line]["words"]), (line, word)


def test_alignment_keeps_order_when_words_are_misheard():
    timeline = _script("timeline")
    at = timeline.align("một hai ba bốn năm", [["một", 0.0], ["hải", 0.4], ["bốn", 1.2], ["năm", 1.6]], 2.0)
    assert at[0] == 0.0 and at[3] == 1.2 and at[4] == 1.6
    assert at == sorted(at) and 0 < at[1] < at[2] < 1.2
    assert timeline.align("lạ hoàn toàn", [], 1.5)[0] == 0.0


@pytest.mark.parametrize("lines, reason", [
    ([], "không có câu"),
    ([{"id": "a", "scene": "x"}], "thiếu text"),
    ([{"id": "a", "scene": "x", "text": "b"}, {"id": "a", "scene": "x", "text": "c"}], "trùng"),
    ([{"id": "a", "scene": "x", "text": "b"}, {"id": "b", "scene": "y", "text": "c"}, {"id": "c", "scene": "x", "text": "d"}], "ngắt quãng"),
])
def test_bad_scripts_are_refused(tmp_path, lines, reason, capsys):
    (tmp_path / "script.json").write_text(json.dumps({"lines": lines}), encoding="utf-8")
    assert _script("timeline").main([str(tmp_path)]) == 2
    assert reason in capsys.readouterr().err


def test_creative_modes_are_reachable_and_keep_the_hard_rules():
    modes = (ROOT / "skills" / "video-routing" / "references" / "creative-modes.md").read_text(encoding="utf-8")
    for name in ("**Theo khuôn**", "**Dựa khuôn** (mặc định)", "**Tự do**"):
        assert name in modes
    fixed = re.search(r"1\. \*\*Giữ cố định:\*\*(.+)", modes)[1]
    for rule in ("nguồn", "quyền", "thương hiệu", "tất định", "duyệt"):
        assert rule in fixed, rule
    for path in ("video-routing/SKILL.md", "video-kit/SKILL.md", "general-video/SKILL.md", "video-routing/references/video-workflow.md",
                 "video-routing/references/storyboard-general.md", "video-routing/references/style-choosing.md"):
        assert "creative-modes.md" in (ROOT / "skills" / path).read_text(encoding="utf-8"), path
