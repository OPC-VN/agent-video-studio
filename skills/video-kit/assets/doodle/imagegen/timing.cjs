"use strict";

const FPS = 30;
const FORMATS = { "16:9": [1920, 1080], "9:16": [1080, 1920] };
const MOTIONS = new Set(["hold", "shift", "rotate", "glow", "steam", "particles"]);

function check(condition, message) {
  if (!condition) throw new Error(message);
}

function number(value, name) {
  check(Number.isFinite(value), name + " must be a finite number");
  return value;
}

function range(value, length, name) {
  check(Array.isArray(value) && value.length === 2, name + " must contain start and end");
  const [start, end] = value.map(v => number(v, name));
  check(start >= 0 && end > start && end <= length + 1e-8, name + " is outside the scene");
  return [start, end];
}

function singlePath(d, name) {
  check(typeof d === "string" && /^\s*M/i.test(d) && (d.match(/[Mm]/g) || []).length === 1,
    name + " needs one continuous SVG pen path");
  return d;
}

function points(value, length, name) {
  check(Array.isArray(value) && value.length === length, name + " needs " + length + " numbers");
  return value.map(v => number(v, name));
}

function phase(entries, from, to, channel) {
  const gap = Math.min(.075, (to - from) / (entries.length * 7));
  const available = to - from - gap * (entries.length - 1);
  const weight = entries.reduce((sum, entry) => sum + entry.weight, 0);
  let time = from;
  return entries.map(entry => {
    const start = time;
    const end = Math.min(to, start + available * entry.weight / weight);
    time = end + gap;
    return { ...entry, start, end, channel };
  });
}

function paths(entries, channel) {
  check(Array.isArray(entries) && entries.length > 0, channel + " must have at least one path");
  return entries.map(entry => {
    const row = typeof entry === "string" ? { d: entry } : entry;
    const d = singlePath(row.d, channel);
    const width = number(row.width ?? 5.8, channel + ".width");
    const weight = number(row.weight ?? 1, channel + ".weight");
    check(width > 0 && weight > 0, channel + " width and weight must be positive");
    return { d, width, weight };
  });
}

function swatches(count, [x, y, width, height]) {
  check(Number.isInteger(count) && count >= 2 && count <= 32, "paint.bands must be 2–32");
  const step = height / count;
  return Array.from({ length: count }, (_, i) => {
    const yLine = y + (i + .5) * step;
    const left = i % 2 ? x + width : x;
    const right = i % 2 ? x : x + width;
    return { d: "M" + left + " " + yLine + " H" + right, width: step * 1.14, weight: 1 };
  });
}

function effect(motion, paintEnd, duration, crop) {
  check(motion && MOTIONS.has(motion.type), "Every object needs an explicit motion");
  if (motion.type === "hold") {
    check(typeof motion.reason === "string" && motion.reason.trim(), "A stationary object needs a reason");
    return { type: "hold" };
  }
  const [x, y, w, h] = crop;
  const start = number(motion.start ?? paintEnd + 1 / FPS, "motion.start");
  const span = number(motion.duration ?? 1.1, "motion.duration");
  check(start >= paintEnd && start < duration && span > 0, "Motion must start after paint, within the scene");
  const [cx, cy] = points(motion.anchor, 2, "motion.anchor");
  check(cx >= x && cx <= x + w && cy >= y && cy <= y + h, "Motion anchor lies outside its crop");
  const result = { type: motion.type, start, duration: span, cx, cy };
  if (motion.type === "shift") {
    [result.dx, result.dy] = points(motion.offset, 2, "motion.offset");
  } else if (motion.type === "rotate") {
    result.angle = number(motion.angle, "motion.angle");
  } else if (motion.type === "glow" || motion.type === "steam") {
    result.size = number(motion.size ?? 18, "motion.size");
    check(result.size > 0, "Motion size must be positive");
  } else {
    result.path = singlePath(motion.path, "motion.path");
  }
  return result;
}

function prepare(spec) {
  const frame = FORMATS[spec.format];
  check(frame, "format must be 16:9 or 9:16");
  check(Array.isArray(spec.scenes) && spec.scenes.length > 0, "An episode needs scenes");
  check(spec.assets && typeof spec.assets === "object", "An episode needs assets");
  const assets = Object.fromEntries(Object.entries(spec.assets).map(([id, asset]) => {
    check(/^[a-z][a-z0-9-]*$/.test(id), "Invalid asset id: " + id);
    const [width, height] = points(asset.size, 2, id + ".size");
    check(width > 0 && height > 0, id + " size must be positive");
    check(typeof asset.source === "string" && asset.source.trim(), id + " needs a source note");
    check(typeof asset.rights === "string" && asset.rights.trim(), id + " needs a rights note");
    return [id, { ...asset, width, height }];
  }));
  let elapsed = 0;
  const contacts = [];
  const scenes = spec.scenes.map((scene, sceneIndex) => {
    const duration = number(scene.duration, "scene.duration");
    check(duration > 0 && Math.abs(duration * FPS - Math.round(duration * FPS)) < .001,
      "Each scene duration must sit on a 30 fps frame boundary");
    check(typeof scene.title === "string" && scene.title.trim(), "Scene title is required");
    const ids = new Set();
    const windows = [];
    const objects = (scene.objects || []).map(object => {
      const { id, asset, trace, paint } = object;
      check(typeof id === "string" && /^[a-z][a-z0-9-]*$/.test(id) && !ids.has(id), "Invalid or repeated object id: " + id);
      ids.add(id);
      check(Object.hasOwn(assets, asset), "Unknown image for " + id);
      const crop = points(object.crop, 4, id + ".crop");
      const [x, y, w, h] = crop;
      const source = assets[asset];
      check(x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= source.width && y + h <= source.height,
        id + " crop lies outside the original image");
      const at = points(object.at, 2, id + ".at");
      const scale = number(object.scale, id + ".scale");
      check(scale > 0, id + " scale must be positive");
      const [inkStart, inkEnd] = range(trace?.time, duration, id + ".trace.time");
      const [paintStart, paintEnd] = range(paint?.time, duration, id + ".paint.time");
      check(paintStart >= inkEnd, id + " paint must follow the contour");
      const steps = [
        ...phase(paths(trace.paths, "trace"), inkStart, inkEnd, "trace"),
        ...phase(paint.paths ? paths(paint.paths, "paint") : swatches(paint.bands, crop),
          paintStart, paintEnd, "paint"),
      ];
      windows.push(...steps);
      return { id, asset, at, scale, crop, clip: object.clip, steps, paintStart, paintEnd,
        motion: effect(object.motion, paintEnd, duration, crop) };
    });
    const lines = (scene.lines || []).map(line => {
      const [start, end] = range(line.time, duration, "line.time");
      const path = singlePath(line.d, "line.d");
      const width = number(line.width ?? 2.6, "line.width");
      check(width > 0, "line.width must be positive");
      return { d: path, start, end, width, color: line.color ?? "#7b6653", channel: "line" };
    });
    windows.push(...lines);
    windows.sort((a, b) => a.start - b.start);
    windows.forEach((row, idx) => {
      check(row.end - row.start >= 1 / FPS, "A pen path is shorter than one video frame");
      check(idx === 0 || windows[idx - 1].end <= row.start + 1e-8,
        "Pen overlaps in scene " + (sceneIndex + 1));
      contacts.push({ start: elapsed + row.start, end: elapsed + row.end, channel: row.channel });
    });
    const labels = (scene.labels || []).map(label => {
      const [x, y] = points(label.at, 2, "label.at");
      const [start, end] = range(label.time ?? [0, duration], duration, "label.time");
      check(typeof label.text === "string" && label.text, "label.text is required");
      return { x, y, start, end, text: label.text };
    });
    const captions = (scene.captions || []).map(caption => {
      const [start, end] = range(caption.time, duration, "caption.time");
      check(typeof caption.text === "string" && caption.text, "caption.text is required");
      return { start, end, text: caption.text };
    }).sort((a, b) => a.start - b.start);
    captions.forEach((row, i) => check(i === 0 || captions[i - 1].end <= row.start,
      "Overlapping captions in scene " + (sceneIndex + 1)));
    const result = { start: elapsed, duration, title: scene.title, lead: scene.lead ?? "",
      deck: scene.deck ?? "", layout: scene.layout === "cover" ? "cover" : "story",
      objects, lines, labels, captions };
    elapsed += duration;
    return result;
  });
  const thumbnailAt = number(spec.thumbnailAt ?? Math.max(0, scenes[0].duration - .4), "thumbnailAt");
  check(thumbnailAt >= 0 && thumbnailAt < elapsed, "thumbnailAt is outside the episode");
  const outro = spec.outro ?? null;
  const outroDuration = outro ? number(outro.duration, "outro.duration") : 0;
  check(!outro || outroDuration > 0 && Math.abs(outroDuration * FPS - Math.round(outroDuration * FPS)) < .001,
    "Outro duration must match the asset on a 30 fps frame boundary");
  return { frame, contentDuration: elapsed, duration: elapsed + outroDuration, outro,
    thumbnailAt, assets, scenes, contacts };
}

module.exports = { FPS, prepare };
