const { mkdirSync, writeFileSync } = require("node:fs");
const { join, resolve } = require("node:path");
const projectArg = process.argv[2];
if (!projectArg) {
  console.error("Usage: node foley.cjs <demo project directory>");
  process.exit(2);
}
const project = resolve(projectArg);
require(join(project, "art.js"));
require(join(project, "timing.js"));

const rate = 24000;
const samples = new Float32Array(rate * doodleDuration);
let state = 13071;
function noise() {
  state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
  return state / 2147483648 - 1;
}

function writeStroke({ group, start, end }) {
  const marker = group.tool === "marker";
  const first = Math.ceil(start * rate);
  const last = Math.floor(end * rate);
  let low = 0;
  let rub = 0;
  for (let i = first; i < last; i++) {
    const t = (i - first) / rate;
    const envelope = Math.min(1, t / .018, (last - i) / rate / .027);
    const broadband = noise();
    low += (broadband - low) * .063;
    rub += (broadband - low - rub) * (marker ? .17 : .36);
    const texture = .57 + .25 * Math.sin(2 * Math.PI * (marker ? 23 : 39) * t)
      + .16 * Math.sin(2 * Math.PI * 13 * t);
    samples[i] += (marker ? .14 : .095) * texture * envelope * rub;
  }
}

for (const mark of doodleMarks) writeStroke(mark);

const fire = doodleArt.find(group => group.id === "campfire");
for (let start = fire.end + .08; start < doodleDuration - .18; start += .16 + Math.abs(noise()) * .37) {
  const first = Math.floor(start * rate);
  const gain = .018 + Math.abs(noise()) * .019;
  for (let i = 0; i < Math.floor(.066 * rate); i++) {
    const t = i / rate;
    samples[first + i] += gain * Math.min(1, t / .003) * Math.exp(-t * 78) * noise();
  }
}

const wav = Buffer.alloc(44 + samples.length * 2);
wav.write("RIFF", 0);
wav.writeUInt32LE(wav.length - 8, 4);
wav.write("WAVEfmt ", 8);
wav.writeUInt32LE(16, 16);
wav.writeUInt16LE(1, 20);
wav.writeUInt16LE(1, 22);
wav.writeUInt32LE(rate, 24);
wav.writeUInt32LE(rate * 2, 28);
wav.writeUInt16LE(2, 32);
wav.writeUInt16LE(16, 34);
wav.write("data", 36);
wav.writeUInt32LE(samples.length * 2, 40);
samples.forEach((sample, i) => wav.writeInt16LE(
  Math.round(32767 * Math.max(-1, Math.min(1, sample))), 44 + 2 * i
));
const assets = join(project, "assets");
mkdirSync(assets, { recursive: true });
writeFileSync(join(assets, "foley.wav"), wav);
