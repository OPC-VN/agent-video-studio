"""Kịch bản → mốc thời gian từng từ cho phim tech-3d (`assets/timeline.js`, sửa luôn `data-duration` trong index.html).

    python timeline.py PROJECT                    # chưa có giọng: ước tính theo số ký tự, đủ để dựng bảng ảnh tĩnh
    python timeline.py PROJECT --voice THƯ_MỤC    # có giọng: đọc <id>.wav, đo từng từ bằng Whisper chạy trên máy

PROJECT/script.json:
    {"lines": [{"id": "l1", "scene": "mo", "text": "…", "say": "chữ cho máy đọc, nếu khác", "who": "N", "gap": 0.8}],
     "keep": ["cụm không được cắt đôi ở phụ đề"], "tail": 2.0}
Mã thoát: 0 xong · 1 thiếu công cụ hay lỗi khi đo · 2 kịch bản sai. Câu nghe lệch kịch bản chỉ cảnh báo, người phải nghe lại.
"""
import argparse
import difflib
import json
import math
import re
import subprocess
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RATE = 16000
CHARS_PER_S = 15.0      # tốc độ đọc tiếng Việt ước tính cho bản nháp
LEAD = 0.6              # cảnh mở trước câu đầu của nó chừng này giây
NORM = re.compile(r"[^\w]+")


def norm(s):
    return NORM.sub("", s.lower())


def load_script(project):
    data = json.loads((project / "script.json").read_text(encoding="utf-8"))
    lines, seen, scenes = data.get("lines") or [], set(), []
    if not lines:
        raise ValueError("script.json không có câu nào")
    for line in lines:
        missing = [k for k in ("id", "scene", "text") if not str(line.get(k, "")).strip()]
        if missing:
            raise ValueError(f"câu {line.get('id', '?')}: thiếu {', '.join(missing)}")
        if not re.fullmatch(r"[\w-]+", line["id"]) or line["id"] in seen:
            raise ValueError(f"mã câu sai hoặc trùng: {line['id']!r}")
        seen.add(line["id"])
        if line["scene"] in scenes and scenes[-1] != line["scene"]:
            raise ValueError(f"cảnh {line['scene']!r} bị ngắt quãng: các câu của một cảnh phải liền nhau")
        if line["scene"] not in scenes:
            scenes.append(line["scene"])
    return data


def estimate(text):
    """Mốc từ ước tính: theo số ký tự, cộng nhịp nghỉ ở dấu câu. -> ([giây bắt đầu], thời lượng)"""
    starts, t = [], 0.0
    for tok in text.split():
        starts.append(t)
        t += (len(tok) + 1) / CHARS_PER_S + (0.35 if tok[-1] in ".!?…" else 0.18 if tok[-1] in ",:;" else 0)
    return starts, t


def samples(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    data = array("h", raw)
    if sys.byteorder == "big":
        data.byteswap()
    return data


def envelope(data):
    """Độ to từng khung 1/30 giây, 0..1: dùng để nhép miệng."""
    step = RATE // 30
    out = []
    for i in range(0, len(data) - step, step):
        chunk = data[i:i + step:4]
        out.append(round(min(1.0, math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768 / 0.16), 2))
    return out


def align(text, heard, duration):
    """Gán mốc nghe được cho từng từ của kịch bản; từ không khớp thì nội suy giữa hai từ khớp gần nhất."""
    tokens = text.split()
    at = [None] * len(tokens) + [duration]
    blocks = difflib.SequenceMatcher(None, [norm(x) for x in tokens], [norm(x[0]) for x in heard], autojunk=False)
    for i, j, n in blocks.get_matching_blocks():
        for k in range(n):
            at[i + k] = float(heard[j + k][1])
    if at[0] is None:
        at[0] = 0.0
    i = 0
    while i < len(at):
        if at[i] is None:
            j = next(k for k in range(i, len(at)) if at[k] is not None)
            for k in range(i, j):
                at[k] = at[i - 1] + (at[j] - at[i - 1]) * (k - i + 1) / (j - i + 1)
            i = j
        i += 1
    return at[:-1]


def listen(voice, ids, language):
    """Mốc từ của từng câu, lưu lại ở <id>.words.json; wav mới hơn thì đo lại."""
    model, out = None, {}
    for i in ids:
        wav, saved = voice / f"{i}.wav", voice / f"{i}.words.json"
        if not wav.is_file():
            raise FileNotFoundError(f"thiếu {wav.name} trong thư mục giọng")
        if not saved.is_file() or saved.stat().st_mtime < wav.stat().st_mtime:
            if model is None:
                try:
                    import video_studio  # noqa: F401
                except ImportError:
                    sys.path.insert(0, str(ROOT))
                from video_studio.edit.transcribe import load_model
                model = load_model()
            segments, _ = model.transcribe(str(wav), language=language, word_timestamps=True)
            words = [[w.word.strip(), round(float(w.start), 3), round(float(w.end), 3)] for s in segments for w in s.words or []]
            saved.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
        out[i] = json.loads(saved.read_text(encoding="utf-8"))
    return out


def build(data, voice=None, language="vi"):
    lines, scenes, t = {}, {}, 0.0
    heard = listen(voice, [x["id"] for x in data["lines"]], language) if voice else {}
    for line in data["lines"]:
        first = line["scene"] not in scenes
        t += float(line.get("gap", 1.4 if first else 0.7))
        if first:
            scenes[line["scene"]] = round(max(0.0, t - LEAD), 3) if scenes else 0
        if voice:
            pcm = samples(voice / f"{line['id']}.wav")
            duration, env = len(pcm) / RATE, envelope(pcm)
            starts = align(line["text"], heard[line["id"]], duration)
            said = norm("".join(w[0] for w in heard[line["id"]]))
            match = max(difflib.SequenceMatcher(None, said, norm(line[k])).ratio() for k in ("text", "say") if line.get(k))
            if match < 0.9:
                why = " (máy ghi số bằng chữ số, có thể không phải đọc sai)" if re.search(r"\d", said) and not re.search(r"\d", line["text"]) else ""
                print(f"[cảnh báo] câu {line['id']}: máy nghe khớp {match:.2f}, cần người nghe lại{why}", file=sys.stderr)
        else:
            (starts, duration), env = estimate(line["text"]), []
        lines[line["id"]] = {"who": line.get("who", "N"), "text": " ".join(line["text"].split()), "t0": round(t, 3), "t1": round(t + duration, 3),
                             "words": [[w, round(t + s, 3)] for w, s in zip(line["text"].split(), starts)], "env": env}
        t += duration
    return {"lines": lines, "scenes": scenes, "keep": data.get("keep", []), "dur": math.ceil((t + float(data.get("tail", 2.0))) * 30) / 30}


def write(project, tl):
    body = json.dumps(tl, ensure_ascii=False, separators=(",", ":"))
    (project / "assets" / "timeline.js").write_text(
        "// Sinh bởi scripts/tech-3d/timeline.py từ script.json: sửa kịch bản rồi chạy lại, đừng sửa tay.\nexport const TL = " + body + ";\n",
        encoding="utf-8", newline="\n")
    page = project / "index.html"
    html, n = re.subn(r'(data-composition-id="film"[^>]*?data-duration=")[^"]*', lambda m: f"{m[1]}{round(tl['dur'], 3)}", page.read_text(encoding="utf-8"), count=1)
    if n != 1:
        raise ValueError("index.html không có gốc data-composition-id=\"film\" kèm data-duration")
    page.write_text(html, encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--voice", type=Path, help="thư mục có <id>.wav; bỏ trống = ước tính")
    ap.add_argument("--language", default="vi")
    a = ap.parse_args(argv)
    try:
        tl = build(load_script(a.project), a.voice, a.language)
        write(a.project, tl)
    except (ValueError, KeyError, json.JSONDecodeError, FileNotFoundError) as exc:
        print(f"[lỗi] {exc}", file=sys.stderr)
        return 2
    except (ImportError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"[lỗi] không đo được giọng: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"dur": round(tl["dur"], 2), "scenes": tl["scenes"], "timing": "giọng thật" if a.voice else "ước tính"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
