export const W = 1280, H = 720;
export const ink = "#20232a", night = "#161a25", ochre = "#d29c62", jade = "#9ed7bb";
export const lerp = (from, to, t) => from + (to - from) * t;
export const clamp = (value) => Math.max(0, Math.min(1, value));
export const soften = (value) => {
  const t = clamp(value);
  return t * t * (3 - 2 * t);
};
export function surface(width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  return canvas;
}
export function shape(ctx, color, path) {
  ctx.fillStyle = color;
  ctx.fill(new Path2D(path));
}
export function box(ctx, color, x, y, width, height) {
  ctx.fillStyle = color;
  ctx.fillRect(x, y, width, height);
}
export function line(ctx, color, width, points) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  ctx.beginPath();
  for (const [index, [x, y]] of points.entries()) {
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();
}
export function label(ctx, text, x, y, size, color, family = "Georgia", align = "left") {
  ctx.fillStyle = color;
  ctx.font = `${size}px ${family}`;
  ctx.textAlign = align;
  ctx.fillText(text, x, y);
}
export function grain(ctx, width, height, count, tint) {
  let seed = 57483;
  const next = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  ctx.fillStyle = tint;
  for (let i = 0; i < count; i++) ctx.fillRect(next() * width, next() * height, 1 + next() * 3, 1);
}
export function roomArt() {
  const canvas = surface(W, H);
  const ctx = canvas.getContext("2d");
  const light = ctx.createRadialGradient(730, 320, 26, 730, 340, 630);
  light.addColorStop(0, "#f3bf78");
  light.addColorStop(.52, "#976242");
  light.addColorStop(1, "#292332");
  box(ctx, light, 0, 0, W, H);
  grain(ctx, W, H, 29000, "#19172432");
  // Carved window recess: arch, paper moon, and mullions.
  shape(ctx, "#442b2a", "M493 495V209Q493 46 671 46Q845 46 845 209V495Z");
  shape(ctx, "#2c3541", "M513 482V210Q513 67 671 67Q825 67 825 210V482Z");
  shape(ctx, "#ebc688", "M732 129C689 118 663 145 666 179C670 219 718 226 738 193C713 207 691 184 698 158C704 139 721 131 732 129Z");
  for (const [x, y] of [[581,154],[628,200],[780,220],[597,286],[746,299],[684,273],[789,144]]) {
    line(ctx,"#efd8aa",2,[[x-3,y],[x+3,y]]);
    line(ctx,"#efd8aa",2,[[x,y-3],[x,y+3]]);
  }
  box(ctx, "#513136", 508, 253, 321, 15);
  box(ctx, "#513136", 661, 70, 13, 413);
  box(ctx, "#825744", 477, 477, 387, 15);
  return canvas;
}
export function shelvesArt() {
  const canvas = surface(W, H);
  const ctx = canvas.getContext("2d");
  for (const left of [5, 918]) {
    box(ctx, "#403033", left, 118, 347, 441);
    for (let r = 0; r < 4; r++) {
      const y = 134 + r * 102;
      box(ctx, "#563b3a", left + 18, y, 310, 86);
      for (let i = 0; i < 14; i++) {
        const x = left + 22 + i * 22, h = 28 + (i * 19 + r * 27) % 54;
        box(ctx, ["#3f3338","#785050","#a16950","#666052","#655154"][i % 5], x, y + 83 - h, 16, h);
        if (i % 3 === 1) box(ctx, "#dfa87370", x + 2, y + 91 - h, 12, 2);
      }
      box(ctx, "#a07151", left + 12, y + 84, 318, 3);
    }
  }
  grain(ctx, W, H, 10000, "#e6bc8750");
  ctx.clearRect(351, 0, 565, H);
  ctx.clearRect(0, 0, W, 117);
  ctx.clearRect(0, 560, W, H - 560);
  return canvas;
}
export function personArt(role) {
  const canvas = surface(254, 415), ctx = canvas.getContext("2d");
  const librarian = role === "linh";
  const coat = librarian ? "#39434b" : "#34474a";
  shape(ctx,"#111722","M42 405L61 244Q64 204 101 191L110 163Q80 146 79 106Q77 63 96 47Q124 17 173 44Q203 70 183 109L194 128L174 135L177 157L156 172L156 193Q204 207 215 267L230 405Z");
  if (librarian) shape(ctx,"#111722","M95 91Q25 81 51 42Q68 19 98 43L116 63Z");
  else shape(ctx,"#111722","M80 101Q59 54 113 36Q141 26 180 45L179 75Q125 57 80 101Z");
  shape(ctx,coat,"M51 401L69 248Q73 216 103 199L133 226L157 197Q190 208 207 267L220 401Z");
  shape(ctx,"#7d6152","M81 277L95 223L129 246L153 222L164 262L129 254L94 278Z");
  shape(ctx,"#e0ae77","M180 150L176 159L155 173L153 190L145 190L149 169Z");
  line(ctx,"#b58457",2,[[86,103],[88,82],[104,60],[124,51],[153,52]]);
  line(ctx,"#9f825f",1.5,[[162,201],[185,221],[199,258],[209,310]]);
  line(ctx,"#6c7069",1.5,[[79,298],[70,348],[67,398]]);
  box(ctx,"#d9a271",165,106,7,2);
  return canvas;
}
export function counterArt() {
  const canvas = surface(W, H), ctx = canvas.getContext("2d");
  shape(ctx,"#392832","M215 484L1060 484L1149 529L1103 704H173L150 529Z");
  shape(ctx,"#8e5944","M215 476L1060 476L1149 520L150 520Z");
  box(ctx,"#c48958",150,520,999,8);
  for (let y=547; y<701; y+=19) {
    line(ctx, "#a5704d55", 2, [[178,y],[395,y-3],[621,y+2],[921,y-2],[1110,y]]);
  }
  return canvas;
}
export function bookArt() {
  const canvas = surface(305, 161), ctx = canvas.getContext("2d");
  shape(ctx,"#102d2e","M19 21L260 4L297 36L277 141L44 155L8 129Z");
  shape(ctx,"#d9bc88","M33 117L278 101L277 134L43 148L15 126Z");
  shape(ctx,"#4b7868","M19 21L260 4L297 36L278 111L43 131L8 110Z");
  shape(ctx,"#98b89a","M26 29L254 13L283 39L269 101L49 119L18 106Z");
  for (const [x,y] of [[85,82],[133,41],[191,68],[225,49]]) box(ctx,"#213d3d",x,y,5,5);
  line(ctx,"#315450",2,[[87,84],[135,43],[193,70],[227,51]]);
  box(ctx,"#f3d49c",163,82,90,29);
  label(ctx,"DB-104",171,104,21,"#243634","Arial");
  return canvas;
}
export function scannerArt() {
  const canvas = surface(140, 175), ctx = canvas.getContext("2d");
  shape(ctx,"#141923","M14 164H129V151H91L83 70L120 44L100 18L53 29L33 60L53 84L62 151H14Z");
  shape(ctx,"#564444","M46 57L65 36L99 29L107 43L76 60Z");
  line(ctx,"#e4a873",2,[[55,50],[69,36],[100,30]]);
  return canvas;
}
