"""Prepare a local HyperFrames composition from a map job and captured assets.

Usage: python build.py JOB MAP_CAPTURE_DIR MIX_WAV GSAP_JS OUTPUT_DIR
Python 3.10+; no third-party modules. OUTPUT_DIR must not exist.
"""
import argparse
import json
import math
import shutil
from pathlib import Path


def assets_dir():
    """Thư mục assets của cách dựng `short-map`: <video-kit>/assets/real-estate/short-map."""
    return Path(__file__).resolve().parents[3] / "assets" / "real-estate" / "short-map"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def composition_data(job, track):
    duration = job["duration"]
    fps = track["fps"]
    for value in (duration, fps, track["width"], track["height"]):
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError("Duration, frame rate and frame dimensions must be positive.")
    expected = round(duration * fps)
    if expected < 1 or len(track["positions"]) != expected:
        raise ValueError(f"Expected {expected} frame positions.")
    if track["frames"] != list(range(expected)):
        raise ValueError("The capture contains missing or out-of-order frames.")

    beats = job["beats"]
    if not beats or beats[0]["start"] != 0 or beats[-1]["end"] != duration:
        raise ValueError("Beats must cover the composition duration.")
    for index, beat in enumerate(beats):
        start = 0 if index == 0 else beats[index - 1]["end"]
        if beat["start"] != start or beat["end"] <= start:
            raise ValueError(f"Noncontiguous or empty beat: {beat['id']}.")

    public_job = {key: job[key] for key in
                  ("duration", "beats", "branding", "hook", "stats", "sources", "cta")}
    if job.get("route"):
        public_job["route"] = {
            key: job["route"][key] for key in ("label", "destinationLabel", "distance")
        }
    return (
        "window.MAP_JOB = " + json.dumps(public_job, ensure_ascii=True)
        + ";\nwindow.MAP_TRACK = " + json.dumps(track, separators=(",", ":")) + ";\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("job", "capture", "mix", "gsap", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    assets = assets_dir()
    paths = {
        "style.css": assets / "style.css",
        "scene.js": assets / "scene.js",
        "map.mp4": args.capture / "map.mp4",
        "mix.wav": args.mix,
        "gsap.min.js": args.gsap,
    }
    try:
        job = read_json(args.job)
        data = composition_data(job, read_json(args.capture / "positions.json"))
        index = (assets / "composition.html").read_text(encoding="utf-8").replace(
            "__DURATION__", str(job["duration"])
        )
        for source in paths.values():
            if not source.is_file():
                raise ValueError(f"Missing local asset: {source}")
        args.out.mkdir(parents=True)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))

    written = []
    try:
        for name, source in paths.items():
            target = args.out / name
            written.append(target)
            shutil.copyfile(source, target)
        for name, text in (("index.html", index), ("data.js", data)):
            target = args.out / name
            written.append(target)
            target.write_text(text, encoding="utf-8")
    except OSError:
        for target in written:
            target.unlink(missing_ok=True)
        args.out.rmdir()
        raise
    print(args.out / "index.html")


if __name__ == "__main__":
    main()
