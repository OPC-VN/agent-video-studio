"""Trộn lời, nhạc nền và tiếng động tự tổng hợp cho phim tech-3d → `assets/mix.wav`, gắn luôn vào index.html. Không dùng mẫu âm thanh của ai.

    python mix.py PROJECT --voice THƯ_MỤC      # cần numpy và ffmpeg; chạy sau timeline.py
    python mix.py PROJECT                      # không lời: chỉ nhạc và tiếng động

PROJECT/sound.json (không có thì chỉ có nhạc `calm`):
    {"bpm": 100, "music": {"<cảnh>": "calm|curious|bright|tense|vast|none"}, "music_gain": 1.0,
     "cues": [{"at": "l1:kho", "sound": "whoosh", "gain": 0.3, "shift": -0.2, "pan": 0.0, "pitch": 1.0}]}
`at`: số giây · "<câu>" = lúc câu bắt đầu · "<câu>:<từ>" = lúc từ được đọc · "scene:<cảnh>".
Tiếng: whoosh boom blip pop rise click bell glitch alarm. Mã thoát: 0 xong · 1 lỗi công cụ · 2 đầu vào sai.
"""
import argparse
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

try:
    import numpy as np
except ImportError:
    print("[lỗi] mix.py cần numpy: cài vào môi trường Python đang dùng rồi chạy lại", file=sys.stderr)
    raise SystemExit(1)

SR = 48000
TAU = 2 * np.pi
MOODS = {  # hợp âm (nốt trầm + ba nốt), độ sáng Hz, có trống, mật độ nốt
    "calm": ([(50, 57, 62, 66), (47, 59, 62, 66), (43, 59, 62, 67), (45, 57, 61, 64)], 1300, False, 2),
    "curious": ([(50, 57, 62, 65), (41, 57, 60, 65), (46, 58, 62, 65), (48, 55, 60, 64)], 1500, False, 1),
    "bright": ([(41, 57, 60, 65), (48, 55, 60, 64), (50, 57, 62, 65), (46, 58, 62, 65)], 2300, True, 1),
    "tense": ([(50, 57, 62, 65), (46, 58, 62, 65), (43, 58, 62, 67), (45, 57, 60, 64)], 900, True, 2),
    "vast": ([(50, 57, 62, 65), (50, 57, 62, 65), (46, 58, 62, 65), (43, 58, 62, 67)], 750, False, 4),
}


def ramp(seconds):
    return np.arange(int(seconds * SR)) / SR


def band(x, low=None, high=None):
    """Lọc dải bằng FFT, mép mềm: đủ cho tiếng ngắn, khỏi cần scipy."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if high:
        g /= np.sqrt(1 + (f / high) ** 4)
    if low:
        g *= 1 / np.sqrt(1 + (low / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def saw(freq, x, n):
    return sum(np.sin(TAU * freq * h * x) / h for h in range(1, n + 1))


def sounds(rng):
    def whoosh():
        x = ramp(0.9)
        n = rng.normal(size=len(x))
        return (band(n, 300, 1400) + 0.5 * band(n, 1400, 5000) * x / 0.9) * np.sin(np.pi * x / 0.9) ** 2 * 0.6

    def boom():
        x = ramp(1.6)
        return np.sin(TAU * (50 * x + 7 * (1 - np.exp(-x * 18)))) * np.exp(-x * 3.2) + 0.25 * band(rng.normal(size=len(x)), None, 600) * np.exp(-x * 9)

    def blip():
        x = ramp(0.16)
        return (np.sin(TAU * 900 * x) + 0.4 * np.sin(TAU * 1350 * x)) * np.exp(-x * 26)

    def pop():
        x = ramp(0.15)
        return np.sin(TAU * (460 * x + 1840 * x * x)) * np.exp(-x * 26)

    def rise():
        x = ramp(2.2)
        return (np.sin(TAU * (110 * x + 70 * x * x)) * 0.35 + band(rng.normal(size=len(x)), 600, 4000) * 0.3) * (x / 2.2) ** 2.2

    def click():
        x = ramp(0.09)
        return rng.normal(size=len(x)) * np.exp(-x * 120) + np.sin(TAU * 170 * x) * np.exp(-x * 45)

    def bell(note=74):
        x = ramp(2.2)
        f = hz(note)
        return (np.sin(TAU * f * x) + 0.35 * np.sin(TAU * f * 2 * x) + 0.18 * np.sin(TAU * f * 3.01 * x)) * np.exp(-x * 2.6) * np.minimum(1, x * 300)

    def glitch():
        x = ramp(0.3)
        n = len(x) // 900 + 1
        hold = np.repeat(rng.uniform(120, 1500, n), 900)[:len(x)]
        return np.sign(np.sin(TAU * hold * x)) * (np.repeat(rng.random(n) > 0.35, 900)[:len(x)]) * 0.35

    def alarm():
        x = ramp(0.5)
        return np.sin(TAU * np.where(x < 0.25, 587, 466) * x) * np.minimum(1, (0.5 - x) * 30) * 0.6

    return {f.__name__: f for f in (whoosh, boom, blip, pop, rise, click, bell, glitch, alarm)}


def place(bus, t, w, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        w, i = w[-i:], 0
    w = w[:max(0, len(bus) - i)]
    bus[i:i + len(w), 0] += w * gain * np.sqrt((1 - pan) / 2)
    bus[i:i + len(w), 1] += w * gain * np.sqrt((1 + pan) / 2)


def music(bus, tl, moods, bpm, rng, bell):
    beat = 60 / bpm
    starts = sorted((at, name) for name, at in tl["scenes"].items())
    plucks = {}
    for n in range(int((tl["dur"] - 1.5) / beat)):
        t, b = n * beat, n % 8
        scene = [name for at, name in starts if at <= t + 0.1][-1]
        mood = moods.get(scene, "calm")
        if mood == "none":
            continue
        chords, bright, drums, sparse = MOODS[mood]
        chord = chords[n // 8 % 4]
        if b == 0:
            d = 8 * beat + 1.2
            x = ramp(d)
            pad = sum(saw(hz(m) * (1 + q), x, 6) for m in chord[1:] for q in (-0.003, 0.003)) / 6
            place(bus, t, band(pad, None, bright * 0.9) * np.minimum(1, x / 1.2) * np.minimum(1, (d - x) / 1.4), 0.15)
        if b in (0, 4):
            x = ramp(3.8 * beat)
            root = hz(chord[0] - (12 if chord[0] > 44 else 0))
            place(bus, t, (np.sin(TAU * root * x) + 0.3 * np.sin(2 * TAU * root * x)) * np.minimum(1, x * 60) * np.minimum(1, (x[-1] - x) * 12) * np.exp(-x * 0.7), 0.24)
        if (drums and b % 2 == 0) or b == 0:
            x = ramp(0.35)
            place(bus, t, np.sin(TAU * (48 * x + 9 * (1 - np.exp(-x * 32)))) * np.exp(-x * 10), 0.24)
        if drums:
            x = ramp(0.06)
            place(bus, t + beat / 2, band(rng.normal(size=len(x)), 7500) * np.exp(-x * 75), 0.05, 0.25)
        for q in range(0, 4, sparse):
            k = n * 4 + q
            note = chord[(1, 2, 3, 2, 1, 3, 2, 3)[k % 8]] + (12 if k % 16 > 7 else 0)
            if (note, bright) not in plucks:
                x = ramp(0.55)
                plucks[note, bright] = band(saw(hz(note), x, 8) * 0.5 + saw(hz(note) * 1.004, x, 8) * 0.5, None, bright) * np.exp(-x * 7) * np.minimum(1, x * 400)
            place(bus, t + q * beat / 4, plucks[note, bright], 0.075 * (1.25 if q == 0 else 0.8), np.sin(k * 0.7) * 0.6)
        if b == 5:
            place(bus, t, bell(chord[3] + 12), 0.04, rng.uniform(-0.5, 0.5))


def norm(s):
    return re.sub(r"[^\w]", "", s.lower())


def moment(at, tl):
    if isinstance(at, (int, float)):
        return float(at)
    head, _, tail = at.partition(":")
    if head == "scene":
        return tl["scenes"][tail]
    line = tl["lines"][head]
    if not tail:
        return line["t0"]
    hit = [w[1] for w in line["words"] if norm(tail) in norm(w[0])]
    if not hit:
        raise ValueError(f"tiếng động đặt ở {at!r}: câu {head} không có từ đó")
    return hit[0]


def read_timeline(project):
    text = (project / "assets" / "timeline.js").read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype("float64")


def mix(project, voice):
    tl, spec_path = read_timeline(project), project / "sound.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8")) if spec_path.is_file() else {}
    rng = np.random.default_rng(7)  # cố định: chạy lại ra đúng tệp cũ
    kit, n = sounds(rng), int(round(tl["dur"] * SR))
    unknown = [m for m in spec.get("music", {}).values() if m not in (*MOODS, "none")] + [c["sound"] for c in spec.get("cues", []) if c["sound"] not in kit]
    if unknown:
        raise ValueError(f"nhạc hay tiếng lạ: {', '.join(unknown)}")
    speech, tune, fx = np.zeros(n), np.zeros((n, 2)), np.zeros((n, 2))
    if voice:
        for i, line in tl["lines"].items():
            w = pcm(voice / f"{i}.wav")
            loud = np.abs(w) > 0.01
            w = w * (0.09 / max(1e-6, np.sqrt(np.mean(w[loud] ** 2)))) if loud.any() else w  # các câu to bằng nhau
            a = int(line["t0"] * SR)
            speech[a:a + len(w)] += w[:max(0, n - a)]
    music(tune, tl, spec.get("music", {}), float(spec.get("bpm", 100)), rng, kit["bell"])
    for cue in spec.get("cues", []):
        w = kit[cue["sound"]]()
        pitch = float(cue.get("pitch", 1))
        if pitch != 1:
            w = np.interp(np.arange(0, len(w) - 1, pitch), np.arange(len(w)), w)
        place(fx, moment(cue["at"], tl) + float(cue.get("shift", 0)), w, float(cue.get("gain", 0.25)), float(cue.get("pan", 0)))
    step = SR // 100
    env = np.convolve(np.abs(speech)[::step], np.ones(35) / 35, "same")
    duck = 1 - 0.55 * np.clip(np.interp(np.arange(n), np.arange(len(env)) * step, env) / 0.03, 0, 1)  # nhạc nhường lời
    t = np.arange(n) / SR
    fade = np.minimum(1, t / 0.8) * np.minimum(1, (n / SR - t) / 1.5)
    bus = speech[:, None] * 1.25 / np.sqrt(2) + (tune * 0.72 * float(spec.get("music_gain", 1)) * duck[:, None] + fx * 0.8) * fade[:, None]
    raw = project / "mix.raw.wav"
    try:
        with wave.open(str(raw), "wb") as f:
            f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((np.tanh(bus * 1.05) * 32000).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", str(SR), "-c:a", "pcm_s16le", "-bitexact", str(project / "assets" / "mix.wav")], check=True)
    finally:
        raw.unlink(missing_ok=True)
    return tl["dur"]


def attach(page, dur):
    """Gắn (hay cập nhật) thẻ âm thanh ngay dưới dòng gốc. Thẻ thiếu `id` thì engine xuất phim câm mà không báo."""
    html = re.sub(r'\n *<audio id="mix".*?</audio>', "", page.read_text(encoding="utf-8"), flags=re.S)
    tag = f'\n  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{round(dur, 3)}" data-track-index="1"></audio>'
    html, n = re.subn(r'<div[^>]*data-composition-id="film"[^>]*>', lambda m: m[0] + tag, html, count=1)
    if n != 1:
        raise ValueError('index.html không có gốc data-composition-id="film"')
    page.write_text(html, encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--voice", type=Path)
    a = ap.parse_args(argv)
    try:
        dur = mix(a.project, a.voice)
        attach(a.project / "index.html", dur)
    except (ValueError, KeyError, json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"[lỗi] {exc!r}", file=sys.stderr)
        return 2
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"[lỗi] {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"out": "assets/mix.wav", "dur": round(dur, 2)}))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
