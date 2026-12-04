"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const test = require("node:test");
const childProcess = require("node:child_process");
const builder = path.resolve(__dirname, "../skills/video-kit/assets/doodle/imagegen");
const { prepare } = require(path.join(builder, "timing.cjs"));
const specimen = () => JSON.parse(fs.readFileSync(path.join(builder, "episode.example.json"), "utf8"));

test("phase times are shared and each object moves after it is painted", () => {
  const data = prepare(specimen());
  assert.equal(data.contentDuration, 16);
  assert.equal(data.scenes[1].start, 6.5);
  assert.ok(data.contacts.every((item, i) => !i || item.start >= data.contacts[i - 1].end - 1e-8));
  for (const scene of data.scenes) {
    for (const item of scene.objects) {
      assert.ok(item.steps.every(step => step.channel === "trace" ? step.end <= item.paintStart + 1e-8 :
        step.start >= item.paintStart));
      assert.ok(item.motion.start >= item.paintEnd);
    }
  }
});

test("early animation and overlapping pen activity are rejected", () => {
  const early = specimen();
  early.scenes[0].objects[0].motion.start = 1;
  assert.throws(() => prepare(early), /Motion must start after paint/);
  const multiple = specimen();
  multiple.scenes[0].lines[0].time = [.5, .7];
  assert.throws(() => prepare(multiple), /Pen overlaps/);
});

test("build retains original image bytes, protects the hand file, and rejects a mismatched image", context => {
  const temp = fs.mkdtempSync(path.join(fs.realpathSync(os.tmpdir()), "doodle-kit-test-"));
  context.after(() => fs.rmSync(temp, { recursive: true, force: true }));
  const text = specimen();
  const original = path.join(temp, "input.png");
  fs.writeFileSync(original, "source image payload");
  fs.writeFileSync(path.join(temp, "hand.png"), "hand image payload");
  const [width, height] = text.assets["flashlight-study"].size;
  const probe = context.mock.method(childProcess, "execFileSync", (command, args) => {
    assert.equal(command, "ffprobe");
    const image = path.basename(args.at(-1));
    assert.ok(image === "input.png" || image === "hand.png");
    const dimensions = image === "hand.png" ? { width: 16, height: 16 } : { width, height };
    return JSON.stringify({ streams: [{ codec_type: "video", ...dimensions }] });
  });
  const { build } = require(path.join(builder, "build.cjs"));
  text.hand = { file: "hand.png", size: [16, 16], tip: [4, 4] };
  text.assets.hand = { ...text.assets["flashlight-study"], file: "input.png" };
  delete text.assets["flashlight-study"];
  for (const scene of text.scenes) for (const object of scene.objects) object.asset = "hand";
  const manifest = path.join(temp, "spec.json");
  fs.writeFileSync(manifest, JSON.stringify(text));
  const target = path.join(temp, "composition");
  build(manifest, target);
  assert.deepEqual(fs.readFileSync(path.join(target, "assets/study-hand.png")), fs.readFileSync(original));
  assert.equal(probe.mock.callCount(), 2);
  assert.notDeepEqual(fs.readFileSync(path.join(target, "assets/hand.png")), fs.readFileSync(original));
  assert.throws(() => build(manifest, target), /already exists/);

  text.assets.hand.size[0]++;
  fs.writeFileSync(manifest, JSON.stringify(text));
  const badTarget = path.join(temp, "bad");
  assert.throws(() => build(manifest, badTarget), /Image size differs/);
  assert.equal(fs.existsSync(badTarget), false);

  text.assets.hand.size[0]--;
  text.scenes.shift();
  fs.copyFileSync(path.join(target, "assets/mix.wav"), path.join(temp, "voice.wav"));
  text.narration = { file: "voice.wav" };
  fs.writeFileSync(manifest, JSON.stringify(text));
  assert.throws(() => build(manifest, badTarget), /Narration exceeds the content duration/);
  assert.equal(fs.existsSync(badTarget), false);
});
