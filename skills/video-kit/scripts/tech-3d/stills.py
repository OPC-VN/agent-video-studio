"""Bảng ảnh tĩnh của một project HyperFrames: xem và sửa hình trước khi render cả phim.

    python stills.py PROJECT --out THƯ_MỤC --at 1.5,6,12.4      # đúng các giây này
    python stills.py PROJECT --out THƯ_MỤC --every 3            # cứ 3 giây một ảnh

Ghi `sheet.jpg` (lưới 2 cột) và từng ảnh `still-<giây>.png`. Chạy trên bản chép tạm, không đụng project.
Mã thoát: 0 xong · 1 engine lỗi · 2 gọi sai · 3 thiếu gsap/three (`video-studio libs fetch gsap three --yes`).
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--at", help="các giây, cách nhau bằng dấu phẩy")
    ap.add_argument("--every", type=float, help="khoảng cách giữa hai ảnh, giây")
    a = ap.parse_args(argv)
    page = a.project / "index.html"
    if not page.is_file() or bool(a.at) == bool(a.every):
        print("[lỗi] cần project có index.html và đúng một trong hai: --at hoặc --every", file=sys.stderr)
        return 2
    found = re.search(r'data-composition-id="[^"]+"[^>]*data-duration="([\d.]+)"', page.read_text(encoding="utf-8"))
    dur = float(found[1]) if found else 0
    try:
        times = [float(x) for x in a.at.split(",")] if a.at else [a.every * (i + 0.5) for i in range(int(dur / a.every))]
    except (ValueError, ZeroDivisionError):
        times = []
    if not times or min(times) < 0 or max(times) > dur or len(times) > 60:
        print(f"[lỗi] cần 1–60 mốc trong khoảng 0–{dur} giây", file=sys.stderr)
        return 2
    try:
        import video_studio  # noqa: F401
    except ImportError:
        sys.path.insert(0, str(ROOT))
    from video_studio import runtime_libs
    from video_studio.render import hyperframes_argv, render_env
    with tempfile.TemporaryDirectory(prefix="tech-3d-stills-") as tmp:
        work = Path(tmp) / "project"
        work.mkdir()
        shutil.copyfile(page, work / "index.html")
        shutil.copytree(a.project / "assets", work / "assets", ignore=shutil.ignore_patterns("mix.wav"))
        html = page.read_text(encoding="utf-8")  # ảnh tĩnh không cần tiếng
        (work / "index.html").write_text(re.sub(r"<audio\b.*?</audio>", "", html, flags=re.S), encoding="utf-8")
        try:
            runtime_libs.stage(["gsap", "three"], str(work))
        except Exception as exc:
            print(f"[lỗi] chưa có thư viện: {exc}", file=sys.stderr)
            return 3
        run = subprocess.run(hyperframes_argv("snapshot", "--at", ",".join(f"{t:g}" for t in times)), cwd=work, env=render_env(), capture_output=True)
        log = (run.stdout + run.stderr).decode("utf-8", "replace")
        shots = sorted((p for p in work.rglob("*.png") if "assets" not in p.relative_to(work).parts and re.search(r"frame", p.name)), key=lambda p: p.name)[:len(times)]  # engine tự thêm một khung cuối phim
        if run.returncode or len(shots) != len(times):
            print(f"[lỗi] engine trả mã {run.returncode}, có {len(shots)}/{len(times)} ảnh\n{log[-3000:]}", file=sys.stderr)
            return 1
        if len(shots) > 1 and len({p.read_bytes() for p in shots}) == 1:
            print("[lỗi] mọi ảnh giống hệt nhau: timeline không chạy theo giây được tua", file=sys.stderr)
            return 1
        a.out.mkdir(parents=True, exist_ok=True)
        inputs, chain = [], ""
        for i, (t, shot) in enumerate(zip(sorted(times), shots)):
            shutil.copyfile(shot, a.out / f"still-{t:07.2f}.png")
            inputs += ["-i", str(shot)]
            chain += f"[{i}]scale=960:540[s{i}];"
        n = len(shots)
        if n > 1:
            grid = "|".join(f"{i % 2 * 960}_{i // 2 * 540}" for i in range(n))
            chain += "".join(f"[s{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={grid}:fill=black[v]"
        else:
            chain = "[0]scale=960:540[v]"
        subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", chain, "-map", "[v]", "-frames:v", "1", "-q:v", "3", str(a.out / "sheet.jpg")], check=True)
    for line in log.splitlines():
        if re.search(r"error|warn|✗|⚠", line, re.I):
            print(line, file=sys.stderr)
    print(a.out / "sheet.jpg")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
