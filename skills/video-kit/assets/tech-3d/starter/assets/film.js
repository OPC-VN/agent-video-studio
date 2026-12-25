// Điều khiển phim (tầng 1): nối cảnh, chuyển cảnh, phụ đề; trả timeline để index.html đăng ký với HyperFrames.
// Dùng: export default film([["mo", canhMo], ["ket", canhKet]], { transition: "iris" });
// Mỗi cảnh là hàm trả { scene, act(t), overlay(t)? }; `t` là giây của cả phim, giờ vào cảnh lấy từ TL.scenes.
import { W, H, TL, FX, FONT, clamp, smooth, render, ctx } from "./engine.js";

const DEFAULT_FX = { ...FX };
const SPLIT = 0.6; // giây chuyển cảnh

// Cắt phụ đề theo dấu câu; câu dài cắt ở khoảng 58 ký tự, không cắt giữa cụm ghi ở TL.keep.
function subtitles() {
  const cues = [];
  for (const line of Object.values(TL.lines)) {
    let cur = [];
    const chars = () => cur.map((x) => x[0]).join(" ").length;
    const flush = () => { if (cur.length) cues.push({ from: cur[0][1], text: cur.map((x) => x[0]).join(" "), who: line.who }); cur = []; };
    const inside = (i) => {
      const at = line.words.slice(0, i + 1).map((x) => x[0]).join(" ").length;
      return (TL.keep || []).some((p) => { const j = line.text.indexOf(p); return j >= 0 && at > j && at < j + p.length; });
    };
    line.words.forEach((w, i) => {
      cur.push(w);
      let rest = 0; // số ký tự còn lại tới dấu câu kế tiếp
      for (const q of line.words.slice(i + 1)) { rest += q[0].length + 1; if (/[.,!?:]$/.test(q[0])) break; }
      if (/[.!?]$/.test(w[0]) || (/[,:]$/.test(w[0]) && chars() + rest > 50)) flush();
      else if (((chars() > 34 && chars() + rest > 62) || chars() > 58) && rest > 9 && !inside(i)) flush();
    });
    flush();
    if (cues.length) cues[cues.length - 1].to = line.t1 + 0.25;
  }
  cues.forEach((c, i) => { c.to ??= cues[i + 1].from; });
  return cues;
}

const TRANSITIONS = {
  cut: null,
  fade: (k, a, b) => { a(); ctx.save(); ctx.globalAlpha = smooth(k); b(); ctx.restore(); },
  iris: (k, a, b, color) => { // vòng sáng mở từ tâm
    a();
    const r = smooth(k) * 1150;
    ctx.save(); ctx.beginPath(); ctx.arc(W / 2, H / 2, r, 0, 7); ctx.clip(); b(); ctx.restore();
    ctx.save(); ctx.strokeStyle = "#f4fffc"; ctx.lineWidth = 10 * (1 - k) + 2; ctx.shadowColor = color; ctx.shadowBlur = 50;
    ctx.beginPath(); ctx.arc(W / 2, H / 2, r, 0, 7); ctx.stroke(); ctx.restore();
  },
};

/** transition: "iris" | "fade" | "cut" | hàm (k, vẽCảnhCũ, vẽCảnhMới, màu) tự viết. speakers: {mã: [tên, màu]} để gắn tên người nói. */
export function film(scenes, { transition = "iris", accent = "#4fe3b8", speakers = {} } = {}) {
  const starts = scenes.map(([id]) => { if (!(id in TL.scenes)) throw Error(`timeline.js thiếu cảnh "${id}"`); return TL.scenes[id]; });
  const built = [], cues = subtitles(), sub = document.getElementById("subtitle"), who = document.getElementById("speaker"), said = document.getElementById("said");
  const wipe = typeof transition === "function" ? transition : TRANSITIONS[transition];
  const paint = (i, t) => {
    const s = (built[i] ||= scenes[i][1]());
    Object.assign(FX, DEFAULT_FX); // cảnh trước không để lại hiệu ứng cho cảnh sau
    s.act(t);
    ctx.drawImage(render(s.scene, t), 0, 0);
    s.overlay?.(t);
  };
  const draw = (t) => {
    let i = 0;
    starts.forEach((s, j) => { if (t >= s) i = j; });
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.clearRect(0, 0, W, H);
    const k = i && wipe ? clamp((t - starts[i]) / SPLIT) : 1;
    if (k < 1) wipe(k, () => paint(i - 1, t), () => paint(i, t), accent); else paint(i, t);
    const open = Math.min(clamp(t / 0.6), clamp((TL.dur - t) / 0.8));
    if (open < 1) { ctx.fillStyle = `rgba(3,10,15,${1 - open})`; ctx.fillRect(0, 0, W, H); }
    const c = cues.find((q) => t >= q.from - 0.04 && t < q.to - 0.04), speaker = c && speakers[c.who];
    sub.style.visibility = c ? "visible" : "hidden";
    if (c && said.textContent !== c.text) said.textContent = c.text;
    who.style.display = speaker ? "inline" : "none";
    if (speaker) { who.textContent = speaker[0]; who.style.background = speaker[1]; }
  };
  let ready = false;
  const clock = { t: 0 }, tl = gsap.timeline({ paused: true });
  tl.to(clock, { t: TL.dur, duration: TL.dur, ease: "none", onUpdate: () => ready && draw(clock.t) }, 0);
  // Trả timeline NGAY: đăng ký muộn thì engine tua mà phim đứng yên. Chữ trên canvas cần font, nên vẽ khi font đã nạp.
  Promise.all([700, 500].map((w) => document.fonts.load(`${w} 50px ${FONT}`, "Tiếng Việt"))).then(() => { ready = true; draw(clock.t); });
  return tl;
}
