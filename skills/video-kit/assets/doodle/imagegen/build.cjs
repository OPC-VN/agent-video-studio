"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const { FPS, prepare } = require("./timing.cjs");

const RATE = 48000;

function localFile(directory, entry, extensions) {
  if (typeof entry !== "string" || !entry || path.isAbsolute(entry) || !extensions.includes(path.extname(entry).toLowerCase())) {
    throw new Error("Expected a local " + extensions.join("/") + " asset: " + entry);
  }
  const file = fs.realpathSync(path.resolve(directory, entry));
  const relative = path.relative(directory, file);
  if (relative === ".." || relative.startsWith(".." + path.sep) || path.isAbsolute(relative) || !fs.statSync(file).isFile()) {
    throw new Error("Asset must be inside the manifest directory: " + entry);
  }
  return file;
}

function mediaInfo(file) {
  const args = ["-v", "error", "-show_entries", "stream=codec_type,width,height,duration:format=duration", "-of", "json", file];
  return JSON.parse(execFileSync("ffprobe", args, { encoding: "utf8", timeout: 12000, windowsHide: true }));
}

function matchImage(file, width, height) {
  const video = mediaInfo(file).streams?.find(stream => stream.codec_type === "video");
  if (video?.width !== width || video?.height !== height) {
    throw new Error("Image size differs from the manifest: " + path.basename(file) + " is " +
      (video ? video.width + "x" + video.height : "unreadable") + ", expected " + width + "x" + height);
  }
}

function matchDuration(file, type, duration) {
  const info = mediaInfo(file);
  const stream = info.streams?.find(row => row.codec_type === type);
  const actual = Number(stream?.duration ?? info.format?.duration);
  if (!stream || !Number.isFinite(actual) || Math.abs(actual - duration) > 1 / FPS + .001) {
    throw new Error("Outro " + type + " duration differs from the manifest: " + path.basename(file));
  }
}

function wavTrack(directory, config) {
  if (!config) return null;
  const source = fs.readFileSync(localFile(directory, config.file, [".wav"]));
  const gain = config.gain ?? 1;
  if (!Number.isFinite(gain) || gain < 0 || gain > 2) throw new Error("Audio gain must be 0–2");
  if (source.length < 44 || source.toString("ascii", 0, 4) !== "RIFF" || source.toString("ascii", 8, 12) !== "WAVE") {
    throw new Error("Invalid WAV: " + config.file);
  }
  let channels, rate, pcm;
  for (let pos = 12; pos + 8 <= source.length;) {
    const size = source.readUInt32LE(pos + 4), start = pos + 8;
    if (start + size > source.length) throw new Error("Truncated WAV: " + config.file);
    const name = source.toString("ascii", pos, pos + 4);
    if (name === "fmt ") {
      if (size < 16 || source.readUInt16LE(start) !== 1 || source.readUInt16LE(start + 14) !== 16) {
        throw new Error("Use 16-bit PCM WAV: " + config.file);
      }
      channels = source.readUInt16LE(start + 2);
      rate = source.readUInt32LE(start + 4);
    }
    if (name === "data") pcm = source.subarray(start, start + size);
    pos = start + size + size % 2;
  }
  if (!pcm?.length || ![1, 2].includes(channels) || rate < 8000 || rate > 192000 || pcm.length % (channels * 2)) {
    throw new Error("Use mono or stereo PCM WAV: " + config.file);
  }
  return { pcm, gain, ratio: rate / RATE, channels, frames: pcm.length / (channels * 2) };
}

function sample(track, frame, channel) {
  if (!track) return 0;
  const index = frame * track.ratio, base = Math.floor(index);
  if (base >= track.frames) return 0;
  const ch = Math.min(channel, track.channels - 1);
  const a = track.pcm.readInt16LE((base * track.channels + ch) * 2);
  const b = base + 1 < track.frames ? track.pcm.readInt16LE(((base + 1) * track.channels + ch) * 2) : 0;
  return (a + (b - a) * (index - base)) * track.gain;
}

function sound(render, narration, music) {
  const frames = Math.round(render.contentDuration * RATE);
  const wav = Buffer.alloc(44 + frames * 4);
  wav.write("RIFF", 0);
  wav.writeUInt32LE(wav.length - 8, 4);
  wav.write("WAVEfmt ", 8);
  wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20);
  wav.writeUInt16LE(2, 22);
  wav.writeUInt32LE(RATE, 24);
  wav.writeUInt32LE(RATE * 4, 28);
  wav.writeUInt16LE(4, 32);
  wav.writeUInt16LE(16, 34);
  wav.write("data", 36);
  wav.writeUInt32LE(frames * 4, 40);

  let contact = 0, random = 13917, filtered = 0, duck = 1, voiceLevel = 0;
  const windows = render.contacts.map(row => ({ ...row,
    first: Math.round(row.start * RATE), last: Math.round(row.end * RATE) }));
  for (let i = 0; i < frames; i++) {
    while (contact < windows.length && i >= windows[contact].last) { contact++; filtered = 0; }
    const row = windows[contact];
    let pen = 0;
    if (row && i >= row.first) {
      random = (Math.imul(random, 1664525) + 1013904223) >>> 0;
      filtered = .68 * filtered + .32 * (random / 2147483648 - 1);
      const fade = Math.min(1, (i - row.first) / 420, (row.last - i) / 500);
      const gain = row.channel === "paint" ? 340 : 490;
      pen = filtered * gain * fade;
    }
    const left = sample(narration, i, 0), right = sample(narration, i, 1);
    voiceLevel = .998 * voiceLevel + .002 * Math.max(Math.abs(left), Math.abs(right));
    const target = voiceLevel > 280 ? .54 : 1;
    duck += (target - duck) * (target < duck ? .00028 : .00008);
    const musicFade = Math.min(1, i / 5500, (frames - i) / 22000);
    const blend = (v, ch) => Math.max(-30900, Math.min(30900, Math.round(v + sample(music, i, ch) * duck * musicFade + pen)));
    wav.writeInt16LE(blend(left, 0), 44 + i * 4);
    wav.writeInt16LE(blend(right, 1), 46 + i * 4);
  }
  return wav;
}

function html(data, outro) {
  const [width, height] = data.frame;
  const duration = data.duration.toFixed(6), content = data.contentDuration.toFixed(6);
  const outroVideo = outro ? '<video id="outro" class="clip" playsinline preload="metadata" ' +
    'data-start="' + content + '" data-duration="' + outro.duration +
    '" data-track-index="2" src="' + outro.video + '"' + (outro.audio ? ' muted' : '') + '></video>' : '';
  const outroAudio = outro?.audio ? '<audio id="outro-audio" class="clip" preload="metadata" data-start="' +
    content + '" data-duration="' + outro.duration + '" data-track-index="3" src="' + outro.audio + '"></audio>' : '';
  return '<!doctype html>\n<html lang="vi"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Doodle</title>\n' +
    '<link rel="stylesheet" href="paper.css"><script src="gsap.min.js"></script></head><body>\n' +
    '<main data-composition-id="doodle" data-start="0" data-duration="' + duration + '" data-width="' + width + '" data-height="' + height + '">\n' +
    '<div id="page"><svg id="stage" viewBox="0 0 ' + width / 2 + ' ' + height / 2 + '" aria-hidden="true"></svg>\n' +
    '<header id="heading"><p id="lead"></p><h1 id="title"></h1><p id="deck"></p></header><div id="caption" hidden></div></div>\n' +
    '<audio id="track" class="clip" preload="metadata" data-start="0" data-duration="' + content + '" data-track-index="1" src="assets/mix.wav"></audio>\n' +
    outroVideo + outroAudio + '</main>\n<script src="data.js"></script><script src="scribe.js"></script>\n' +
    '<script>window.__timelines = { doodle: createDoodleEpisode(window.episode) };</script></body></html>\n';
}

function build(specFile, destination) {
  const home = fs.realpathSync(path.dirname(path.resolve(specFile)));
  const spec = JSON.parse(fs.readFileSync(specFile, "utf8"));
  const data = prepare(spec);
  const deliver = path.resolve(destination);
  if (fs.existsSync(deliver)) throw new Error("Output project already exists: " + deliver);
  const parent = path.dirname(deliver);
  fs.mkdirSync(parent, { recursive: true });

  const images = Object.entries(data.assets).map(([id, row]) => {
    const source = localFile(home, row.file, [".png", ".jpg", ".jpeg", ".webp"]);
    matchImage(source, row.width, row.height);
    const relative = "assets/study-" + id + path.extname(source).toLowerCase();
    row.file = relative;
    return [source, relative];
  });
  const chosenHand = spec.hand;
  const handSource = chosenHand ? localFile(home, chosenHand.file, [".png"]) :
    path.resolve(__dirname, "../demo/assets/marker-hand.png");
  if (!fs.existsSync(handSource)) {
    throw new Error("Missing hand image. Use the Doodle starter archive or set hand.file in the episode manifest.");
  }
  const hand = { file: "assets/hand.png", size: chosenHand?.size ?? [1024, 1536],
    tip: chosenHand?.tip ?? [312, 127], scale: chosenHand?.scale ?? .278 };
  if (!Array.isArray(hand.size) || !Array.isArray(hand.tip) || hand.size.length !== 2 || hand.tip.length !== 2 ||
      ![...hand.size, ...hand.tip, hand.scale].every(Number.isFinite) || hand.size.some(v => v <= 0) ||
      hand.tip.some((v, i) => v < 0 || v >= hand.size[i]) || hand.scale <= 0) throw new Error("Invalid hand or pen-tip registration");
  matchImage(handSource, ...hand.size);
  data.hand = hand;
  images.push([handSource, hand.file]);

  const outro = data.outro;
  let ending = null;
  if (outro) {
    const video = localFile(home, outro.video, [".mp4"]);
    const audio = outro.audio ? localFile(home, outro.audio, [".wav", ".mp3", ".m4a"]) : null;
    matchDuration(video, "video", outro.duration);
    if (audio) matchDuration(audio, "audio", outro.duration);
    ending = { video: "assets/ending.mp4", duration: outro.duration.toFixed(6) };
    images.push([video, ending.video]);
    if (audio) {
      ending.audio = "assets/ending" + path.extname(audio).toLowerCase();
      images.push([audio, ending.audio]);
    }
    data.outro = ending;
  }
  const voiced = wavTrack(home, spec.narration);
  if (voiced && voiced.frames / (voiced.ratio * RATE) > data.contentDuration + 1 / FPS) {
    throw new Error("Narration exceeds the content duration. Adjust the voice or scene timings.");
  }
  const music = wavTrack(home, spec.music);
  const mix = sound(data, voiced, music);
  const staging = fs.mkdtempSync(path.join(fs.realpathSync(parent), ".doodle-"));
  const assetDirectory = path.join(staging, "assets");
  const created = [];
  try {
    fs.mkdirSync(assetDirectory);
    function write(name, value) {
      const file = path.join(staging, name);
      created.push(file);
      fs.writeFileSync(file, value);
    }
    for (const name of ["scribe.js", "paper.css"]) write(name, fs.readFileSync(path.join(__dirname, name)));
    for (const [source, relative] of images) write(relative, fs.readFileSync(source));
    write("assets/mix.wav", mix);
    write("index.html", html(data, ending));
    write("data.js", "window.episode = " + JSON.stringify(data) + ";\n");
    write("delivery.json", JSON.stringify({ width:data.frame[0], height:data.frame[1], fps:FPS,
      duration:data.duration, contentDuration:data.contentDuration, thumbnailAt:data.thumbnailAt }, null, 2) + "\n");
    fs.renameSync(staging, deliver);
  } catch (error) {
    for (const file of created.reverse()) fs.rmSync(file, { force: true });
    if (fs.existsSync(assetDirectory)) fs.rmdirSync(assetDirectory);
    fs.rmdirSync(staging);
    throw error;
  }
  return { project: deliver, duration: data.duration, contacts: data.contacts.length, thumbnailAt: data.thumbnailAt };
}

if (require.main === module) {
  try {
    const [spec, out, extra] = process.argv.slice(2);
    if (!spec || !out || extra) throw new Error("Usage: node build.cjs <episode.json> <new-project-dir>");
    console.log(JSON.stringify(build(spec, out)));
  } catch (error) {
    console.error("Doodle: " + error.message);
    process.exitCode = 2;
  }
}
module.exports = { build };
