globalThis.doodleDuration = 23;

globalThis.doodleMarks = globalThis.doodleArt.flatMap(group => {
  const weights = group.strokes.map(stroke => stroke.weight ?? (stroke.detail ? .5 : 1));
  const unit = (group.end - group.start) / weights.reduce((sum, weight) => sum + weight, 0);
  let next = group.start;
  return group.strokes.map((stroke, index) => {
    const start = next;
    const slot = unit * weights[index];
    next += slot;
    return { group, stroke, start, end: next - Math.min(.082, slot * .22) };
  });
});

globalThis.doodleCamera = [
  { t: 0, x: 400, y: 282, scale: 1.02 },
  { t: 2, x: 365, y: 284, scale: 1.10 },
  { t: 4.4, x: 384, y: 295, scale: 1.12 },
  { t: 7, x: 435, y: 272, scale: 1.02 },
  { t: 8.05, x: 1100, y: 296, scale: 1.20 },
  { t: 11.5, x: 1110, y: 299, scale: 1.21 },
  { t: 12.04, x: 1330, y: 303, scale: 1.06 },
  { t: 14.55, x: 1645, y: 309, scale: 1.00 },
  { t: 15.22, x: 1820, y: 300, scale: 1.05 },
  { t: 20.2, x: 1928, y: 288, scale: 1.13 },
  { t: 21.65, x: 1130, y: 328, scale: .448 },
  { t: 23, x: 1130, y: 328, scale: .448 }
];
