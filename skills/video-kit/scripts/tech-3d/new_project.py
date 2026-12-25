"""Tạo project phim tech-3d: chép bộ khởi đầu và lấy font chữ có đủ dấu tiếng Việt.

    python new_project.py PROJECT                    # tải Quicksand (125 KB, SIL OFL 1.1) từ kho Google Fonts, bản ghim
    python new_project.py PROJECT --font TỆP.ttf     # dùng tệp font sẵn có, không cần mạng

Vì sao cần tệp font: font engine tự tải lúc render thiếu bộ chữ Việt, chữ «ử», «ấ», «ệ» rơi sang font khác.
Mã thoát: 0 xong · 1 không tải được font · 2 gọi sai (thư mục đích đã có nội dung, tệp font không có).
"""
import argparse
import hashlib
import html
import re
import shutil
import sys
import urllib.request
from pathlib import Path

STARTER = Path(__file__).resolve().parents[2] / "assets" / "tech-3d" / "starter"
BASE = "https://raw.githubusercontent.com/google/fonts/077a77f3f3e46228fd51d5d9bf09e9d4bb73eb0e/ofl/quicksand/"
PINNED = {
    "font.ttf": ("Quicksand%5Bwght%5D.ttf", "39c9b64223561f56aaff6062a6f04063c4fc86809ad6768722c06614d977e1cc"),
    "OFL.txt": ("OFL.txt", "14d28541780d90f6577bb7abcc6f005bf6969614294e75c82abb8758a696ad46"),
}


def fetch(url, sha256):
    with urllib.request.urlopen(url, timeout=60) as reply:
        data = reply.read(2_000_000)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise OSError(f"tệp tải về khác bản đã ghim: {url}")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--font", type=Path, help="tệp .ttf có sẵn, dùng thay Quicksand")
    a = ap.parse_args(argv)
    if a.project.exists() and (not a.project.is_dir() or any(a.project.iterdir())):
        print("[lỗi] thư mục đích đã có nội dung: chọn thư mục mới", file=sys.stderr)
        return 2
    if a.font and not a.font.is_file():
        print("[lỗi] không thấy tệp font", file=sys.stderr)
        return 2
    try:
        files = {"font.ttf": a.font.read_bytes()} if a.font else {name: fetch(BASE + path, sha) for name, (path, sha) in PINNED.items()}
    except OSError as exc:
        print(f"[lỗi] không lấy được font: {exc}. Có tệp .ttf sẵn thì dùng --font", file=sys.stderr)
        return 1
    shutil.copytree(STARTER, a.project, dirs_exist_ok=True)
    fonts = a.project / "assets" / "fonts"
    fonts.mkdir(exist_ok=True)
    for name, data in files.items():
        (fonts / name).write_bytes(data)
    page = a.project / "index.html"
    title = html.escape(a.project.resolve().name)
    page.write_text(re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", page.read_text(encoding="utf-8"), count=1), encoding="utf-8", newline="\n")
    print(a.project)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
