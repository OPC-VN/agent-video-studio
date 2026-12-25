// CẢNH CỦA PHIM (tầng 2: để tự do). Đây là phim mẫu 24 giây về bộ nhớ đệm: xem cách gọi bộ dựng, rồi XOÁ và viết cảnh mới.
// Đừng giữ lại quầy, kho hay xe chở: chúng chỉ có nghĩa với đề bài này.
import {
  T, v3, sin, PI, abs, floor, mix, smooth, rnd, seg, pop, word, lineStart, lineEnd,
  mat, glow, box, cylinder, torus, add, group, scale, many, drawing, panel, text, along, stage, fly, FX, title, label, chip,
} from "./engine.js";
import { film } from "./film.js";

// Màu có nghĩa: xanh = dữ liệu, cam = chờ đợi, trắng ngà = bộ xử lý.
const DATA = "#5ad1ff", WAIT = "#ff8a3c", IVORY = "#f5eee0", WOOD = "#8a5a3c", NIGHT = { horizon: "#3b2f5c", zenith: "#0d0b1f", floor: "#2a2444", halo: "#ff9d6b", haloPower: 0.7 };

const cube = (parent, x = 0, y = 0, z = 0) => { const g = group(parent, x, y, z); add(g, box(0.5, 0.5, 0.5, 0.09), mat("#2b7fa8")); add(g, box(0.3, 0.3, 0.52, 0.05), glow(DATA, 1.6)); return g; };

function desk(scene) { // bộ xử lý là con chip trên bàn thợ
  const g = group(scene);
  add(g, box(4.2, 0.22, 2.2, 0.08), mat(WOOD), 0, 1.3, 0);
  for (const x of [-1.8, 1.8]) for (const z of [-0.8, 0.8]) add(g, cylinder(0.09, 0.07, 1.25), mat("#5d3a26"), x, 0.62, z);
  const chipBody = group(g, 0, 1.43, 0);
  add(chipBody, box(1.5, 0.22, 1.5, 0.08), mat("#22262f", { roughness: 0.3, metalness: 0.5 }), 0, 0.1, 0);
  for (let i = 0; i < 24; i++) { const side = i % 4, k = (floor(i / 4) - 2.5) * 0.23; add(chipBody, box(side < 2 ? 0.1 : 0.2, 0.05, side < 2 ? 0.2 : 0.1, 0.02), mat("#d9b36a", { metalness: 0.9, roughness: 0.25 }), side < 2 ? k : (side === 2 ? -0.84 : 0.84), 0.04, side < 2 ? (side ? 0.84 : -0.84) : k); }
  const face = panel(chipBody, 1.1, 1.1, drawing(256, 256, (x) => { x.fillStyle = "#22262f"; x.fillRect(0, 0, 256, 256); text(x, "CPU", 128, 132, 84, IVORY); }), 0, 0.215, 0);
  face.rotation.x = -PI / 2;
  const ring = add(chipBody, torus(1.02, 0.035), glow(WAIT, 2.5), 0, 0.24, 0, false); ring.rotation.x = PI / 2;
  return { g, ring };
}

function warehouse(scene, x) { // kho: dãy kệ cao với hàng trăm khối dữ liệu
  const g = group(scene, x, 0, -2);
  for (let r = 0; r < 5; r++) add(g, box(9, 0.16, 1.4, 0.05), mat("#4a4470"), 0, 0.5 + r * 1.35, 0);
  for (const px of [-4.4, 0, 4.4]) add(g, box(0.2, 7, 1.4, 0.06), mat("#3a355c"), px, 3.4, 0);
  many(g, box(0.62, 0.62, 0.62, 0.1), mat("#3f7f9f"), 5 * 11, (d, i) => {
    const row = floor(i / 11), col = i % 11;
    d.position.set((col - 5) * 0.78 + (col > 5 ? 0.12 : -0.12), 0.9 + row * 1.35, rnd(i) * 0.2);
    d.scale.setScalar(rnd(i + 0.4) > 0.12 ? 1 : 0);
    return new T.Color("#4aa6cf").lerp(new T.Color("#7b6bd0"), rnd(i + 0.8));
  });
  return g;
}

function far() { // cảnh 1: kho ở xa, mỗi lần lấy là một chuyến đi
  const s = stage({ ...NIGHT, fogFar: 120 }), { ring } = desk(s);
  warehouse(s, 34);
  s.lamp("#ffd9a0", 40, 0, 5, 2, 14); s.lamp(DATA, 90, 34, 7, 4, 26);
  const road = add(s, box(33, 0.05, 1.3, 0.02), mat("#4b4076"), 17, 0.03, 2.4); road.castShadow = false;
  many(s, box(0.7, 0.03, 0.08, 0.01), glow("#ffd9a0", 1.2), 18, (d, i) => { d.position.set(1.5 + i * 1.85, 0.08, 2.4); }).castShadow = false;
  const cart = group(s, 0, 0, 2.4);
  add(cart, box(1.3, 0.18, 0.9, 0.06), mat(IVORY), 0, 0.42, 0);
  const wheels = [-0.42, 0.42].flatMap((x) => [-0.42, 0.42].map((z) => { const w = add(cart, cylinder(0.2, 0.2, 0.12), mat("#2a2a34"), x, 0.22, z); w.rotation.x = PI / 2; return w; }));
  const load = cube(cart, 0, 0.78, 0), go = word("l1", "kho") - 0.4, arrive = lineStart("l2") - 0.3, back = lineEnd("l2") + 0.6;
  return {
    scene: s,
    act(t) {
      const k = t < arrive ? smooth((t - go) / (arrive - go)) : 1 - smooth((t - arrive - 0.5) / (back - arrive - 0.5)), x = mix(2.6, 29, k);
      cart.position.x = x; wheels.forEach((w) => { w.rotation.y = -x / 0.2; });
      cart.position.y = abs(sin(x * 2)) * 0.03;
      scale(load, t > arrive ? pop(t, arrive, 0.4) : 0);
      ring.scale.setScalar(1 + 0.05 * sin(t * 6)); ring.material = glow(WAIT, 2 + sin(t * 6));
      s.aim(x);
      fly(t, [[0, -3, 3.6, 8, 0, 1.3, 0, 34], [go, -1, 4, 10, 1.4, 1.4, 0, 36], [go + 1.6, 9, 4.6, 15, 14, 2, 0, 38], [arrive, 22, 4.4, 14, 31, 3, 0, 40], [arrive + 0.8, 22, 4.4, 14, 30, 2.8, 0, 40], [back, -2, 4.6, 12, 2, 1.4, 0, 38]]);
    },
    overlay(t) {
      label(v3(0, 1.9, 0), "Bộ xử lý", seg(t, 0.9) * (1 - seg(t, go + 0.6)), { color: IVORY });
      label(v3(34, 7.4, -2), "Kho dữ liệu chính", seg(t, arrive - 1.2) * (1 - seg(t, arrive + 1.2)), { color: DATA });
      chip("Đang chờ…", 90, 130, seg(t, lineStart("l2") + 0.5), { color: WAIT, size: 50 });
    },
  };
}

function near() { // cảnh 2: một kệ nhỏ ngay cạnh tay
  const s = stage({ ...NIGHT, horizon: "#59456f", keyPower: 3.6 }), { ring } = desk(s);
  s.aim(1); s.lamp("#ffd9a0", 60, -1, 5, 3, 16);
  const shelf = group(s, 3.6, 0, -0.2);
  for (const y of [0.9, 1.75, 2.6]) add(shelf, box(1.9, 0.12, 0.9, 0.05), mat(WOOD), 0, y, 0);
  for (const x of [-0.9, 0.9]) add(shelf, box(0.12, 2.9, 0.9, 0.05), mat("#6d452d"), x, 1.45, 0);
  const slots = [0, 1, 2, 3].map((i) => [-0.45 + (i % 2) * 0.9, 1.21 + floor(i / 2) * 0.85, 0.05]);
  const stock = slots.map(([x, y, z]) => cube(shelf, x, y, z));
  const show = word("l3", "kệ") - 0.3, use = lineStart("l4") + 0.4, BEAT = 0.62;
  return {
    scene: s,
    act(t) {
      scale(shelf, pop(t, show, 0.7));
      stock.forEach((c, i) => { // từng khối nhảy sang bàn rồi về, nhanh và đều: đối lập với chuyến xe dài
        scale(c, pop(t, show + 0.4 + i * 0.12));
        const cycle = (t - use - i * BEAT) / BEAT, turn = cycle % 4, live = cycle > 0 && turn < 1, hop = live ? 1 - abs(turn * 2 - 1) : 0, k = smooth(hop);
        c.position.set(...along([slots[i], [-1.8, 3, 0.6], [-3.4, 2.05, 0.3]], k).toArray());
        c.rotation.y = k * PI;
      });
      const busy = t > use; ring.material = glow(busy ? DATA : WAIT, busy ? 3 : 2); ring.scale.setScalar(busy ? 1 + 0.06 * abs(sin(((t - use) / BEAT) * PI)) : 1);
      fly(t, [[lineStart("l3") - 0.8, -3, 4.2, 9.5, 0.6, 1.5, 0, 36], [show + 0.8, 1, 3.6, 9, 1.9, 1.7, 0, 36], [use, 1.4, 3.3, 8.2, 1.7, 1.8, 0, 36], [lineEnd("l4") + 1.6, 3.2, 4.4, 11, 1.7, 1.9, 0, 36]]);
      FX.dof = 0.8;
    },
    overlay(t) {
      label(v3(3.6, 3, 0), "Bộ nhớ đệm", seg(t, word("l3", "đệm") - 0.2), { color: DATA, size: 46 });
      title("Hay dùng thì để gần", 960, 150, 84, seg(t, lineEnd("l4") - 0.2));
    },
  };
}

export default film([["far", far], ["near", near]], { transition: "iris", accent: DATA });
