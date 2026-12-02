"""Compile scene-specific, seekable infographic layers from the locked brief."""
import html
import json
import re

from news_edition import Invalid, array, mapping, text, write_bytes


ART_GEOMETRIES = {"archive-snapshots", "commit-register", "gpui-cutaway", "authored-layout"}
PALETTE = {
    "ink": "#e7f4ff", "muted": "#abc4d6", "slate": "#52738d", "surface": "#172c44",
    "deep": "#101d31", "teal": "#4fe2c8", "blue": "#7baafa", "lilac": "#c09fff",
    "gold": "#ffce73", "rose": "#ffa6ac", "none": "none",
}
PATH = re.compile(r"[MmZzLlHhVvCcSsQqTtAa0-9,. +\-]+")
ICONS = {
    "database": "M4 6C4 2 20 2 20 6V18C20 22 4 22 4 18ZM4 6C4 10 20 10 20 6M4 12C4 16 20 16 20 12",
    "file": "M5 3H15L20 8V21H5ZM15 3V8H20M8 12H17M8 16H15",
    "terminal": "M3 4H21V20H3ZM7 9L10 12L7 15M13 15H17",
    "columns": "M3 4H21V20H3ZM9 4V20M15 4V20M3 10H21",
    "query": "M15 15L21 21M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10",
    "shield": "M12 2L21 6V12Q21 18 12 22Q3 18 3 12V6ZM8 12L11 15L17 8",
    "timer": "M9 2H15M12 4V7M12 9V13L16 15M20 13A8 8 0 1 1 4 13A8 8 0 1 1 20 13",
    "restore": "M3 10H8V5M3 10Q7 1 15 5Q24 9 20 17Q17 23 9 20",
    "lock": "M5 10H19V21H5ZM8 10V7C8 1 16 1 16 7V10M12 14V17",
    "check": "M4 13L10 19L21 6",
    "window": "M3 4H21V20H3ZM3 8H21M9 8V20M12 12H18M12 16H16",
    "cursor": "M5 2L20 12L12 13L9 21Z",
    "people": "M2 20Q3 13 9 13Q15 13 16 20M15 14Q21 14 22 20M13 7A4 4 0 1 1 5 7A4 4 0 1 1 13 7M16 4Q22 4 20 10",
    "branch": "M5 5V19M5 13H15L19 8M15 13L19 18M3 3H7V7H3Z",
    "download": "M12 2V16M6 10L12 16L18 10M4 15V21H20V15",
    "key": "M12 12L21 21M15 15L18 12M16 17L20 15M13 8A5 5 0 1 1 3 8A5 5 0 1 1 13 8",
    "layers": "M2 8L12 3L22 8L12 13ZM3 12L12 17L21 12M3 16L12 21L21 16",
    "scale": "M12 3V20M6 21H18M3 7H21M6 7L2 15H10ZM18 7L14 15H22Z",
}
EFFECTS = {"hold", "lift", "slide", "pop", "wipe", "tilt", "pulse", "travel"}
STYLE = """
.news-visual>.choreography-layer {
  position:absolute;inset:12px;width:calc(100% - 24px);height:calc(100% - 24px);
  object-fit:contain;pointer-events:none
}
"""


def numbers(values, count, minimum=-900, maximum=900):
    result = array(values, count, count)
    if any(type(value) not in {int, float} or not minimum <= value <= maximum for value in result):
        raise Invalid("tọa độ hoặc thời điểm infographic ngoài giới hạn")
    return result


def color(name):
    if not isinstance(name, str) or name not in PALETTE:
        raise Invalid("màu infographic không hợp lệ")
    return PALETTE[name]


def shape_markup(shape):
    shape = mapping(shape)
    kind = shape.get("kind")
    if kind == "rect":
        x, y, width, height, radius = numbers(shape.get("at"), 5, 0)
        return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
                f'fill="{color(shape.get("fill"))}" stroke="{color(shape.get("stroke", "none"))}" stroke-width="2"/>')
    if kind == "circle":
        x, y, radius = numbers(shape.get("at"), 3, 0)
        return (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color(shape.get("fill"))}" '
                f'stroke="{color(shape.get("stroke", "none"))}" stroke-width="2"/>')
    if kind == "path":
        command = text(shape.get("d"), 740)
        if not PATH.fullmatch(command):
            raise Invalid("đường vector infographic không hợp lệ")
        width, = numbers([shape.get("width", 3)], 1, 1, 16)
        return (f'<path d="{command}" fill="{color(shape.get("fill", "none"))}" '
                f'stroke="{color(shape.get("stroke"))}" stroke-width="{width}" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "text":
        x, y, size = numbers(shape.get("at"), 3, 0)
        if not 15 <= size <= 68:
            raise Invalid("cỡ chữ infographic không hợp lệ")
        value = html.escape(text(shape.get("value"), 66))
        return (f'<text x="{x}" y="{y}" fill="{color(shape.get("fill", "ink"))}" font-size="{size}" '
                f'font-weight="700" text-anchor="middle">{value}</text>')
    if kind == "icon":
        x, y, size = numbers(shape.get("at"), 3, 0)
        symbol = shape.get("symbol")
        if not isinstance(symbol, str) or symbol not in ICONS or not 24 <= size <= 120:
            raise Invalid("icon infographic không hợp lệ")
        return (f'<g transform="translate({x} {y}) scale({size / 24:.4f})">'
                f'<path d="{ICONS[symbol]}" fill="none" stroke="{color(shape.get("stroke"))}" stroke-width="1.65" '
                'stroke-linecap="round" stroke-linejoin="round"/></g>')
    raise Invalid("chỉ hỗ trợ hình, chữ, đường đi và icon khai báo")


def layer_spec(layer):
    layer = mapping(layer)
    effect = layer.get("effect")
    if not isinstance(effect, str) or effect not in EFFECTS:
        raise Invalid("hiệu ứng infographic không hợp lệ")
    start, span = numbers(layer.get("timing"), 2, 0, 1)
    if not span or start + span > 1.00001:
        raise Invalid("hiệu ứng infographic vượt thời lượng cảnh")
    direction = numbers(layer.get("offset", [0, 0]), 2, -520, 520)
    shapes = array(layer.get("shapes"), 1, 36)
    image = "".join(shape_markup(shape) for shape in shapes)
    return effect, start, span, direction, image


def poses(raw):
    result = [numbers(pose, 4, -12, 12) for pose in array(raw, 2, 8)]
    times = [pose[0] for pose in result]
    if times[0] != 0 or times[-1] != 1 or any(a >= b for a, b in zip(times, times[1:])):
        raise Invalid("mốc 3D phải tăng dần trong khoảng 0–1, có cả hai đầu")
    return result


def spatial_layout(raw):
    """Return a bounded 3D scene without accepting code, URLs or materials."""
    layout = mapping(raw)
    models = []
    has_motion = False
    for item in array(layout.get("models"), 2, 18):
        item = mapping(item)
        kind = item.get("kind")
        palette = item.get("color")
        if kind not in ("box", "cylinder", "ring") or not isinstance(palette, str) or palette not in PALETTE or palette == "none":
            raise Invalid("chỉ hỗ trợ hình học 3D và màu đã khai báo")
        size = numbers(item.get("size"), 3 if kind == "box" else 2, .025, 8)
        motion = poses(item.get("poses"))
        has_motion |= any(pose[1:] != motion[0][1:] for pose in motion[1:])
        rotation, = numbers([item.get("rotation_y", 0)], 1, -3.15, 3.15)
        models.append({"kind": kind, "color": color(palette), "size": size, "poses": motion, "rotation_y": rotation})
    if not has_motion:
        raise Invalid("cảnh 3D cần vật thể thay đổi vị trí hoặc quan hệ")
    return {
        "models": models, "camera": poses(layout.get("camera")),
        "look_at": numbers(layout.get("look_at", [0, 0, 0]), 3, -4, 4),
    }


def art_direction(plan):
    text(plan.get("visual_purpose"), 240)
    text(plan.get("composition"), 240)
    text(plan.get("signature_motion"), 240)
    if plan["visual_mode"] == "motion_3d":
        geometry = plan.get("geometry")
        if not isinstance(geometry, str) or geometry not in ART_GEOMETRIES:
            raise Invalid("cảnh 3D phải có mô hình và hành động riêng")
        if geometry == "authored-layout":
            layout = spatial_layout(plan.get("spatial_layout"))
            for model in layout["models"]:
                model.pop("color")
            return json.dumps(layout, sort_keys=True)
        return "3d:" + geometry
    layers = array(plan.get("choreography"), 3, 10)
    effects, icons, fingerprints = set(), set(), []
    middle_action = False
    for layer in layers:
        effect, start, span, direction, _ = layer_spec(layer)
        effects.add(effect)
        moves = effect not in {"hold", "pulse"} and (effect not in {"slide", "travel"} or any(direction))
        middle_action |= moves and start < .7 and start + span > .35
        shapes = layer["shapes"]
        icons.update(shape["symbol"] for shape in shapes if shape["kind"] == "icon")
        # Geometry and actions establish the comparison. Text, palette and scene IDs can change independently.
        structure = [{key: value for key, value in shape.items() if key not in {"value", "fill", "stroke"}}
                     for shape in shapes]
        fingerprints.append([effect, direction, structure])
    if len(effects - {"hold"}) < 2 or len(icons) < 2:
        raise Invalid("mỗi infographic 2D cần hai icon có nghĩa và hai kiểu hành động")
    if not middle_action:
        raise Invalid("cần hành động sau khi infographic đã xuất hiện")
    return json.dumps(fingerprints, sort_keys=True, ensure_ascii=False)


def layer_motion(selector, effect, at, span, direction):
    if effect == "hold":
        return f'm.set("{selector}",{{opacity:1}},{at:.4f});'
    start = {"opacity": 0}
    end = {"opacity": 1, "ease": "power2.out"}
    if effect == "lift":
        start["y"], end["y"] = 27, 0
    elif effect == "slide":
        start["x"], start["y"] = direction
        end.update(x=0, y=0)
    elif effect == "pop":
        start["scale"], end["scale"] = .83, 1
        end["ease"] = "back.out(1.4)"
    elif effect == "wipe":
        start["clipPath"], end["clipPath"] = "inset(0% 100% 0% 0%)", "inset(0% 0% 0% 0%)"
    elif effect == "tilt":
        start.update(rotation=-9, scale=.90)
        end.update(rotation=0, scale=1)
    elif effect == "travel":
        start.update(x=0, y=0, opacity=1)
        end.update(zip(("x", "y"), direction))
        end["ease"] = "none"
    elif effect == "pulse":
        end.update(repeat=1, yoyo=True, ease="sine.inOut")
        span /= 2
    end["duration"] = round(span, 4)
    return f'm.fromTo("{selector}",{json.dumps(start)},{json.dumps(end)},{at:.4f});'


def render_layers(plan, sid, now, duration, work):
    art_direction(plan)
    images, animation = [], []
    for index, layer in enumerate(plan["choreography"]):
        effect, start, span, direction, image = layer_spec(layer)
        name = f"{sid}-layer-{index}"
        document = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" '
                    f'font-family="system-ui, sans-serif">{image}</svg>')
        write_bytes(work / f"{name}.svg", document.encode())
        images.append(f'<img class="choreography-layer" id="{name}" src="{name}.svg" alt="" style="opacity:0">')
        animation.append(layer_motion(f"#{name}", effect, now + duration * start, duration * span, direction))
    return "".join(images), "".join(animation)
