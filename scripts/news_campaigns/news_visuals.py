"""Story diagrams and preserved cover styles for the News compositor."""
from html import escape
import re

from news_edition import Invalid, array, mapping, text


STORY_GEOMETRIES = {"snapshot-files", "commit-catalog", "editor-surfaces"}
DIAGRAM_SIZES = {"flow": 3, "table": 4, "tree": 4, "test-bench": 3, "editor": 3, "decision": 3}

FIXED_STAGE = """
.split-story .split-grid.standard-news-grid {
  grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:52px;align-items:center
}
.standard-news-grid .news-visual {
  margin:0;position:relative;width:100%;height:624px;overflow:hidden;isolation:isolate;
  background:#101f30;border:1px solid #365269;border-radius:22px;box-shadow:0 24px 65px #0007
}
.news-visual>canvas,.news-visual>.news-diagram,.news-visual>.news-gallery {
  position:absolute;inset:12px;width:calc(100% - 24px);height:calc(100% - 24px);object-fit:contain
}
.news-gallery {display:flex;align-items:center;justify-content:center;gap:10px;background:#0c1726}
.news-gallery img {width:100%;min-width:0;height:100%;flex:1;object-fit:contain}
.news-visual .viz-meta {
  position:absolute;inset:auto 20px 24px;display:flex;justify-content:center;gap:18px;text-align:center;
  color:#deedf5;font-size:22px;font-weight:750;pointer-events:none
}
.viz-meta span {border-top:2px solid var(--ac1);padding:7px 4px 0}
[data-width="1080"] .standard-news-grid .viz-meta {font-size:29px;gap:12px;inset:auto 18px 23px}
[data-width="1080"] .split-story .standard-news-grid.stacked {display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:400px 575px;align-content:center;gap:22px}
[data-width="1080"] .standard-news-grid .news-visual {height:575px}
[data-width="1080"] .split-story .standard-news-grid.side-by-side {grid-template-rows:1fr;gap:18px}
[data-width="1080"] .standard-news-grid.side-by-side .news-visual {height:490px}
"""

REPO_COVER = """
.repo-cover {
  position:absolute;inset:138px 88px 170px;display:flex;flex-direction:column;
  justify-content:center;align-items:center;text-align:center;gap:18px
}
.repo-cover::before {content:"";position:absolute;inset:-80px;z-index:-1;pointer-events:none;
  background:radial-gradient(ellipse at 3% 46%,#0aea8920,transparent 34%),
             radial-gradient(ellipse at 94% 95%,#00b9df19,transparent 37%)
}
.repo-orb {width:304px;height:304px;position:relative;margin:0 0 18px;border-radius:50%;
  border:10px solid #0b1725;outline:2px solid #2b6c77;box-shadow:0 0 42px #22c7df45}
.repo-orb img {display:block;width:100%;height:100%;border-radius:50%;object-fit:cover}
.repo-stars {position:absolute;top:-20px;right:-67px;width:152px;height:152px;border-radius:50%;
  background:linear-gradient(140deg,#ffcb55,#f4ab13);color:#191206;display:grid;place-content:center;
  transform:rotate(8deg);box-shadow:0 8px 38px #ffd26645;font-weight:850}
.repo-stars b {font-size:44px;line-height:1}
.repo-stars span {font-size:19px;letter-spacing:.05em;margin-top:9px}
.repo-kicker {border:2px solid #245461;border-radius:99px;background:#0d212a;
  padding:9px 25px;color:var(--ac1);font-size:29px;font-weight:800}
.repo-cover h1 {font-size:clamp(66px,5.9vw,112px);line-height:1.04;
  letter-spacing:-.03em;margin:0;max-width:1630px;text-wrap:balance;overflow-wrap:anywhere}
.repo-cover h1.long {font-size:88px}
.repo-cover-meta {font-size:25px;color:#a9bfd3}
[data-width="1080"] .repo-cover {inset:215px 70px 430px}
[data-width="1080"] .repo-cover h1,[data-width="1080"] .repo-cover h1.long {font-size:68px}
[data-width="1080"] .repo-kicker {font-size:24px}
"""


def validate_diagram(spec):
    spec = mapping(spec)
    kind = spec.get("kind")
    if not isinstance(kind, str) or kind not in DIAGRAM_SIZES:
        raise Invalid("kiểu sơ đồ News chưa hỗ trợ")
    labels = [text(label, 23) for label in array(spec.get("labels"), DIAGRAM_SIZES[kind], DIAGRAM_SIZES[kind])]
    note = text(spec["note"], 70) if spec.get("note") else ""
    return kind, labels, note


def art(kind, values):
    def label(x, y, value, style="viz-title"):
        return f'<text class="{style}" x="{x}" y="{y}" text-anchor="middle">{escape(value)}</text>'

    if kind == "table":
        return ('<rect class="viz-frame" x="91" y="105" width="578" height="242" rx="14"/>'
                '<path class="viz-secondary" d="M91 177H669 M91 253H669 M380 105V347"/>'
                '<path class="viz-active" d="M110 178H650"/>'
                + "".join(label(x, y, txt, "viz-title" if i < 2 else "viz-detail")
                          for i, (x, y, txt) in enumerate(zip((235, 525, 235, 525), (151, 151, 226, 226), values)))
                + '<path class="viz-secondary" opacity=".56" d="M160 288h150m-150 24h112M451 288h150m-150 24h112"/>')
    if kind == "editor":
        return ('<rect class="viz-frame" x="96" y="87" width="568" height="285" rx="15"/>'
                '<path class="viz-secondary" d="M96 137H664 M218 137V372"/>'
                '<path class="viz-secondary" d="M127 174h57m-49 27h52m-41 27h37m-46 27h50"/>'
                '<path class="viz-active" d="M253 183h223m-223 40h124m-124 40h224m-224 40h164"/>'
                '<circle class="viz-signal" cx="416" cy="221" r="8"/><circle fill="#9b9be9" cx="511" cy="264" r="8"/>'
                + label(379, 120, values[0]) + label(459, 214, values[1])
                + label(565, 256, values[2]))
    if kind == "tree":
        return ('<path class="viz-active" d="M380 164v43M166 270v-63H594v63M380 207v63"/>'
                '<rect class="viz-node" x="270" y="97" width="220" height="67" rx="12"/>'
                + label(380, 142, values[0])
                + "".join(f'<rect class="viz-frame" x="{x-90}" y="270" width="180" height="68" rx="12"/>'
                          + label(x, 313, value) for x, value in zip((166, 380, 594), values[1:])))
    if kind == "test-bench":
        return ('<path class="viz-secondary" d="M138 326h484 M380 162v164 M190 240h380"/>'
                '<path class="viz-active" d="M380 122l45 45-45 45-45-45z M214 218l22 22-22 22-22-22z M546 218l22 22-22 22-22-22z"/>'
                + label(380, 105, values[0]) + label(210, 298, values[1]) + label(550, 298, values[2]))
    if kind == "decision":
        return ('<path class="viz-active" d="M219 225H316 M454 225h82 M526 217l10 8-10 8"/>'
                '<circle class="viz-node" cx="155" cy="225" r="64"/>'
                '<path class="viz-frame" d="M385 155l70 70-70 70-70-70z"/>'
                '<circle class="viz-node" cx="606" cy="225" r="64"/>'
                + label(155, 322, values[0]) + label(385, 322, values[1]) + label(606, 322, values[2]))
    return ('<path class="viz-active" d="M198 225H316 M441 225H559 M311 216l10 9-10 9 M554 216l10 9-10 9"/>'
            + "".join(f'<circle class="viz-node" cx="{x}" cy="225" r="56"/>'
                      f'<circle class="viz-signal" cx="{x}" cy="225" r="11"/>'
                      + label(x, 324, value) for x, value in zip((142, 378, 615), values)))


def story_diagram(spec, sid, now, duration, accent):
    kind, labels, note = validate_diagram(spec)
    caption = f'<text class="viz-detail" x="380" y="410" text-anchor="middle">{escape(note)}</text>' if note else ""
    css = ("svg{font:700 22px system-ui,sans-serif}.viz-frame{fill:#142a3d;stroke:#3a6075;stroke-width:2}"
           ".viz-detail{fill:#b9d6e5}.viz-title{fill:#edf8ff}"
           ".viz-secondary{stroke:#62869e;stroke-width:3;fill:none}"
           ".viz-node{fill:#1b3b50;stroke:#62869e;stroke-width:2}"
           f".viz-active{{stroke:{accent};stroke-width:3;fill:none}}.viz-signal{{fill:{accent}}}")
    graphic = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 450">'
               f'<style>{css}</style>{art(kind, labels)}{caption}</svg>')
    animation = (f'm.fromTo("#{sid}-graphic",{{opacity:0,y:10}},'
                 f'{{opacity:1,y:0,duration:{min(.65, duration*.35):.3f}}},{now+.12:.3f});')
    return graphic, animation


def repo_cover(brief, repo, pictures, sid, now, *, label="KHO MÃ NỔI BẬT"):
    stars = repo.get("stars_delta_label") if repo.get("stars_delta_verified") is True else None
    stars = stars or repo.get("stars_label")
    token = re.fullmatch(r"(\+?\d+(?:[.,]\d+)?\s*[kKmM]?)\s*(?:sao)?", str(stars or "").strip())
    badge = ""
    if token:
        plus = token[1].startswith("+")
        verified_delta = repo.get("stars_delta_verified") is True
        if not plus or verified_delta:
            metric = "SAO TĂNG ★" if plus else "TỔNG SAO ★"
            badge = f'<div class="repo-stars"><b>{escape(token[1].strip())}</b><span>{metric}</span></div>'
    date = "/".join(reversed(brief["edition"].split("-")))
    language = repo.get("language")
    if not isinstance(language, str) or len(language) > 30:
        language = None
    footer = " · ".join(filter(None, (date, "GitHub", repo["full_name"], language)))
    headline = brief["headline"]
    size = ' class="long"' if len(headline) > 44 else ""
    markup = (f'<main class="repo-cover"><div class="repo-orb">{pictures[0]}{badge}</div>'
              f'<div class="repo-kicker">{escape(label)}</div>'
              f'<h1{size}>{escape(headline)}</h1><div class="repo-cover-meta">{escape(footer)}</div></main>')
    motion = (f'm.fromTo("#{sid} .repo-orb",{{scale:.88,opacity:0}},'
              f'{{scale:1,opacity:1,duration:.58,ease:"power2.out"}},{now+.12:.3f});')
    if badge:
        motion += (f'm.fromTo("#{sid} .repo-stars",{{scale:.55,opacity:0}},'
                   f'{{scale:1,opacity:1,duration:.45,ease:"back.out(1.4)"}},{now+.38:.3f});')
    return markup, motion
