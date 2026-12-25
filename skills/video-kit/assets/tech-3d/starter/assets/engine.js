// Bộ dựng 3D của kit tech-3d (tầng 1: giữ cố định). Không chứa câu chuyện, nhân vật hay màu của phim nào.
// Mọi hàm chỉ phụ thuộc thời điểm `t`: không đồng hồ, không số ngẫu nhiên, không trạng thái tích luỹ.
import * as T from "../three.module.js";
import { TL } from "./timeline.js";
export { T, TL };

export const W = 1920, H = 1080;
export const { sin, cos, PI, min, max, abs, floor } = Math;

// ---------- số và nhịp
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const mix = (a, b, k) => a + (b - a) * k;
export const smooth = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
export const rnd = (i) => { const s = sin(i * 127.1 + 11.7) * 43758.5453; return s - floor(s); }; // giả ngẫu nhiên theo chỉ số
export const seg = (t, start, dur = 0.6) => smooth((t - start) / dur);                            // 0 → 1 từ `start`
export const pop = (t, start, dur = 0.55) => {                                                    // 0 → 1 có nảy
  const x = clamp((t - start) / dur);
  if (x <= 0 || x >= 1) return x;
  const c = 1.9;
  return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2;
};
export const along = (points, k) => {                                                             // điểm trên đường gấp khúc
  const n = points.length - 1, x = clamp(k) * n, i = min(floor(x), n - 1);
  return v3(...[0, 1, 2].map((j) => mix(points[i][j], points[i + 1][j], x - i)));
};

// ---------- khớp lời: hình đổi đúng lúc từ được đọc
const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
export const lineStart = (id) => TL.lines[id].t0;
export const lineEnd = (id) => TL.lines[id].t1;
export const word = (id, text, nth = 0) => {
  const hit = TL.lines[id].words.filter((x) => norm(x[0]).includes(norm(text)))[nth];
  if (!hit) throw Error(`không thấy từ "${text}" (lần ${nth + 1}) trong câu ${id}`);
  return hit[1];
};
export const loudness = (id, t) => { const l = TL.lines[id]; return l.env?.[floor((t - l.t0) * 30)] || 0; }; // 0..1, để nhép miệng

// ---------- bộ vẽ
const glCanvas = document.createElement("canvas");
glCanvas.width = W; glCanvas.height = H;
const R = new T.WebGLRenderer({ canvas: glCanvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: true });
R.setSize(W, H, false);
R.shadowMap.enabled = true;
R.shadowMap.type = T.PCFShadowMap; // PCFSoftShadowMap đã bị three bỏ: cảnh báo của nó làm hỏng `check --strict`
R.toneMapping = T.NoToneMapping;   // ACES chạy ở hậu kỳ

// Môi trường phản chiếu: phòng tối có vài hộp đèn mềm, nhờ nó bề mặt nhựa và kim loại có vệt sáng.
const studio = (() => {
  const s = new T.Scene();
  const softbox = (x, y, z, w, h, color, power) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(color).multiplyScalar(power), side: T.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  s.add(new T.Mesh(new T.SphereGeometry(50, 32, 16), new T.MeshBasicMaterial({ color: "#16303d", side: T.BackSide })));
  softbox(0, 18, 4, 16, 8, "#fff4e0", 9);
  softbox(-18, 6, 8, 5, 16, "#9fe8ff", 4);
  softbox(18, 5, 2, 4, 14, "#ffc27a", 4);
  softbox(0, 4, -20, 26, 3, "#bfe9ff", 2.5);
  softbox(0, -15, 0, 40, 40, "#0a1b24", 1);
  return new T.PMREMGenerator(R).fromScene(s, 0.03).texture;
})();

// ---------- vật liệu
const cache = {};
const once = (key, make) => cache[key] || (cache[key] = make());
export const mat = (color, o = {}) => once("m" + color + JSON.stringify(o), () =>
  new T.MeshPhysicalMaterial({ color, roughness: 0.42, metalness: 0, clearcoat: 0.35, clearcoatRoughness: 0.3, ...o }));
// Vật phát sáng. Vàng nhạt cháy thành trắng sau hậu kỳ: muốn ra hổ phách thì đưa màu cam đậm hơn (ví dụ #ff8f12).
export const glow = (color, power = 2.5) => once("g" + color + power, () =>
  new T.MeshStandardMaterial({ color: "#000", emissive: color, emissiveIntensity: power, roughness: 0.6 }));
export const glass = (color = "#bfefff", opacity = 0.16) =>
  new T.MeshPhysicalMaterial({ color, transparent: true, opacity, roughness: 0.06, clearcoat: 1, envMapIntensity: 2.2, depthWrite: false, side: T.DoubleSide });

// ---------- hình khối (có lưu lại để dùng chung)
export const v3 = (x, y, z) => new T.Vector3(x, y, z);
export const box = (w, h, d, r = 0.08) => once("b" + [w, h, d, r], () => { // hộp bo cạnh: cạnh bo bắt sáng, hộp vuông trông rẻ tiền
  r = min(r, w / 2.01, h / 2.01, d / 2.01);
  const e = r * 0.6, c = r - e, a = w / 2 - r, b = h / 2 - r, s = new T.Shape();
  s.moveTo(-a, -b - c); s.lineTo(a, -b - c); s.quadraticCurveTo(a + c, -b - c, a + c, -b);
  s.lineTo(a + c, b); s.quadraticCurveTo(a + c, b + c, a, b + c);
  s.lineTo(-a, b + c); s.quadraticCurveTo(-a - c, b + c, -a - c, b);
  s.lineTo(-a - c, -b); s.quadraticCurveTo(-a - c, -b - c, -a, -b - c);
  const g = new T.ExtrudeGeometry(s, { depth: d - 2 * e, bevelEnabled: true, bevelThickness: e, bevelSize: e, bevelSegments: 3, curveSegments: 5 });
  g.translate(0, 0, -(d / 2 - e));
  return g;
});
export const cylinder = (top, bottom, h, n = 40) => once("c" + [top, bottom, h, n], () => new T.CylinderGeometry(top, bottom, h, n));
export const sphere = (r, n = 40) => once("s" + [r, n], () => new T.SphereGeometry(r, n, floor(n * 0.6)));
export const capsule = (r, l) => once("p" + [r, l], () => new T.CapsuleGeometry(r, l, 6, 16));
export const torus = (r, tube, n = 80) => once("t" + [r, tube, n], () => new T.TorusGeometry(r, tube, 14, n));
export const lathe = (points, n = 40) => new T.LatheGeometry(points.map((q) => new T.Vector2(...q)), n);

export const add = (parent, geometry, material, x = 0, y = 0, z = 0, shadow = true) => {
  const m = new T.Mesh(geometry, material);
  m.position.set(x, y, z);
  if (shadow && !material.transparent) m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
};
export const group = (parent, x = 0, y = 0, z = 0) => { const g = new T.Group(); g.position.set(x, y, z); parent.add(g); return g; };
export const scale = (obj, k) => { k = max(k, 0.0001); obj.scale.setScalar(k); obj.visible = k > 0.001; return obj; };
// Nhiều bản của một khối (đám đông, dãy đèn, thành phố): each((d, i) => { d.position.set(...); return màu? }).
export const many = (parent, geometry, material, n, place) => {
  const m = new T.InstancedMesh(geometry, material, n), d = new T.Object3D();
  m.castShadow = m.receiveShadow = true; m.frustumCulled = false; parent.add(m);
  m.each = (fn) => {
    for (let i = 0; i < n; i++) {
      d.position.set(0, 0, 0); d.rotation.set(0, 0, 0); d.scale.setScalar(1);
      const color = fn(d, i);
      if (d.scale.x < 0.001) d.scale.setScalar(0.0001);
      d.updateMatrix(); m.setMatrixAt(i, d.matrix);
      if (color) m.setColorAt(i, color);
    }
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  };
  if (place) m.each(place);
  return m;
};

// ---------- chữ và hình vẽ dán lên vật (màn hình, biển hiệu, tờ giấy)
export const FONT = "Quicksand";
export const text = (x, s, px, py, size, color, align = "center", weight = 700) => {
  x.font = `${weight} ${size}px ${FONT}`; x.textAlign = align; x.textBaseline = "middle"; x.fillStyle = color; x.fillText(s, px, py);
};
export const drawing = (w, h, paint) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const x = c.getContext("2d"); paint(x, w, h);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  t.redraw = (again) => { x.clearRect(0, 0, w, h); again(x, w, h); t.needsUpdate = true; };
  return t;
};
export const panel = (parent, w, h, texture, x, y, z, light = 0) => add(parent, new T.PlaneGeometry(w, h),
  light ? new T.MeshStandardMaterial({ color: "#000", emissive: "#fff", emissiveMap: texture, emissiveIntensity: light, roughness: 0.4 })
        : new T.MeshStandardMaterial({ map: texture, roughness: 0.6 }), x, y, z);

// ---------- phim trường: trời, sàn, đèn chính, bụi sáng. Đổi mọi màu qua tham số.
export function stage(o = {}) {
  const s = new T.Scene();
  s.environment = studio; s.environmentIntensity = o.env ?? 0.55;
  const horizon = new T.Color(o.horizon || "#14465a"), zenith = new T.Color(o.zenith || "#06131c");
  s.fog = new T.Fog(horizon, o.fogNear ?? 28, o.fogFar ?? 90);
  s.sky = new T.Mesh(new T.SphereGeometry(400, 48, 32), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false,
    uniforms: { a: { value: horizon }, b: { value: zenith }, g: { value: new T.Color(o.halo || "#2b8a96") }, gp: { value: o.haloPower ?? 0 } },
    vertexShader: "varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `varying vec3 p;uniform vec3 a,b,g;uniform float gp;
      void main(){vec3 n=normalize(p);float h=clamp(n.y*2.2,0.,1.);vec3 c=mix(a,b,pow(h,.6));float f=max(0.,-n.z/max(.001,length(n.xz)));
      c+=g*gp*.62*smoothstep(0.,.22,n.y)*(1.-smoothstep(.2,.75,n.y))*pow(f,2.5);gl_FragColor=vec4(c,1.);}`,
  }));
  s.add(s.sky);
  s.floor = add(s, new T.CircleGeometry(300, 64), new T.MeshPhysicalMaterial({ color: o.floor || "#12303d", roughness: 0.5, metalness: 0.1, clearcoat: 0.4, clearcoatRoughness: 0.65 }));
  s.floor.rotation.x = -PI / 2; s.floor.castShadow = false;
  const key = s.key = new T.DirectionalLight(o.key || "#fff0d8", o.keyPower ?? 3.2);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  const e = o.shadowSize || 16;
  Object.assign(key.shadow.camera, { left: -e, right: e, top: e, bottom: -e, near: 1, far: 120 });
  key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; key.shadow.radius = 5;
  s.add(key, key.target);
  // Bóng đổ chỉ phủ quanh điểm này: cảnh rộng thì gọi lại theo chỗ máy quay đang nhìn.
  s.aim = (x, y = 0, z = 0, dx = 8, dy = 16, dz = 9) => { key.position.set(x + dx, y + dy, z + dz); key.target.position.set(x, y, z); key.target.updateMatrixWorld(); };
  s.aim(0);
  s.add(new T.HemisphereLight(o.skyLight || "#9fdcf0", o.groundLight || "#0c2029", o.fill ?? 0.7));
  s.lamp = (color, power, x, y, z, reach = 30) => { const l = new T.PointLight(color, power, reach, 1.8); l.position.set(x, y, z); s.add(l); return l; };
  const n = 260, p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { p[i * 3] = (rnd(i) - 0.5) * 70; p[i * 3 + 1] = rnd(i + 0.3) * 18 + 0.4; p[i * 3 + 2] = (rnd(i + 0.6) - 0.5) * 50; }
  const dust = new T.BufferGeometry(); dust.setAttribute("position", new T.BufferAttribute(p, 3));
  s.dust = new T.Points(dust, new T.PointsMaterial({ color: o.dust || "#bff3ff", size: 0.05, transparent: true, opacity: 0.5, depthWrite: false }));
  s.add(s.dust);
  return s;
}

// ---------- máy quay
export const camera = new T.PerspectiveCamera(35, W / H, 0.1, 900);
export const FX = { blur: 0, focus: 12, dof: 1, bloom: 0.13, exposure: 1.08 };
// Khoá máy quay: [giây, vị trí x,y,z, nhìn x,y,z, góc]. Hai khoá cách nhau hơn 20 đơn vị theo x thì lia nhanh kèm nhoè.
export function fly(t, keys) {
  let i = 0;
  while (i < keys.length - 1 && t >= keys[i + 1][0]) i++;
  const a = keys[i], b = keys[min(i + 1, keys.length - 1)], raw = b === a ? 0 : clamp((t - a[0]) / (b[0] - a[0]));
  const dir = Math.sign(b[1] - a[1]), far = abs(b[1] - a[1]) > 20;
  const near = raw < 0.5 ? a : b, slide = raw < 0.5 ? dir * 9 * (raw * 2) ** 3 : -dir * 9 * (2 - raw * 2) ** 3;
  const q = (j) => (far ? (near[j] ?? 35) + (j === 1 || j === 4 ? slide : 0) : mix(a[j] ?? 35, b[j] ?? 35, smooth(raw)));
  FX.blur = far ? dir * (1 - abs(raw * 2 - 1)) ** 2 * 0.16 : 0;
  camera.position.set(q(1) + sin(t * 0.31) * 0.12, q(2) + sin(t * 0.43) * 0.08, q(3) + cos(t * 0.27) * 0.1); // thở nhẹ, không đứng chết
  camera.fov = q(7); camera.lookAt(q(4), q(5), q(6)); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  FX.focus = camera.position.distanceTo(v3(q(4), q(5), q(6)));
}

// ---------- hậu kỳ: quầng sáng nhiều mức, xoá phông theo chiều sâu, nhoè khi lia, ACES, tối góc, hạt mịn
const target = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, ...o });
const main = target(W, H, { samples: 4 });
main.depthTexture = new T.DepthTexture(W, H); main.depthTexture.type = T.UnsignedIntType;
const LEVELS = 6, down = [], up = [];
for (let i = 0; i < LEVELS; i++) { down.push(target(W >> (i + 1), H >> (i + 1))); up.push(target(W >> (i + 1), H >> (i + 1))); }
const flat = new T.Scene(), flatCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2));
quad.frustumCulled = false; flat.add(quad);
const filter = (uniforms, body) => new T.ShaderMaterial({
  uniforms, depthTest: false, depthWrite: false,
  vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: "varying vec2 v;" + body,
});
const tex = () => ({ value: null }), num = (value) => ({ value });
const shrink = filter({ a: tex(), p: { value: new T.Vector2() } }, `uniform sampler2D a;uniform vec2 p;
  vec3 s(vec2 o){return min(texture2D(a,v+o*p).rgb,vec3(14.));}
  void main(){vec3 r=s(vec2(0.))*.25;r+=(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.125;
  r+=(s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,2))+s(vec2(0,-2)))*.0625;gl_FragColor=vec4(r,1.);}`);
const grow = filter({ a: tex(), b: tex(), p: { value: new T.Vector2() } }, `uniform sampler2D a,b;uniform vec2 p;
  void main(){vec3 r=vec3(0.);for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){float k=(x==0?2.:1.)*(y==0?2.:1.)/16.;r+=texture2D(a,v+vec2(x,y)*p*1.2).rgb*k;}
  gl_FragColor=vec4(texture2D(b,v).rgb*.55+r*.75,1.);}`);
const finish = filter({ a: tex(), d: tex(), b1: tex(), b2: tex(), bl: tex(), foc: num(10), dof: num(1), bk: num(0.1), ex: num(1), t: num(0), mb: num(0), nf: { value: new T.Vector2(0.1, 900) } },
  `uniform sampler2D a,d,b1,b2,bl;uniform float foc,dof,bk,ex,t,mb;uniform vec2 nf;
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
  vec3 aces(vec3 x){x*=.62;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  void main(){float z=texture2D(d,v).x*2.-1.;float L=2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));float c=clamp((abs(L-foc)/foc-.28)*1.5,0.,1.)*dof;
  vec3 s=texture2D(a,v).rgb,m=texture2D(b1,v).rgb,n=texture2D(b2,v).rgb;vec3 r=c<.5?mix(s,m,c*2.):mix(m,n,(c-.5)*2.);
  if(abs(mb)>.002){r=vec3(0.);for(int i=0;i<20;i++)r+=texture2D(b1,v+vec2((float(i)/19.-.5)*mb,0.)).rgb;r/=20.;}
  r=mix(r,texture2D(bl,v).rgb,bk)*ex;vec2 q=v-.5;r*=1.-dot(q,q)*.75;r=aces(r);r=pow(r,vec3(1./2.2));r+=(h(v)-.5)*.018;gl_FragColor=vec4(r,1.);}`);
const pass = (material, to) => { quad.material = material; R.setRenderTarget(to); R.render(flat, flatCam); };
export function render(scene, t) {
  R.setRenderTarget(main); R.render(scene, camera);
  for (let i = 0; i < LEVELS; i++) {
    const u = shrink.uniforms; u.a.value = i ? down[i - 1].texture : main.texture; u.p.value.set(1 / (W >> i), 1 / (H >> i)); pass(shrink, down[i]);
  }
  for (let i = LEVELS - 2; i >= 0; i--) {
    const u = grow.uniforms; u.a.value = i === LEVELS - 2 ? down[LEVELS - 1].texture : up[i + 1].texture; u.b.value = down[i].texture;
    u.p.value.set(1 / (W >> (i + 2)), 1 / (H >> (i + 2))); pass(grow, up[i]);
  }
  const u = finish.uniforms;
  u.a.value = main.texture; u.d.value = main.depthTexture; u.b1.value = down[0].texture; u.b2.value = down[1].texture; u.bl.value = up[0].texture;
  u.foc.value = FX.focus; u.dof.value = FX.dof; u.bk.value = FX.bloom; u.ex.value = FX.exposure; u.t.value = t % 7; u.mb.value = FX.blur;
  pass(finish, null);
  return glCanvas;
}

// ---------- chữ phủ lên hình (vẽ sau hậu kỳ nên luôn nét). `k` = độ hiện 0..1, thường lấy từ seg().
export const out = document.getElementById("film");
export const ctx = out.getContext("2d");
const PLATE = "rgba(6,20,29,.86)";
const faded = (k, paint) => { if (k <= 0.01) return; ctx.save(); ctx.globalAlpha = clamp(k); paint(); ctx.restore(); };
const plate = (x, y, w, h, r, color) => { ctx.fillStyle = color; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); };
export const project = (p) => { const q = p.clone().project(camera); return [((q.x + 1) * W) / 2, ((1 - q.y) * H) / 2, q.z]; };
export const title = (s, x, y, size, k = 1, color = "#fff", align = "center") => faded(k, () => {
  ctx.shadowColor = "rgba(3,12,18,.85)"; ctx.shadowBlur = size * 0.35; text(ctx, s, x, y, size, color, align);
});
// Nhãn có dây dẫn tới một điểm 3D; tự giữ trong khung và tránh vùng phụ đề.
export const label = (point, s, k = 1, { color = "#f6ecd9", size = 40, dx = 0, dy = -70, sub } = {}) => faded(k, () => {
  const [x, y, z] = project(point);
  if (z > 1) return;
  ctx.font = `700 ${size}px ${FONT}`; let w = ctx.measureText(s).width;
  if (sub) { ctx.font = `700 ${size * 0.68}px ${FONT}`; w = max(w, ctx.measureText(sub).width); }
  const h = size * 1.55 + (sub ? size * 0.9 : 0), X = clamp(x + dx, w / 2 + 60, W - w / 2 - 60), Y = clamp(y + dy * k, 96 + h / 2, 940 - h / 2);
  if (abs(dy) > 50) {
    ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(X, Y); ctx.stroke();
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, 6, 0, 7); ctx.fill();
  }
  plate(X - w / 2 - 26, Y - h / 2, w + 52, h, 16, PLATE); plate(X - w / 2 - 26, Y - h / 2, 9, h, [16, 0, 0, 16], color);
  text(ctx, s, X + 4, Y - (sub ? size * 0.42 : 0) + 2, size, color);
  if (sub) text(ctx, sub, X + 4, Y + size * 0.55, size * 0.68, "#d6e6ea");
});
export const chip = (s, x, y, k, { color = "#f6ecd9", size = 42, align = "left" } = {}) => faded(k, () => {
  ctx.font = `700 ${size}px ${FONT}`; const w = ctx.measureText(s).width + 64;
  if (align === "center") x -= w / 2;
  x -= (1 - clamp(k)) * 40;
  plate(x, y - size * 0.85, w, size * 1.7, size * 0.4, PLATE);
  ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x + 26, y, 8, 0, 7); ctx.fill(); text(ctx, s, x + 46, y + 2, size, "#fff", "left");
});
// Dòng nguồn: mọi số liệu và sự kiện thật trên hình phải có dòng này.
export const source = (s, k) => faded(k * 0.92, () => { ctx.shadowColor = "#04121a"; ctx.shadowBlur = 10; text(ctx, s, W - 56, 60, 27, "#c9dde2", "right", 500); });
