import {mkdirSync, readFileSync, writeFileSync} from "node:fs";
import {join} from "node:path";

const [profilePath, voicePath, outputDir] = process.argv.slice(2);
if (!profilePath || !voicePath || !outputDir) {
  throw new Error("Usage: node sound.mjs sound-profile.json narration-48k-mono.wav output-dir");
}
const profile = JSON.parse(readFileSync(profilePath, "utf8"));
const rate = 48000, length = Math.round(profile.duration_s * rate);
if (!Number.isSafeInteger(length) || length < 1) throw new Error("Invalid profile duration");
const music = new Float32Array(length), room = new Float32Array(length), foley = new Float32Array(length);
const voiceBuffer = readFileSync(voicePath);
let seed = profile.seed >>> 0;
function noise() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 2147483648 - 1;
}
const radians = 2 * Math.PI;
const hz = midi => 440 * 2 ** ((midi - 69) / 12);
const fade = (t, span) => Math.max(0, Math.min(t/.42,(span-t)/.7,1));
const envelope = (t, rise, decay) => Math.min(t/rise,1) * Math.exp(-t/decay);

function dataChunk(buffer) {
  if (buffer.toString("ascii",0,4) !== "RIFF" || buffer.toString("ascii",8,12) !== "WAVE") {
    throw new Error("Narration must be a RIFF WAV");
  }
  let validFormat = false;
  for (let offset=12; offset+8<=buffer.length;) {
    const type = buffer.toString("ascii",offset,offset+4);
    const count = buffer.readUInt32LE(offset+4);
    const start = offset+8, end = start+count;
    if (end>buffer.length) throw new Error("Truncated WAV");
    if (type==="fmt " && count>=16) {
      validFormat=buffer.readUInt16LE(start)===1 && buffer.readUInt16LE(start+2)===1
        && buffer.readUInt32LE(start+4)===rate && buffer.readUInt16LE(start+14)===16;
    }
    if (type==="data") {
      if (!validFormat || count%2) throw new Error("Use mono 16-bit PCM at 48000 Hz");
      return buffer.subarray(start,end);
    }
    offset=end+(count%2);
  }
  throw new Error("No WAV data chunk");
}
const voice = dataChunk(voiceBuffer);
if (voice.length/2>length) throw new Error("Narration is longer than the profile");

let slowNoise = 0;
for (let i=0; i<length; i++) {
  const t=i/rate;
  slowNoise += (noise()-slowNoise)*.012;
  room[i] = slowNoise * fade(t,profile.duration_s) * profile.room.gain;
}

for (const chord of profile.music.chords) {
  const start = Math.round(chord.at_s*rate);
  for (let i=0; i<Math.round(chord.hold_s*rate) && start+i<length; i++) {
    const t=i/rate;
    const softEdge=Math.min(1,t/.6,(chord.hold_s-t)/.8);
    const bow=Math.sin(t*radians*.43)*.13+.87;
    const tone=chord.notes.reduce((sum,note)=>{
      const phase=radians*hz(note)*t;
      return sum+Math.sin(phase)+.19*Math.sin(2*phase+.15*Math.sin(t*7));
    },0)/chord.notes.length;
    music[start+i]+=softEdge*bow*tone*profile.music.gain;
  }
}

for (const cue of profile.foley) {
  const start=Math.round(cue.at_s*rate);
  let filtered=0;
  for (let i=0; i<Math.round(cue.duration_s*rate) && start+i<length; i++) {
    const t=i/rate;
    const raw=noise();
    filtered += (raw-filtered)*cue.damping;
    const grit=cue.color==="bright" ? (raw-filtered) : filtered;
    const tone=Math.sin(radians*cue.frequency_hz*t*(1-.35*t));
    foley[start+i]+=(tone*(1-cue.noise_mix)+grit*cue.noise_mix)
      * envelope(t,cue.attack_s,cue.decay_s) * Math.min(1,(cue.duration_s-t)/.025) * cue.gain;
  }
}

const mix = new Float32Array(length);
let speech = 0, reduction = 1, peak = 0;
for (let i=0; i<length; i++) {
  const sample=i<voice.length/2 ? voice.readInt16LE(i*2)/32768 : 0;
  speech+=(Math.abs(sample)-speech)*(Math.abs(sample)>speech ? .005 : .00028);
  const target=speech>.022 ? profile.music.duck_gain : 1;
  reduction+=(target-reduction)*(target<reduction ? 1/(.08*rate) : 1/(.32*rate));
  mix[i]=sample+reduction*music[i]+room[i]+foley[i];
  peak=Math.max(peak,Math.abs(mix[i]));
}
function wav(samples, gain=1) {
  const pcmBytes=samples.length*4, buffer=Buffer.alloc(44+pcmBytes);
  buffer.write("RIFF",0); buffer.writeUInt32LE(36+pcmBytes,4); buffer.write("WAVEfmt ",8);
  buffer.writeUInt32LE(16,16); buffer.writeUInt16LE(1,20); buffer.writeUInt16LE(2,22);
  buffer.writeUInt32LE(rate,24); buffer.writeUInt32LE(rate*4,28); buffer.writeUInt16LE(4,32);
  buffer.writeUInt16LE(16,34); buffer.write("data",36); buffer.writeUInt32LE(pcmBytes,40);
  for (let i=0; i<samples.length; i++) {
    const value=Math.max(-32767,Math.min(32767,Math.round(samples[i]*gain*32767)));
    buffer.writeInt16LE(value,44+i*4); buffer.writeInt16LE(value,46+i*4);
  }
  return buffer;
}
mkdirSync(outputDir,{recursive:true});
for (const [name,samples] of [["music",music],["room",room],["foley",foley],["mix",mix]]) {
  writeFileSync(join(outputDir,`${name}.wav`), wav(samples,name==="mix" ? Math.min(1,.72/peak) : 1));
}
