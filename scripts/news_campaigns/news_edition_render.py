"""Render a locked edition with the Video Studio HyperFrames adapter."""
from __future__ import annotations

import html
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from importlib import import_module
from pathlib import Path

from news_edition import Invalid, PATTERNS, canonical, file_hash, local_file, locked_inputs
from news_campaign_config import campaign_config, campaign_digest, publication_policy, validate_campaign_brief
from news_edition import mapping, output_file, read_json, sha, write_bytes, write_json
from news_visuals import FIXED_STAGE, REPO_COVER, STORY_GEOMETRIES, repo_cover, story_diagram
from news_choreography import ART_GEOMETRIES, STYLE as CHOREOGRAPHY_STYLE, render_layers, spatial_layout


FRAME = {
    "full": (1920, 1080),
    "short": (1080, 1920),
}

STYLE = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#091223;color:#f1f6ff}
#news{width:100%;height:100%;overflow:hidden;position:relative;background:#091223}
.edition-scene{display:none;position:absolute;inset:0;background:radial-gradient(ellipse at 14% 15%,#182b47,#091223 68%)}
header,footer{position:absolute;left:80px;right:80px;display:flex;justify-content:space-between}
header{top:58px;font-weight:800;font-size:28px}header b,.key{color:var(--ac1)}
footer{bottom:48px;color:#adc0d6;font-size:21px}
:root{--pan:#13243a;--bd:#334962;--mut:#b9c9dc}
.split-story{height:100%;position:relative}
.split-story .split-grid{inset:138px 95px 190px;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.split-story .split-title{margin-bottom:25px}
.split-story .split-image img{object-fit:contain}
.split-gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.split-gallery img:first-child:last-child{grid-column:1/-1}
.split-gallery img{min-width:0}
.split-gallery:has(img:nth-child(3)) img:last-child{grid-column:1/-1;max-height:220px}
.split-story .split-image figcaption{overflow-wrap:anywhere}
.chart-meter{height:9px;border-radius:9px;background:var(--ac1);width:var(--bar);margin-top:8px;transform-origin:left}
.pattern-stat .split-step strong{color:var(--ac1);font-size:calc(var(--split-label)*1.18)}
.pattern-compare .split-steps{grid-template-columns:repeat(2,minmax(0,1fr))}
.pattern-compare .split-step{grid-template-columns:minmax(0,1fr)}
.pattern-compare .split-icon{width:44px}
.split-step:not(:last-child)::after{display:none}
.pattern-flow .split-step:not(:last-child)::after{display:block}
.frame-label{color:var(--ac1);font-size:19px;padding:0 4px 6px}
.no-image .split-grid{grid-template-columns:minmax(0,1fr);max-width:1300px;margin:auto}
.caption{display:none;position:absolute;bottom:98px;left:100px;right:100px;text-align:center;font-size:31px;color:white}
.caption span{background:#080d18e8;padding:8px 16px;border-radius:12px;box-decoration-break:clone}
[data-width="1080"] header,[data-width="1080"] footer{left:58px;right:116px}
[data-width="1080"] header{top:90px}
[data-width="1080"] footer{bottom:126px}
[data-width="1080"] .split-story .split-grid{inset:235px 122px 377px 58px}
[data-width="1080"] .split-story .split-title{font-size:48px}
[data-width="1080"] .split-story .split-grid.stacked{display:flex;flex-direction:column;justify-content:center;align-items:stretch;gap:28px}
[data-width="1080"] .stacked .split-gallery img{max-height:465px;aspect-ratio:1.65}
[data-width="1080"] .stacked .split-gallery:has(img:nth-child(2)) img{max-height:250px}
[data-width="1080"] .caption{bottom:242px;left:62px;right:112px;font-size:35px}
"""

NEWS_STYLE = """
#news{background:#080d17}.edition-scene{background:transparent}
#neural{position:absolute;width:100%;height:100%;object-fit:cover}
.news-header{z-index:4;align-items:center}
.news-mark{width:68px;height:68px;border-radius:50%;vertical-align:middle;margin-right:14px}
.caption span{background:transparent;text-shadow:0 2px 4px #040812;padding:0}
.caption{font-size:45px;font-weight:700}
[data-width="1080"] .caption{font-size:51px}
.caption em{font-style:normal;color:#6aeeff}
.edition-scene .split-image{overflow:hidden}
.photo-slot{position:absolute;inset:0;background:#102032}
.photo-slot img{width:100%;height:100%;object-fit:contain}
.news-fade{position:absolute;inset:0;background:#000;z-index:20;pointer-events:none}
.news-cover{display:flex;position:absolute;inset:18% 10% 22%;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.news-cover strong{font-size:29px;margin-bottom:36px;color:var(--ac1)}
.news-cover h1{font-size:82px;line-height:1.12;margin:0}
.news-cover small{font-size:25px;color:#adc0d6;margin-top:32px}
[data-width="1080"] .news-cover h1{font-size:64px}
.news-stage{grid-column:2;position:relative;min-height:290px;overflow:hidden;background:#142434;border:1px solid #364e61;border-radius:22px}
.news-stage .split-gallery,.news-stage canvas{position:absolute;width:100%;height:100%;inset:0;display:block;object-fit:contain}
.news-stage .split-gallery{background:#132234;padding:24px;z-index:1}
.news-stage .split-gallery img{width:100%;height:100%;object-fit:contain;min-height:0}
[data-width="1080"] .news-stage{height:410px;min-height:410px;grid-column:1}
.diagram-board{min-width:0;display:grid;align-content:center;gap:20px;padding:32px;
  background:linear-gradient(145deg,#142b3d,#101d30)}
.diagram-cell{position:relative;min-width:0;padding:17px 20px;background:#1a354a;border:1px solid #385e76;
  border-radius:13px;line-height:1.2;overflow-wrap:anywhere;font-size:24px}
.diagram-cell small{display:block;font-size:19px;color:#bdd4e3;margin-top:9px}
.diagram-board.compare{grid-template-columns:repeat(2,minmax(0,1fr));align-items:stretch}
.diagram-board.compare .diagram-cell{border-top:4px solid var(--ac1)}
.diagram-board.stat .diagram-cell{background:#132739;border-left:5px solid var(--ac1)}
.diagram-board.demo .diagram-cell{margin-inline-start:8%;border-radius:24px}
.diagram-board.demo .diagram-cell:first-child{margin-inline-start:0}
.diagram-board.bars .diagram-cell{background:#142838}
.diagram-bar{display:block;width:var(--amount);height:9px;margin-top:11px;border-radius:6px;
  background:var(--ac1);transform-origin:left}
.diagram-board.flow .diagram-cell{border-left:4px solid var(--ac1)}
.diagram-ray{position:absolute;display:block;width:5px;height:20px;bottom:-21px;left:50%;background:#477785}
.diagram-ray b{display:block;width:5px;height:8px;background:#acfbff;border-radius:4px}
[data-width="1080"] .diagram-board{height:auto;min-height:305px}
"""


def run(args, *, cwd=None, env=None, timeout=1500):
    try:
        return subprocess.run([str(arg) for arg in args], check=True, cwd=cwd, env=env, timeout=timeout,
                              capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    except subprocess.CalledProcessError as exc:
        raise Invalid(f"{Path(str(args[0])).name} mã {exc.returncode}\n{(exc.stdout + exc.stderr)[-6800:]}") from exc
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Invalid(f"không chạy được {Path(str(args[0])).name} hoặc quá thời hạn") from exc


def media(path, ffprobe="ffprobe"):
    raw = run([ffprobe, "-v", "error", "-protocol_whitelist", "file", "-show_streams", "-show_format", "-of", "json", path], timeout=60)
    return json.loads(raw)


def duration_of(data):
    length = float(data.get("format", {}).get("duration", "nan"))
    if not math.isfinite(length) or not 0.1 < length <= 1800:
        raise Invalid("thời lượng không hợp lệ")
    return length


def make_audio(brief, variant, work, narration, voice_python, voice_profile, ffmpeg, ffprobe, *, kit=False, env=None):
    segments = []
    for scene in brief["scenes"]:
        sid = scene["scene_id"]
        text = scene[f"narration_{variant}"]
        src = work / f"voice-{sid}.wav"
        if narration:
            raw = local_file(narration, f"{variant}/{sid}.wav")
            if raw.stat().st_size > 100_000_000:
                raise Invalid("fixture WAV vượt giới hạn")
            with raw.open("rb") as stream:
                header = stream.read(12)
            if header[:4] != b"RIFF" or header[8:] != b"WAVE":
                raise Invalid("fixture audio phải là RIFF/WAVE cục bộ")
            shutil.copyfile(raw, src)
        else:
            words = work / f"voice-{sid}.txt"
            write_bytes(words, text.encode())
            run([voice_python, "-m", "voice_studio", "speak", "--file", words, "--out", src,
                 "--profile", voice_profile, "--json"], cwd=work)
        info = media(src, ffprobe)
        if not any(stream["codec_type"] == "audio" for stream in info["streams"]):
            raise Invalid(f"{sid} thiếu stream tiếng")
        normalized = work / f"{sid}.wav"
        duration = max(1.35, duration_of(info) + 0.18)
        run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", "-protocol_whitelist", "file", "-i", src, "-af", "apad",
             "-t", f"{duration:.4f}", "-ar", "48000", "-ac", "1", normalized], timeout=60)
        duration = duration_of(media(normalized, ffprobe))
        if kit and narration and (narration / variant / f"{sid}.json").is_file():
            aligned = read_json(local_file(narration, f"{variant}/{sid}.json"))
            if not isinstance(aligned,list) or any(
                not isinstance(word,list) or len(word)!=3 or not isinstance(word[0],str)
                or not all(type(t) in (int,float) and math.isfinite(t) and 0<=t<=duration for t in word[1:])
                for word in aligned
            ):
                raise Invalid("invalid local narration alignment")
            scene={**scene,"_aligned":aligned}
        if kit and not narration:
            align_env = {**env,"HF_HUB_OFFLINE":"1"}
            alignment = run([voice_python, Path(__file__).with_name("align_voice.py"),
                             src, words], cwd=work, env=align_env, timeout=120)
            scene = {**scene,"_aligned":json.loads(alignment)}
        segments.append((scene, text, duration))
    manifest = work / "voice-input.ffconcat"
    write_bytes(manifest, ("ffconcat version 1.0\n" + "".join(f"file '{s['scene_id']}.wav'\n" for s, _, _ in segments)).encode())
    audio = work / "narration.wav"
    run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", "-f", "concat", "-safe", "1", "-i", manifest, "-c", "copy", audio])
    return segments, audio


def caption_chunks(text, width):
    import textwrap

    wrapped = textwrap.wrap(text, width=width, break_long_words=True, break_on_hyphens=False)
    return ["\n".join(wrapped[index:index + 2]) for index in range(0, len(wrapped), 2)] or [""]


def timestamp(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def karaoke(narration, duration, variant, aligned):
    words = narration.split()
    if not aligned:
        aligned = [[word,duration*i/len(words),duration*(i+1)/len(words)]
                   for i,word in enumerate(words)]
    limit = 6 if variant == "short" else 9
    for start in range(0,len(aligned),limit):
        chunk = aligned[start:start+limit]
        if not chunk:
            continue
        beginning = max(0,float(chunk[0][1]))
        end = min(duration,float(aligned[start+limit][1])) if start+limit < len(aligned) else min(duration,float(chunk[-1][2])+.08)
        if end > beginning:
            yield chunk, beginning, end


def diagram(sid, pattern, data, now, duration):
    cells, animations = [], []
    numeric = (pattern == "bars" and all(type(item["value"]) in (int, float) and item["value"] >= 0 for item in data)
               and len({item.get("unit", "") for item in data}) == 1)
    maximum = max((item["value"] for item in data), default=0) if numeric else 0
    for index, item in enumerate(data):
        node = f"{sid}-graphic-{index}"
        start = now + min(.42, duration*.15) + index * min(.22, duration*.07)
        label = html.escape(item["label"])
        number = html.escape(f'{item["value"]} {item.get("unit", "")}'.strip())
        extra = ""
        if maximum:
            percent = 100 * item["value"] / maximum
            extra = f'<b class="diagram-bar" style="--amount:{percent:.2f}%"></b>'
            animations.append(f'm.fromTo("#{node} .diagram-bar",{{scaleX:0}},{{scaleX:1,duration:.38}},{start:.3f});')
        if pattern == "flow" and index < len(data) - 1:
            extra = '<i class="diagram-ray"><b></b></i>'
            motion = max(.1, min(.7, (duration - (start - now)) / 3))
            animations.append(f'm.fromTo("#{node} .diagram-ray b",{{y:0}},'
                              f'{{y:12,repeat:1,duration:{motion:.3f},ease:"none"}},{start:.3f});')
        cells.append(f'<div class="diagram-cell" id="{node}"><strong>{label}</strong><small>{number}</small>{extra}</div>')
        animations.append(f'm.fromTo("#{node}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.24}},{start:.3f});')
    return f'<figure class="news-stage diagram-board {pattern}">{"".join(cells)}</figure>', animations


def composition(brief, manifest, variant, segments, work, edition, image_right, kit=None, profile=None):
    css = image_right.template.split.CSS
    icons = image_right.ICONS

    esc = html.escape
    width, height = FRAME[variant]
    neural, mark, fade, header, motion_script, theme_css = "", "", "", "", "", ""
    profile_root, settings = profile if profile else (None, {})
    fixed_stage = settings.get("story_visuals") is True
    cover = settings.get("cover")
    cover_defaults = {"weekly-digest": "BẢN TIN TUẦN", "repo-hero": "KHO MÃ NỔI BẬT"}
    intro_label = settings.get("intro_label") or cover_defaults.get(cover, "BẢN TIN TRONG NGÀY")
    if brief.get("sample_only") is True and cover != "repo-hero":
        intro_label = "BẢN TIN MẪU"
    has_3d = kit and any(s.get("motion_plan", {}).get("visual_mode")=="motion_3d" for s, _, _ in segments)
    if kit:
        ratio = "16x9" if variant == "full" else "9x16"
        style = read_json(local_file(kit,"theme/news-style.json"))
        background = local_file(kit, style["background"][ratio])
        logo_path = local_file(profile_root, settings["logo"])
        shutil.copyfile(background, work / "neural.mp4")
        from PIL import Image, ImageDraw, ImageOps
        with Image.open(logo_path) as image:
            cropped = ImageOps.fit(image.convert("RGBA"), (512,512), bleed=float(style["logos"]["edge_crop"]))
        mask=Image.new("L",cropped.size)
        ImageDraw.Draw(mask).ellipse((0,0,511,511),fill=255)
        cropped.putalpha(mask)
        cropped.save(work / "mark.png")
        size=int(style["logos"]["size"][variant])
        font_size=int(style["caption"]["size"][variant])
        theme_css=f'#news .news-mark{{width:{size}px;height:{size}px}}#news .caption{{font-size:{font_size}px}}'
        mark = '<img class="news-mark" src="mark.png" alt="">'
        brand = brief["brand"]
        header = (f'<header class="news-header"><div>{mark}{esc(brand["a"])} <b>{esc(brand["b"])}</b></div>'
                  f'<div>{esc(brief["edition"])}</div></header>')
        fade = '<div class="news-fade"></div>'
        if has_3d:
            for filename in ("news-motion.js", "news-spatial-art.js"):
                shutil.copyfile(Path(__file__).with_name(filename), work / filename)
            motion_script = '<script type="module" src="news-motion.js"></script>'
    parts, animations, captions, srt = [], [], [], []
    now = 0.0
    for i, (scene, narration, duration) in enumerate(segments):
        sid = scene["scene_id"]
        info = scene["infographic"]
        pattern = PATTERNS[info["pattern"]]
        data = info["data"]
        maximum = max((abs(d["value"]) for d in data if type(d["value"]) in (int, float)), default=1) or 1
        cards, card_animations = [], []
        for n, item in enumerate(data):
            cid = f"{sid}-item-{n}"
            icon = esc(icons.get(item.get("icon", "chart" if pattern in {"stat", "bars"} else "list"), icons["list"]))
            detail = esc(f'{item["value"]} {item.get("unit", "")}'.strip())
            meter = ""
            if pattern == "bars" and type(item["value"]) in (int, float) and item["value"] >= 0:
                meter = f'<div class="chart-meter" aria-hidden="true" style="--bar:{100 * item["value"] / maximum:.2f}%"></div>'
            cards.append(f'<li id="{cid}" class="split-step"><div class="split-icon" aria-hidden="true">{icon}</div>'
                         f'<div><strong>{esc(item["label"])}</strong><small>{detail}</small>{meter}</div></li>')
            cue = now + duration * info.get("cue_fraction", 0.1)
            if info["motion"] == "reveal by step":
                cue += n * 0.42 * duration / len(data)
            card_animations.append(f'm.set("#{cid}",{{opacity:1}},{cue:.3f});' if info["motion"] == "none" else
                                   f'm.fromTo("#{cid}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.22}},{cue:.3f});')
        pictures, credits = [], []
        for asset in (asset for asset in manifest["assets"] if asset["scene"] == sid):
            target = work / asset["file"]
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(local_file(edition, asset["file"]), target)
            if file_hash(target) != asset["sha256"]:
                raise Invalid("ảnh thay đổi khi tạo bản dựng cục bộ")
            pictures.append(f'<img src="{asset["file"]}" alt="{esc(scene["visual_need"]["required_visual"])}">')
            credits.append(esc(asset["credit"]))
        motion = scene.get("motion_plan", {}) if kit else {}
        role=scene.get("role")
        story_stage = fixed_stage and role not in {"intro", "outro"}
        if story_stage:
            contents = ""
            spatial = ""
            if motion["visual_mode"] == "motion_3d":
                preset = motion["geometry"]
                if preset not in STORY_GEOMETRIES | ART_GEOMETRIES:
                    raise Invalid(f'{sid}: hình 3D chưa có cơ chế cụ thể')
                spatial = f' data-spatial="{preset}" data-time="{now:.4f}" data-length="{duration:.4f}"'
                if preset == "authored-layout":
                    layout = spatial_layout(motion.get("spatial_layout"))
                    spatial += f' data-spatial-plan="{esc(json.dumps(layout), quote=True)}"'
                labels = "".join(f'<span>{esc(label)}</span>' for label in motion["objects"])
                contents = f'<canvas width="700" height="420"></canvas><div class="viz-meta">{labels}</div>'
            elif "choreography" in motion:
                contents, effects = render_layers(motion, sid, now, duration, work)
                animations.append(effects)
            else:
                graphic, effects = story_diagram(motion["diagram"], sid, now, duration, brief["brand"]["accent"])
                graphic_name = f"{sid}-graphic.svg"
                write_bytes(work / graphic_name, graphic.encode())
                contents = f'<img class="news-diagram" id="{sid}-graphic" src="{graphic_name}" alt="">'
                animations.append(effects)
            if pictures:
                gallery = f'{sid}-gallery'
                contents += f'<div class="news-gallery" id="{gallery}">{"".join(pictures)}</div>'
                animations.append(f'm.set("#{gallery}",{{display:"none"}},{now+min(1.6,duration*.43):.3f});')
            figure = f'<figure class="news-visual"{spatial}>{contents}</figure>'
        elif motion.get("visual_mode") == "motion_3d":
            preset = motion.get("geometry", "spatial-flow")
            if preset not in {"spatial-flow","hardware-cutaway","layer-stack"}:
                raise Invalid(f'{sid}: preset 3D không được khai báo')
            figure=(f'<figure class="news-stage" data-spatial="{preset}" data-time="{now:.4f}" '
                    f'data-length="{duration:.4f}"><canvas width="700" height="420"></canvas>'
                    + (f'<div class="split-gallery" id="{sid}-photo">{"".join(pictures)}</div>' if pictures else "")
                    + '</figure>')
            if pictures:
                animations.append(f'm.set("#{sid}-photo",{{display:"none"}},{now+min(1.7,duration*.37):.3f});')
        elif kit and pictures:
            figure = f'<figure class="split-image"><div class="split-gallery">{"".join(pictures)}</div></figure>'
        elif motion.get("visual_mode") == "motion_2d":
            figure, diagram_animations = diagram(sid, pattern, data, now, duration)
            animations.extend(diagram_animations)
        else:
            figure = (f'<figure class="split-image"><div class="frame-label">{esc(info["frame"])}</div>'
                      f'<div class="split-gallery">{"".join(pictures)}</div><figcaption>{" · ".join(credits)}</figcaption></figure>') if pictures else ""
        end = now + duration
        if kit:
            chunks = list(karaoke(narration,duration,variant,scene.get("_aligned")))
            for offset,(words,start_at,stop_at) in enumerate(chunks):
                cid = f"{sid}-cap-{offset}"
                spans = [f'<i style="font-style:normal" id="{cid}-w-{i}">{esc(w)}</i>' for i,(w,_,_) in enumerate(words)]
                captions.append(f'<div class="caption" id="{cid}"><span>{" ".join(spans)}</span></div>')
                animations.append(f'm.set("#{cid}",{{display:"block"}},{now+start_at:.3f});'
                                  f'm.set("#{cid}",{{display:"none"}},{now+stop_at:.3f});')
                for j,(_,ts,_) in enumerate(words):
                    until = min(stop_at,float(words[j+1][1])) if j+1<len(words) else stop_at
                    animations.append(f'm.set("#{cid}-w-{j}",{{color:"#6aeeff"}},{now+float(ts):.3f});'
                                      f'm.set("#{cid}-w-{j}",{{color:"#fff"}},{now+until:.3f});')
                srt.append(f'{len(srt)+1}\n{timestamp(now+start_at)} --> {timestamp(now+stop_at)}\n{" ".join(w for w,_,_ in words)}\n')
        for offset, chunk in enumerate([] if kit else (chunks := caption_chunks(narration, 37 if variant == "short" else 76))):
            cid = f"{sid}-cap-{offset}"
            start_at = now + duration * offset / len(chunks)
            stop_at = now + duration * (offset + 1) / len(chunks)
            captions.append(f'<div class="caption" id="{cid}"><span>{esc(chunk).replace(chr(10), " ")}</span></div>')
            animations.append(f'm.set("#{cid}",{{display:"block"}},{start_at:.3f});'
                              f'm.set("#{cid}",{{display:"none"}},{stop_at:.3f});')
            srt.append(f'{len(srt) + 1}\n{timestamp(start_at)} --> {timestamp(stop_at)}\n{chunk}\n')
        label = "MỞ ĐẦU" if i == 0 else "KẾT" if i + 1 == len(segments) else f"PHẦN {i}"
        brand = brief["brand"]
        animations.append(f'm.set("#{sid}",{{display:"block"}},{now:.4f});m.set("#{sid}",{{display:"none"}},{end:.4f});')
        local_head = "" if kit else f'<header><div>{esc(brand["a"])} <b>{esc(brand["b"])}</b></div><div>{esc(brief["edition"])}</div></header>'
        stage_class = " standard-news-grid" if story_stage else ""
        main=(f'<main class="split-story pattern-{pattern} {"no-image" if not figure else ""}">'
              f'<div class="split-grid{stage_class} {info["layout"][variant]}"><div class="split-copy">'
              f'<div class="split-kicker">{label}</div><h1 class="split-title">{esc(scene["story_point"])}</h1>'
              f'<ol class="split-steps">{"".join(cards)}</ol></div>{figure}</div></main>')
        repo = brief.get("repo")
        if kit and cover == "repo-hero" and role == "intro":
            if not isinstance(repo, dict) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",str(repo.get("full_name",""))):
                raise Invalid("cover Repo thiếu owner/repo có cấu trúc")
            if len(pictures) != 1:
                raise Invalid("cover Repo cần một ảnh repo đã kiểm")
            main, effects = repo_cover(brief, repo, pictures, sid, now, label=intro_label)
            animations.append(effects)
        elif kit and role in {"intro","outro"} and not pictures and not motion:
            title=brief["headline"] if role=="intro" else scene["story_point"]
            short_label=brief.get("publication_label","")
            if not isinstance(short_label,str) or len(short_label)>48 or "/" in short_label:
                short_label=""
            dateline= " · ".join(x for x in (short_label,brief["edition"]) if x)
            main=(f'<main class="news-cover"><strong>{intro_label if role=="intro" else "KẾT LUẬN"}</strong>'
                  f'<h1>{esc(title)}</h1><small>{esc(dateline) if role=="intro" else ""}</small></main>')
        else:
            animations.extend(card_animations)
        footer = brand["site"]
        if cover == "repo-hero" and isinstance(repo,dict):
            footer = "github.com/" + str(repo.get("full_name",""))
        parts.append(f'<div class="edition-scene" id="{sid}">{local_head}{main}'
                     f'<footer><div>{esc(footer)}</div></footer></div>')
        now = end
    if kit:
        neural = f'<video id="neural" src="neural.mp4" muted loop playsinline data-start="0" data-duration="{now:.4f}" data-track-index="0"></video>'
        animations.extend(['m.fromTo(".news-fade",{opacity:1},{opacity:0,duration:.55},0);',
                           f'm.to(".news-fade",{{opacity:1,duration:.85}},{max(.6,now-.85):.3f});'])
    source = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>{esc(brief["headline"])}</title>'
              f'<script src="gsap.min.js"></script><style>:root{{--ac1:{brief["brand"]["accent"]}}}{css}{STYLE}'
              f'{NEWS_STYLE + REPO_COVER if kit else ""}'
              f'{FIXED_STAGE + CHOREOGRAPHY_STYLE if fixed_stage else ""}{theme_css}'
              f'</style></head><body><div id="news" data-composition-id="news" '
              f'data-width="{width}" data-height="{height}" data-start="0" data-duration="{now:.4f}">'
              f'{neural}{"".join(parts)}{"".join(captions)}{header}{fade}</div>'
              f'<script>const m=gsap.timeline({{paused:true}});{"".join(animations)}'
              f'window.__timelines=window.__timelines||{{}};window.__timelines["news"]=m;</script>{motion_script}</body></html>')
    write_bytes(work / "index.html", source.encode())
    write_json(work / "meta.json", {"name": variant})
    return now, "\n".join(srt)


def check_render(path, variant, expected, ffprobe, ffmpeg):
    data = media(path, ffprobe)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), {})
    duration = duration_of(data)
    if (video.get("width"), video.get("height")) != FRAME[variant] or not audio or abs(expected - duration) > 0.5:
        raise Invalid("Full/Short sai độ phân giải, tiếng hoặc thời lượng")
    proc = subprocess.run([str(x) for x in (ffmpeg, "-nostdin", "-hide_banner", "-i", path, "-vn", "-af", "volumedetect",
                                           "-f", "null", "-")], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120, check=True)
    level = re.search(r"max_volume:\s*(-?[\d.]+) dB", proc.stderr)
    if not level or float(level.group(1)) < -50:
        raise Invalid("luồng tiếng im lặng hoặc quá nhỏ")
    return {"width": video["width"], "height": video["height"], "duration": duration, "max_audio_db": float(level.group(1))}


def render(edition, video_python, station, narration=None, voice_python=None, voice_profile=None,
           ffmpeg="ffmpeg", ffprobe="ffprobe", *, video_source=None, kit=None, bed_approval=None,
           campaign=None):
    brief, manifest, lock = locked_inputs(edition)
    profile = None
    profile_sha256 = None
    policy = publication_policy({})
    if kit and campaign is None:
        raise Invalid("a branded kit render needs a local campaign profile")
    if campaign:
        if not kit:
            raise Invalid("a campaign render needs a local kit")
        settings = campaign_config(campaign)
        validate_campaign_brief(brief, settings)
        profile = (campaign.parent, settings)
        profile_sha256 = campaign_digest(campaign, settings)
        policy = publication_policy(settings.get("publish", {}))
    if (edition / "package.json").exists():
        raise Invalid("đã có gói bất biến, dùng thư mục độc lập cho lần dựng khác")
    if not narration and not (voice_python and voice_profile):
        raise Invalid("cần WAV fixture hoặc voice-python và profile được chỉ định rõ")
    if bed_approval and not kit:
        raise Invalid("phải khai kit để sử dụng nhạc nền")
    music = None
    if kit and (narration or bed_approval):
        style=read_json(local_file(kit,"theme/news-style.json"))["review_bgm"]
        music=local_file(kit,style["path"])
        if bed_approval:
            evidence=read_json(bed_approval)
            if (evidence.get("sha256") != file_hash(music) or evidence.get("approved_for_publish") is not True
                    or not isinstance(evidence.get("rights_basis"),str) or not evidence["rights_basis"].strip()):
                raise Invalid("nhạc nền thiếu xác nhận quyền và SHA-256 khớp")
    try:
        image_right = import_module("video_studio.image_right")
    except (ImportError, OSError) as exc:
        dependency = getattr(exc, "name", None) or "video_studio.image_right"
        raise Invalid(f"runtime dựng thiếu hoặc không nạp được {dependency}: {exc}") from exc
    env = os.environ.copy()
    if video_source:
        env["PYTHONPATH"] = str(video_source)
    env["VIDEO_STATION"] = str(station)
    env["HYPERFRAMES_VERSION"] = "0.8.54"
    if narration:
        env["VOICE_STATION"] = str(station / "fixture-voice")
    paths = (station / "runtime-libs" / "gsap" / "3.15.0" / "gsap.min.js")
    if not paths.is_file():
        raise Invalid("thiếu GSAP 3.15.0 ở trạm cô lập")
    run([video_python, "-m", "video_studio", "doctor", "--json"], env=env, timeout=120)
    destination = edition / "review"
    if os.path.lexists(destination):
        raise Invalid("thư mục review đã tồn tại, hãy dùng một lượt dựng độc lập")
    with tempfile.TemporaryDirectory(prefix="news-render-", dir=edition) as temporary:
        reports, artifact_names = build_all(edition, Path(temporary), brief, manifest, narration,
                                            voice_python, voice_profile, video_python, env, ffmpeg, ffprobe, image_right, kit, music, profile)
        staged = Path(temporary)
        for name in artifact_names:
            os.replace(staged / name, output_file(edition, name))
        os.replace(staged / "review", destination)
    write_json(edition / "qa.json", {"state": "READY", "variants": reports, "visual_review": "required_before_approval",
                                     "voice_mode": "fixture_wav" if narration else "voice_studio",
                                     "bgm": "rights-confirmed" if bed_approval else "review-only" if music else "none"})
    package = {"schema_version": 2, "state": "READY", "job": brief["job"], "edition": brief["edition"],
               "input_lock": lock, "head": brief["headline"],
               "artifacts": {name: file_hash(edition / name) for name in (*artifact_names, "qa.json")},
               "campaign_sha256": profile_sha256, **policy}
    write_json(edition / "package.json", package)
    return {"state": "READY", "digest": sha(canonical(package)), "qa": reports}


def build_all(edition, stage, brief, manifest, narration, voice_python, voice_profile, video_python, env,
              ffmpeg, ffprobe, image_right, kit, music, profile):
    reports, artifact_names = {}, []
    (stage / "review").mkdir()
    for variant in FRAME:
        work = stage / "review" / variant
        audio_work = stage / "review" / f"{variant}-audio"
        work.mkdir(exist_ok=True)
        audio_work.mkdir(exist_ok=True)
        segments, audio = make_audio(brief, variant, audio_work, narration, voice_python, voice_profile, ffmpeg, ffprobe,
                                    kit=bool(kit),env=env)
        expected, srt = composition(brief, manifest, variant, segments, work, edition, image_right, kit, profile)
        write_bytes(stage / f"{variant}.srt", srt.encode())
        raw = stage / "review" / "silent"
        raw.mkdir(exist_ok=True)
        libs = ["--lib", "three"] if (work / "news-motion.js").is_file() else []
        render_log = run([video_python, "-m", "video_studio", "render", "--project-dir", work, "--out", raw, *libs, "--json"], env=env)
        write_bytes(stage / "review" / f"{variant}-render.log", render_log.encode())
        final = stage / f"{variant}.mp4"
        bed = ["-map","1:a:0"]
        if music:
            stop=max(0,expected-1.2)
            bed = ["-stream_loop","-1","-i",music,"-filter_complex",
                   f"[2:a]volume=0.10,afade=t=in:d=0.65,afade=t=out:st={stop:.3f}:d=1.2[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                   "-map","[a]"]
        run([ffmpeg, "-nostdin", "-loglevel", "error", "-y", "-i", raw / f"{variant}.mp4", "-i", audio,
             *bed, "-map", "0:v:0", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", "-shortest", final])
        reports[variant] = check_render(final, variant, expected, ffprobe, ffmpeg)
        artifact_names.extend((f"{variant}.mp4", f"{variant}.srt"))
    return reports, artifact_names


def checked_package(root):
    package = mapping(read_json(local_file(root, "package.json")))
    brief, _, lock = locked_inputs(root)
    if (package.get("state") != "READY" or package.get("input_lock") != lock or package.get("job") != brief["job"]
            or package.get("edition") != brief["edition"]):
        raise Invalid("chưa có gói kỹ thuật READY hợp lệ")
    artifacts = mapping(package.get("artifacts"))
    if set(artifacts) != {"full.mp4", "short.mp4", "full.srt", "short.srt", "qa.json"}:
        raise Invalid("thiếu artefact của gói READY")
    for name, expected in artifacts.items():
        if file_hash(local_file(root, name)) != expected:
            raise Invalid("artefact đổi sau khi đóng gói")
    return package, sha(canonical(package))
