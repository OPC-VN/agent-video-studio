"""Cổng cho 21 skill HyperFrames đã chưng cất (phẳng ở `skills/<tên>/`) và sổ nguồn `upstream.json`.

Ba thứ được canh ở đây, vì cả ba đều hỏng **im lặng**:

1. **Sổ khớp đĩa.** Thêm một skill mà quên ghi nguồn (hoặc ngược lại) thì `doctor --check-updates`
   sau này so với một danh sách không có thật.
2. **Nghĩa vụ giấy phép.** Apache-2.0 §4(b) đòi file đã sửa phải nói ra là đã sửa; thiếu dòng đó
   thì repo public đang phát hành lại tác phẩm của người khác mà không ghi.
3. **Không chép nhị phân.** Bộ skill upstream mang 142 file font/nhạc/ảnh mà giấy phép từng file
   chưa kiểm được — không một file nào trong số đó được vào repo này.
"""
import json
import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
UPSTREAM = ROOT / "upstream.json"
SOURCE_KEY = "hyperframes-skills"
# Dòng nguồn neo của skill distill — cùng định nghĩa với `doctor.skills_check` (RF7): không dò
# chuỗi con, vì skill tự viết cũng có thể nhắc hay link tới `heygen-com/hyperframes`.
SOURCE_LINE = re.compile(r"^> \*\*Nguồn:\*\* `heygen-com/hyperframes`", re.MULTILINE)


def _sok():
    return json.loads(UPSTREAM.read_text(encoding="utf-8"))["sources"][SOURCE_KEY]


def _names():
    """Skill distill trên đĩa: `skills/<n>/SKILL.md` có dòng nguồn neo `heygen-com/hyperframes`."""
    return sorted(p.parent.name for p in SKILLS.glob("*/SKILL.md")
                  if SOURCE_LINE.search(p.read_text(encoding="utf-8")))


def test_upstream_json_and_tree_agree():
    src = _sok()
    assert sorted(src["skills"]) == _names(), "upstream.json lệch với các skill distill trong skills/"
    assert src["distilled"] == len(_names())
    assert src["upstream_total"] == len(_names()), \
        "distill một tập con thì phải ghi rõ tổng upstream là bao nhiêu"


def test_every_entry_path_is_flat():
    """Skill distill nằm phẳng `skills/<tên>/` như cây upstream, không lồng dưới thư mục nhóm."""
    src = _sok()
    lech = {name: rec["path"] for name, rec in src["skills"].items() if rec["path"] != f"skills/{name}"}
    assert lech == {}, f"path trong upstream.json không phẳng: {lech}"


def test_local_skill_hash_matches_the_file():
    """`local_skill_sha256` ghi trong sổ phải là băm thật của `SKILL.md` đang có trên đĩa.

    Sửa một skill distill mà quên cập nhật băm thì sổ nguồn nói sai, và lần đối chiếu upstream sau
    so với một bản không còn tồn tại (review SPR-22 RF1).
    """
    import hashlib
    lech = {}
    for name, rec in _sok()["skills"].items():
        if "local_skill_sha256" not in rec:
            continue
        real = hashlib.sha256((ROOT / rec["path"] / "SKILL.md").read_bytes()).hexdigest()
        if real != rec["local_skill_sha256"]:
            lech[name] = real
    assert lech == {}, f"local_skill_sha256 lệch băm thật của SKILL.md: {lech}"


def test_source_pins_an_exact_version_not_a_moving_ref():
    src = _sok()
    assert re.fullmatch(r"v\d+\.\d+\.\d+", src["ref"]), src["ref"]
    assert src["license"] == "Apache-2.0"
    assert (ROOT / src["license_file"]).is_file()
    assert src["binaries_copied"] == 0


@pytest.mark.parametrize("name", _names())
def test_every_skill_records_its_source_version_and_hash(name):
    src = _sok()["skills"][name]
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    body = text.partition("\n---\n")[2]
    assert "heygen-com/hyperframes" in body, f"{name}: thiếu tên repo nguồn"
    assert _sok()["ref"].lstrip("v") in body, f"{name}: thiếu phiên bản nguồn"
    assert src["upstream_hash"] in body, f"{name}: thiếu hash manifest của bản gốc"
    assert "Apache-2.0" in body, f"{name}: thiếu giấy phép nguồn"
    # Nghĩa vụ §4(b): nói rõ đây là bản đã sửa, không phải bản sao.
    assert "đã dịch" in body and "biên tập lại" in body, f"{name}: thiếu ghi chú 'đã sửa'"


# ── hash có THẬT không? ─────────────────────────────────────────────────────────────────
#
# Phép kiểm ngay trên đây là TỰ QUY CHIẾU: nó chỉ đòi hash trong `upstream.json` cũng xuất
# hiện trong `SKILL.md` — mà hai file ấy do CÙNG MỘT NGƯỜI viết trong cùng một lượt. Bịa cả
# hai chỗ một con số thì cổng vẫn xanh: nó không bao giờ đỏ được vì lý do "hash sai".
#
# Nên phải có một phép so với NGUỒN THẬT. Nó cần mạng, mà bộ test còn lại cố ý chạy được
# trên máy trần, nên nó nằm sau công tắc `VIDEO_STUDIO_CHECK_UPSTREAM=1` (một job CI riêng
# bật nó). Đã bật thì lỗi mạng là ĐỎ, không phải skip — một cổng không thể đỏ thì lại đúng
# là cái bệnh đang chữa.

CHECK_UPSTREAM = os.environ.get("VIDEO_STUDIO_CHECK_UPSTREAM") == "1"


def _fetch_manifest(url):
    import urllib.request
    with urllib.request.urlopen(url, timeout=30) as r:      # noqa: S310 — https cố định trong sổ
        return json.loads(r.read().decode("utf-8"))


@pytest.mark.skipif(not CHECK_UPSTREAM,
                    reason="cần mạng — bật bằng VIDEO_STUDIO_CHECK_UPSTREAM=1")
def test_every_hash_matches_the_real_upstream_manifest():
    """21 hash + 21 số file phải khớp `skills-manifest.json` của upstream tại đúng `ref`."""
    src = _sok()
    url = src["manifest_url"]
    assert url.startswith("https://raw.githubusercontent.com/"), url
    assert f"/{src['ref']}/" in url, "manifest_url phải trỏ đúng ref đã ghim, không phải nhánh"
    remote = _fetch_manifest(url)["skills"]
    lech = {name: {"repo": (rec["upstream_hash"], rec["upstream_files"]),
                   "upstream": (remote.get(name, {}).get("hash"),
                                remote.get(name, {}).get("files"))}
            for name, rec in src["skills"].items()
            if (remote.get(name, {}).get("hash"), remote.get(name, {}).get("files"))
            != (rec["upstream_hash"], rec["upstream_files"])}
    assert lech == {}, f"hash/số file ghi trong sổ KHÔNG khớp upstream: {lech}"
    assert src["upstream_total"] == len(remote), \
        f"upstream @ {src['ref']} có {len(remote)} skill, sổ ghi {src['upstream_total']}"


def test_no_binary_or_reference_tree_was_copied():
    """Chỉ cho phép các tài nguyên văn bản đã duyệt, không chép cây upstream."""
    allowed = {
        "faceless-explainer/references/explainer-direction.md",
        "media-use/references/sound-design.md",
        "music-to-video/assets/storyboard-multishot.md",
        "music-to-video/assets/storyboard-still.md",
        "music-to-video/assets/write_uslt.py",
        "music-to-video/references/lyric-workflow.md",
    }
    extra = set()
    # Chỉ quét thư mục của skill distill, không quét 19 skill tự viết (RF3).
    for path in (p for name in _names() for p in (SKILLS / name).rglob("*")):
        if not path.is_file() or path.name == "SKILL.md":
            continue
        # Bytecode là sản phẩm tạm của Python, không phải tài nguyên phân phối.
        if path.parent.name == "__pycache__" and path.suffix == ".pyc":
            continue
        extra.add(path.relative_to(SKILLS).as_posix())
    assert extra == allowed, f"tài nguyên ngoài danh sách hoặc bị thiếu: {sorted(extra ^ allowed)}"
    for name in allowed:
        contents = (SKILLS / name).read_text(encoding="utf-8")
        assert "\x00" not in contents, f"tài nguyên không phải văn bản: {name}"


def test_license_apache_is_the_real_text():
    text = (ROOT / "LICENSE-APACHE").read_text(encoding="utf-8")
    assert "Apache License" in text and "Version 2.0, January 2004" in text
    assert "END OF TERMS AND CONDITIONS" in text
    assert len(text) > 9000, "bản Apache-2.0 đầy đủ dài hơn thế — đừng để bản rút gọn"


def test_notice_covers_every_distilled_source():
    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    for must in ("Apache-2.0", "LICENSE-APACHE", "heygen-com/hyperframes",
                 "notedit/vtake-skills", "leeoxiang", "browser-use/video-use"):
        assert must in notice, f"NOTICE thiếu: {must}"


def _fake_repo(tmp_path, monkeypatch, real, names, own=()):
    """Repo giả phẳng: mỗi skill distill có dòng nguồn neo; skill tự viết `own` chỉ link upstream."""
    from video_studio import doctor
    fake_repo = tmp_path / "repo"
    for n in names:
        d = fake_repo / "skills" / n
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(
            f"---\nname: {n}\n---\n\n> **Nguồn:** `heygen-com/hyperframes` · `skills/{n}/SKILL.md`\n",
            encoding="utf-8")
    for n in own:
        d = fake_repo / "skills" / n
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(
            f"---\nname: {n}\n---\n\nXem [upstream](https://github.com/heygen-com/hyperframes).\n"
            "> Nguồn ý tưởng: `heygen-com/hyperframes`.\n", encoding="utf-8")
    (fake_repo / "upstream.json").write_text(json.dumps(real), encoding="utf-8")
    monkeypatch.setattr(doctor._env, "package_repo", lambda: str(fake_repo))
    return fake_repo


def test_doctor_sees_the_drift(tmp_path, monkeypatch):
    """Đột biến: một skill bỏ khỏi sổ và một mục sổ không có trên đĩa thì `doctor` phải kêu đúng tên."""
    from video_studio import doctor
    assert doctor.skills_check()["level"] == "ok"

    real = json.loads(UPSTREAM.read_text(encoding="utf-8"))
    listed = real["sources"][SOURCE_KEY]["skills"]
    on_disk = sorted(listed)
    dropped = on_disk[0]
    listed.pop(dropped)
    listed["ghost-skill"] = {"path": "skills/ghost-skill"}
    _fake_repo(tmp_path, monkeypatch, real, on_disk, own=("own-skill",))
    c = doctor.skills_check()
    assert c["level"] == "warn"
    assert "thiếu trên đĩa ['ghost-skill']" in c["detail"], c["detail"]
    assert f"chưa ghi nguồn ['{dropped}']" in c["detail"], c["detail"]


def test_doctor_ignores_own_skill_linking_upstream(tmp_path, monkeypatch):
    """Skill tự viết nhắc/link `heygen-com/hyperframes` không phải skill distill (RF7)."""
    from video_studio import doctor
    real = json.loads(UPSTREAM.read_text(encoding="utf-8"))
    names = sorted(real["sources"][SOURCE_KEY]["skills"])
    _fake_repo(tmp_path, monkeypatch, real, names, own=("own-skill", "video-library"))
    c = doctor.skills_check()
    assert c["level"] == "ok", c
    assert f"{len(names)} skill distill" in c["detail"]


def test_doctor_accepts_skills_written_as_a_name_list(tmp_path, monkeypatch):
    """Sổ sửa tay ghi `skills` là danh sách tên thay vì đối tượng: `doctor` vẫn đối chiếu, không ném."""
    from video_studio import doctor
    real = json.loads(UPSTREAM.read_text(encoding="utf-8"))
    names = sorted(real["sources"][SOURCE_KEY]["skills"])
    real["sources"][SOURCE_KEY]["skills"] = names
    _fake_repo(tmp_path, monkeypatch, real, names)
    c = doctor.skills_check()
    assert c["level"] == "ok" and f"{len(names)} skill distill" in c["detail"], c


def test_doctor_survives_unreadable_skill(tmp_path, monkeypatch):
    """`SKILL.md` không đọc được (byte hỏng) thì `doctor` bỏ qua file đó, không ném lỗi (RF7)."""
    from video_studio import doctor
    real = json.loads(UPSTREAM.read_text(encoding="utf-8"))
    names = sorted(real["sources"][SOURCE_KEY]["skills"])
    fake_repo = _fake_repo(tmp_path, monkeypatch, real, names)
    broken = fake_repo / "skills" / "broken-skill"
    broken.mkdir()
    (broken / "SKILL.md").write_bytes(b"\xff\xfe> **Ngu\xe1")
    c = doctor.skills_check()
    assert c["level"] == "ok", c
    # Bỏ qua ĐÚNG file hỏng, không dừng cả lượt quét: skill distill chưa ghi sổ xếp sau nó vẫn bị bắt.
    late = fake_repo / "skills" / "zz-unlisted"
    late.mkdir()
    (late / "SKILL.md").write_text("---\nname: zz-unlisted\n---\n\n> **Nguồn:** `heygen-com/hyperframes`\n",
                                   encoding="utf-8")
    c = doctor.skills_check()
    assert c["level"] == "warn" and "chưa ghi nguồn ['zz-unlisted']" in c["detail"], c
