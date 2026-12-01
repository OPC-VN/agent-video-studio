"""Mix locally generated Vietnamese speech, original music and event sounds.

Usage: python mix.py JOB SPEECH_DIR OUTPUT_WAV
Requires ffmpeg and ffprobe on PATH. The speech directory contains b1.wav,
b2.wav, etc. An explicit sound cue list may be supplied as job["soundCues"].
"""
import argparse
import json
import math
import random
import re
import subprocess
import tempfile
import wave
from array import array
from pathlib import Path

RATE = 24000
TAU = math.tau


def duration_of(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True, timeout=20,
    )
    return float(result.stdout.strip())


def music_bed(duration, fade_at, path):
    chords = ((55, 82.41, 110, 130.81), (49, 73.42, 98, 123.47),
              (43.65, 65.41, 87.31, 110), (41.20, 61.74, 82.41, 103.83))
    data = array("h")
    for i in range(round(duration * RATE)):
        t = i / RATE
        if t >= fade_at + 1:
            data.append(0)
            continue
        gate = min(1.0, t / .9, max(0.0, fade_at + 1 - t))
        block = int(t / 3.2)
        f = chords[block % len(chords)]
        beat = t % .4
        rhythm = math.exp(-beat * 12)
        pad = sum(math.sin(TAU * freq * t) for freq in f)
        pluck = math.sin(TAU * f[2 + block % 2] * 4 * t) * rhythm
        low = math.sin(TAU * f[0] * t) * (.35 + .65 * rhythm)
        data.append(round(gate * (250 * pad + 280 * pluck + 670 * low)))
    write_wave(path, data)


def sound_effects(duration, cues, path):
    signal = [0.0] * round(duration * RATE)
    rng = random.Random(1729)
    for cue in cues:
        start, kind = cue["at"], cue["kind"]
        span, volume, hz = {
            "boom": (.52, .145, 65), "whoosh": (.68, .060, 270),
            "pop": (.18, .105, 225), "paper": (.19, .040, 525),
            "tick": (.105, .060, 510), "type": (.065, .04, 900),
            "ping": (.40, .085, 740), "cta": (.24, .09, 330),
        }[kind]
        offset = round(start * RATE)
        noise_state = 0.0
        for i in range(round(span * RATE)):
            if not 0 <= offset + i < len(signal):
                continue
            t = i / RATE
            u = t / span
            envelope = math.exp(-u * 4) * min(1.0, t / .009)
            noise_state = (noise_state * .75 + rng.uniform(-1, 1) * .25)
            if kind in {"whoosh", "paper", "type"}:
                value = min(1, u * 6) * noise_state * 2
            else:
                wave_form = TAU * hz * t * (1-.28*u)
                value = .86 * math.sin(wave_form) + .12 * math.sin(2*wave_form)
            signal[offset + i] += volume * envelope * value
    write_wave(path, array("h", (round(max(-1, min(1, v)) * 32760) for v in signal)))


def write_wave(path, samples):
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(samples.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("speech", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    job = json.loads(args.job.read_text(encoding="utf-8"))
    seconds = job["duration"]
    beats = job["beats"]
    files = []
    for beat in beats:
        beat_id = beat["id"]
        if not isinstance(beat_id, str) or not re.fullmatch(r"b[1-9][0-9]*", beat_id):
            parser.error(f"Invalid beat ID: {beat_id!r}. Use b1, b2, etc.")
        if beat["end"] - beat["start"] <= .40:
            parser.error(f"{beat_id}: beat must be longer than 0.40 s.")
        path = args.speech / (beat_id + ".wav")
        if not path.is_file():
            parser.error(f"Missing speech WAV: {path}")
        files.append(path)
    with tempfile.TemporaryDirectory(prefix="short-map-audio-") as temp:
        bed, sfx = (Path(temp) / name for name in ("bed.wav", "sfx.wav"))
        music_bed(seconds, max(0, beats[-1]["start"] - 3), bed)
        sound_effects(seconds, job.get("soundCues", []), sfx)
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n"]
        for path in [*files, bed, sfx]:
            command.extend(["-i", str(path)])
        filters, timing = [], []
        for i, (beat, path) in enumerate(zip(beats, files)):
            actual = duration_of(path)
            if not math.isfinite(actual) or actual <= 0:
                parser.error(f"{beat['id']}: invalid speech duration.")
            max_length = beat["end"] - beat["start"] - .40
            tempo = max(1.0, actual / max_length)
            if tempo > 1.45:
                parser.error(f"{beat['id']}: speech too long ({actual:.2f} s); rerecord this beat")
            delay = round((beat["start"] + .12) * 1000)
            filters.append(
                f"[{i}:a]atempo={tempo:.8f},aformat=sample_rates=48000:channel_layouts=mono,"
                f"volume=1.6,adelay={delay}[v{i}]"
            )
            timing.append({"id": beat["id"], "seconds": round(actual, 3),
                           "tempo": round(tempo, 4), "delay": delay / 1000})
        n = len(beats)
        filters.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=mono[music]")
        filters.append(f"[{n+1}:a]aformat=sample_rates=48000:channel_layouts=mono[sfx]")
        inputs = "".join(f"[v{i}]" for i in range(n)) + "[music][sfx]"
        filters.append(
            f"{inputs}amix=inputs={n+2}:normalize=0,apad,atrim=duration={seconds},"
            "loudnorm=I=-16:LRA=9:TP=-1.2[a]"
        )
        command.extend(["-filter_complex", ";".join(filters), "-map", "[a]", "-ar", "48000",
                        "-ac", "2", "-c:a", "pcm_s16le", str(args.out)])
        subprocess.run(command, check=True, timeout=180)
    print(json.dumps(timing, ensure_ascii=True))


if __name__ == "__main__":
    main()
