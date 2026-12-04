"use strict";

function createDoodleEpisode(data) {
  const ns = "http://www.w3.org/2000/svg";
  const get = id => document.getElementById(id);
  function attrs(node, values) {
    for (const [key, value] of Object.entries(values)) node.setAttribute(key, value);
  }
  function part(parent, tag, values = {}) {
    const node = document.createElementNS(ns, tag);
    attrs(node, values);
    parent.append(node);
    return node;
  }
  const limit = value => Math.max(0, Math.min(1, value));
  const ease = value => { const p = limit(value); return p * p * (3 - 2 * p); };
  const opacity = (node, value) => node.setAttribute("opacity", value);
  const move = (x, y) => "translate(" + x + " " + y + ")";

  const stage = get("stage"), defs = part(stage, "defs");
  const paper = part(stage, "g", { id: "paper", "data-layout-allow-overflow": "" });
  function path(parent, d, stroke, width) {
    return part(parent, "path", { d, fill: "none", stroke, "stroke-width": width,
      "stroke-linecap": "round", "stroke-linejoin": "round", opacity: 0 });
  }
  const scenes = data.scenes.map((scene, index) => {
    const group = part(paper, "g", { "data-scene": index });
    const marks = [], objects = [];
    for (const object of scene.objects) {
      const { asset, id, crop: [x, y, width, height], at, scale } = object;
      const src = data.assets[asset];
      const base = move(...at) + " scale(" + scale + ") " + move(-x, -y);
      const holder = part(group, "g", { transform: base, "data-object": id });
      const maskId = "mask-" + index + "-" + id, cropId = "crop-" + index + "-" + id;
      const crop = part(defs, "clipPath", { id: cropId });
      if (object.clip) part(crop, "path", { d: object.clip, "clip-rule": "evenodd" });
      else part(crop, "rect", { x, y, width, height });
      const mask = part(defs, "mask", { id: maskId, x, y, width, height,
        maskUnits: "userSpaceOnUse", maskContentUnits: "userSpaceOnUse", "mask-type": "luminance" });
      const clipping = part(holder, "g", { "clip-path": "url(#" + cropId + ")" });
      const draft = part(clipping, "g");
      // The original pixels are unmodified. The only exposure is through stroked paths.
      part(clipping, "image", { href: src.file, width: src.width, height: src.height,
        mask: "url(#" + maskId + ")", style: "mix-blend-mode:multiply", "data-original": asset });
      for (const step of object.steps) {
        const tip = path(draft, step.d, step.channel === "trace" ? "#66594b" : "none",
          step.channel === "trace" ? 1.85 / scale : 0);
        const reveal = path(mask, step.d, "#fff", step.width);
        marks.push({ ...step, tip, reveal, length: tip.getTotalLength() });
      }
      objects.push({ ...object, holder, base, draft, action: motionParts(holder, object.motion) });
    }
    for (const row of scene.lines) {
      const tip = path(group, row.d, row.color, row.width);
      marks.push({ ...row, tip, length: tip.getTotalLength() });
    }
    for (const mark of marks) {
      if (!Number.isFinite(mark.length) || mark.length <= 0) throw new Error("A rendered pen path has no length");
    }
    marks.sort((a, b) => a.start - b.start);
    const labels = scene.labels.map(label => {
      const node = part(group, "text", { x: label.x, y: label.y, class: "legend", "text-anchor": "middle" });
      node.textContent = label.text;
      return { ...label, node };
    });
    return { ...scene, group, marks, objects, labels };
  });

  const { file, tip: anchor, size, scale } = data.hand;
  const hand = part(paper, "g", { id: "marker", opacity: 0 });
  part(hand, "image", { href: file, width: size[0], height: size[1],
    transform: "scale(" + scale + ") " + move(-anchor[0], -anchor[1]) });

  function motionParts(holder, motion) {
    if (["hold", "shift", "rotate"].includes(motion.type)) return null;
    const group = part(holder, "g", { opacity: 0, "data-motion": motion.type });
    const { cx, cy, size } = motion;
    if (motion.type === "glow") {
      const halo = part(group, "circle", { cx, cy, r: size, fill: "#eed390", opacity: .28 });
      part(group, "circle", { cx, cy, r: size * .51, fill: "#fff0ba", opacity: .70 });
      return { group, halo };
    }
    if (motion.type === "steam") {
      const curls = Array.from({ length: 3 }, () => path(group, "M0 0 C-9 -12 11 -18 2 -33", "#8fadaa", 2.5));
      return { group, curls };
    }
    const guide = path(group, motion.path, "none", 0);
    const dots = Array.from({ length: 4 }, (_, i) => part(group, "circle", { r: 4.8 - i * .66, fill: "#76a58b" }));
    return { group, guide, dots, length: guide.getTotalLength() };
  }

  function followMotion(object, time) {
    const { motion, holder, base, action } = object;
    if (motion.type === "hold") return;
    const age = time - motion.start;
    const progress = ease(age / motion.duration);
    if (motion.type === "shift") {
      holder.setAttribute("transform", move(motion.dx * progress, motion.dy * progress) + " " + base);
    } else if (motion.type === "rotate") {
      holder.setAttribute("transform", base + " rotate(" + motion.angle * progress + " " + motion.cx + " " + motion.cy + ")");
    } else {
      opacity(action.group, age < 0 ? 0 : ease(age / .20));
      if (motion.type === "glow") {
        const breath = .57 + .35 * Math.sin(Math.max(0, age) * 7 / motion.duration);
        attrs(action.halo, { r: motion.size * (1 + breath * .30), opacity: .28 * breath });
      } else if (motion.type === "steam") {
        action.curls.forEach((curl, i) => {
          const phase = ((Math.max(0, age) / motion.duration) + i * .30) % 1;
          attrs(curl, { opacity: .65 * Math.sin(Math.PI * phase), transform:
            move(motion.cx + (i - 1) * motion.size * .42, motion.cy - phase * motion.size) });
        });
      } else {
        action.dots.forEach((dot, i) => {
          const p = limit((age - i * .09) / motion.duration);
          const point = action.guide.getPointAtLength(action.length * p);
          attrs(dot, { cx: point.x, cy: point.y, opacity: .90 * Math.sin(Math.PI * p) });
        });
      }
    }
  }

  function moveInk(node, length, progress) {
    if (progress > 0 && progress < 1) {
      attrs(node, { opacity: 1, "stroke-dasharray": length + " " + (length + 1),
        "stroke-dashoffset": length * (1 - progress) });
    } else {
      attrs(node, { opacity: progress, "stroke-dasharray": "none", "stroke-dashoffset": 0 });
    }
  }
  function position(mark, fraction) {
    const point = mark.tip.getPointAtLength(mark.length * fraction);
    const transform = paper.getCTM().inverse().multiply(mark.tip.getCTM());
    return new DOMPoint(point.x, point.y).matrixTransform(transform);
  }
  function moveHand(scene, time) {
    const idx = scene.marks.findLastIndex(mark => mark.start <= time);
    const last = scene.marks[idx], next = scene.marks[idx + 1];
    const contact = Boolean(last && time < last.end);
    let point, show = 1;
    if (contact) {
      point = position(last, limit((time - last.start) / (last.end - last.start)));
    } else if (last && next && next.start - last.end < .32) {
      const a = position(last, 1), b = position(next, 0);
      const p = ease((time - last.end) / (next.start - last.end));
      point = { x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p - 11 * Math.sin(Math.PI * p) };
    } else if (last && time < last.end + .19) {
      const p = ease((time - last.end) / .19), a = position(last, 1);
      point = { x: a.x + 26 * p, y: a.y + 92 * p };
      show = 1 - p;
    } else if (next && time > next.start - .19) {
      const p = ease((next.start - time) / .19), b = position(next, 0);
      point = { x: b.x + 22 * p, y: b.y + 86 * p };
      show = 1 - p;
    }
    attrs(hand, { opacity: point ? show : 0, transform: point
      ? move(point.x.toFixed(6), point.y.toFixed(6)) + " rotate(" + 2.3 * Math.sin(time * 4.4) + ")"
      : move(0, 0), "data-contact": contact ? last.channel : "" });
  }

  const page = get("page"), heading = get("heading"), caption = get("caption"), ending = get("outro");
  function frame(t) {
    const inOutro = Boolean(ending && t >= data.contentDuration);
    page.hidden = inOutro;
    if (ending) ending.style.visibility = inOutro ? "visible" : "hidden";
    if (inOutro) return;
    const current = scenes.findLast(scene => scene.start <= t) ?? scenes[0];
    const time = t - current.start;
    for (const scene of scenes) attrs(scene.group, { visibility: scene === current ? "visible" : "hidden" });
    for (const mark of current.marks) {
      const p = limit((time - mark.start) / (mark.end - mark.start));
      if (mark.progress !== p) {
        moveInk(mark.tip, mark.length, p);
        if (mark.reveal) moveInk(mark.reveal, mark.length, p);
        mark.progress = p;
      }
    }
    for (const object of current.objects) {
      opacity(object.draft, 1 - ease((time - object.paintStart) / (object.paintEnd - object.paintStart)));
      followMotion(object, time);
    }
    for (const label of current.labels) opacity(label.node, time >= label.start && time < label.end ? 1 : 0);
    moveHand(current, time);
    page.className = current.layout;
    heading.style.opacity = current.layout === "cover" ? ease((time - .10) / .48) : 1;
    get("lead").textContent = current.lead;
    get("title").textContent = current.title;
    get("deck").textContent = current.deck;
    get("deck").style.opacity = current.layout === "cover" ? ease((time - .91) / .55) : 1;
    const cue = current.captions.find(row => time >= row.start && time < row.end);
    caption.textContent = cue?.text ?? "";
    caption.hidden = !cue;
  }
  frame(0);

  window.doodleProbe = t => {
    const scene = scenes.findLast(row => row.start <= t);
    const time = t - scene.start;
    const mark = scene.marks.find(row => row.start <= time && time < row.end);
    if (!mark) return null;
    const progress = (time - mark.start) / (mark.end - mark.start);
    const point = position(mark, progress);
    const renderedTip = new DOMPoint(0, 0).matrixTransform(paper.getCTM().inverse().multiply(hand.getCTM()));
    const node = mark.reveal ?? mark.tip;
    const revealed = node.getAttribute("opacity") === "0" ? 0 :
      node.getAttribute("stroke-dasharray") === "none" ? 1 :
      1 - Number(node.getAttribute("stroke-dashoffset")) / mark.length;
    return { channel: mark.channel, error: Math.hypot(point.x - renderedTip.x, point.y - renderedTip.y),
      maskError: Math.abs(progress - revealed) };
  };
  const playhead = { value: 0, time(t) {
    if (t === undefined) return this.value;
    this.value = Math.round(t * 1e7) / 1e7;
    frame(this.value);
  } };
  return gsap.timeline({ paused: true }).to(playhead, { time: data.duration, duration: data.duration, ease: "none" }, 0);
}
