"""Kit `animated-film` và ba phim mẫu của nó (RQ-081, SPR-28 TK2–TK4, SC9).

Phần chạy mọi nơi, không cần Node hay trình duyệt: ba composition mẫu ở `video-kit/assets/animated-film/examples/<slug>/` phải
(1) mang đúng slug có trong `style-index.json`, ba slug ở **ba nhóm khác nhau**, trong đó một là 3D (three.js);
(2) là hàm thuần của thời điểm tua: không đồng hồ, không `Math.random`, không `repeat: -1`, đúng một timeline đăng ký
theo `data-composition-id`; (3) không nạp mã từ xa và khai đúng thư viện cấp (`gsap`, thêm `three` cho phim 3D).
Render thật hai lần và so băm khung là việc của bằng chứng sprint (`evidence/render-twice.json`), cùng loại với
`tests/test_render_determinism.py`: cần Node, ffmpeg, GPU, nên không chạy trong pytest thường.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "skills" / "video-kit"
EXAMPLES = KIT / "assets" / "animated-film" / "examples"
INDEX = ROOT / "skills" / "video-library" / "assets" / "film-styles" / "style-index.json"
# Nguồn thời gian và ngẫu nhiên làm khung hình phụ thuộc đồng hồ (cùng bộ mẫu với tests/test_render_determinism.py).
FORBIDDEN = re.compile(r"Math\.random|Date\.now|new Date|performance\.now|requestAnimationFrame|THREE\.Clock|repeat\s*:\s*-1")
SLUGS = {"papercut-red": ["gsap"], "dataviz": ["gsap"], "lowpoly-island": ["gsap", "three"]}


def _index():
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    rows = data["styles"] if isinstance(data, dict) and "styles" in data else data
    return {r["slug"]: r for r in rows}


def _html(slug):
    return (EXAMPLES / slug / "index.html").read_text(encoding="utf-8")


def test_three_examples_cover_three_groups_and_one_is_3d():
    present = sorted(p.name for p in EXAMPLES.iterdir() if (p / "index.html").is_file()) if EXAMPLES.is_dir() else []
    assert present == sorted(SLUGS), f"phim mẫu có {present}, cần {sorted(SLUGS)}"
    idx = _index()
    missing = [s for s in SLUGS if s not in idx]
    assert missing == [], f"slug không có trong style-index.json: {missing}"
    groups = {idx[s]["category_en"] for s in SLUGS}
    assert len(groups) == 3, f"ba phim phải ở ba nhóm khác nhau, được {groups}"
    assert "3D" in idx["lowpoly-island"]["category_en"]
    assert "three" in SLUGS["lowpoly-island"] and "./three.module.js" in _html("lowpoly-island")


@pytest.mark.parametrize("slug", sorted(SLUGS))
def test_example_is_a_pure_function_of_seek_time(slug):
    html = _html(slug)
    code = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    hits = FORBIDDEN.findall(code)
    assert hits == [], f"{slug}: nguồn thời gian hoặc ngẫu nhiên không tất định: {hits}"
    assert 'data-composition-id="film"' in html and 'window.__timelines["film"]' in html
    assert html.count("gsap.timeline(") == 1, "đúng một timeline cho mỗi composition"
    assert "paused: true" in html
    assert re.search(r'data-start="0"[^>]*data-duration="2[0-9]"|data-duration="2[0-9]"[^>]*data-start="0"', html)
    # `runtime_libs.assert_no_remote_code` dừng ở cây SVG ngoài tập nó hỗ trợ (cũng là cảnh báo «chưa được hỗ trợ» của engine khi
    # render), nên kiểm tay: không `src`/`href`/`import`/`url()` trỏ ra mạng.
    assert not re.search(r"""(?:src|href)\s*=\s*["']https?:|from\s+["']https?:|import\s+["']https?:|url\(\s*["']?https?:""", code), f"{slug}: nạp mã hoặc tài nguyên từ xa"
    libs = {"gsap"} if 'src="gsap.min.js"' in html else set()
    libs |= {"three"} if 'from "./three.module.js"' in html else set()
    assert libs == set(SLUGS[slug]), f"{slug}: thư viện nạp {sorted(libs)}, cần {SLUGS[slug]}"


@pytest.mark.parametrize("slug", sorted(SLUGS))
def test_example_text_is_vietnamese_html_not_empty_canvas(slug):
    """Nội dung phim lấy từ `samples/news-mini`: chữ tiếng Việt có dấu nằm trong HTML (đo tương phản được)."""
    html = _html(slug)
    assert re.search(r"[ạảãàáâấầẩẫậăắằẳẵặẹẻẽèéêếềểễệịỉĩìíọỏõòóôốồổỗộơớờởỡợụủũùúưứừửữựỳýỷỹỵđ]", html)


def test_kit_doc_lists_each_example_slug():
    doc = (KIT / "references" / "animated-film.md").read_text(encoding="utf-8")
    for slug in SLUGS:
        assert f"`{slug}`" in doc, f"animated-film.md chưa nêu phim mẫu `{slug}`"


def test_forbidden_pattern_catches_clock_and_random():
    """Đối chứng âm: bộ dò thật sự bắt nguồn không tất định (nếu không, ba test trên xanh vô nghĩa)."""
    for bad in ("Math.random()", "Date.now()", "new Date()", "performance.now()", "requestAnimationFrame(f)",
                "new THREE.Clock()", "gsap.to(x,{repeat:-1})", "gsap.to(x,{repeat : -1})"):
        assert FORBIDDEN.search(bad), bad
    assert not FORBIDDEN.search("gsap.to(x,{repeat:2}); const t = proxy.t;")


@pytest.mark.parametrize("slug", sorted(SLUGS))
def test_example_uses_only_vietnamese_and_english(slug):
    """Luật ngôn ngữ của repo: không có ngôn ngữ thứ ba (review SPR-28 RF3: một comment từng có chữ Hán)."""
    assert not re.search(r"[぀-ヿ㐀-鿿가-힯]", _html(slug)), f"{slug}: có chữ CJK"
