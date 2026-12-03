/**
 * Put a horizontal strip's frame changes directly on a GSAP timeline.
 * The caller clips `strip` to one frame and owns its visibility and position in the scene.
 */
function addAtlasFrames(timeline, strip, { frameWidth, frameDurationsMs, startMs, endMs, loop = true }) {
  const positiveInteger = value => Number.isSafeInteger(value) && value > 0;
  if (!positiveInteger(frameWidth) || !Array.isArray(frameDurationsMs) ||
      !frameDurationsMs.length || !frameDurationsMs.every(positiveInteger) ||
      !Number.isSafeInteger(startMs) || startMs < 0 ||
      !Number.isSafeInteger(endMs) || endMs <= startMs) {
    throw new Error("Invalid sprite atlas timing or frame width");
  }

  // Integer milliseconds preserve GIF delays at frame and loop boundaries.
  for (let at = startMs, frame = 0; at < endMs;) {
    timeline.set(strip, { attr: { x: -frame * frameWidth } }, at / 1000);
    at += frameDurationsMs[frame];
    frame += 1;
    if (frame === frameDurationsMs.length) {
      if (!loop || frame === 1) break;
      frame = 0;
    }
  }
}
