// Dàn nhân vật TUỲ CHỌN (tầng 2). Phim mẫu không dùng tệp này. Chỉ nhập khi câu chuyện thật sự cần người hay một khối năng lượng;
// cần nhân vật khác thì tự dựng bằng các khối của engine.js, đừng ép câu chuyện vào ba thứ có sẵn dưới đây.
import { T, PI, sin, mat, glow, sphere, capsule, lathe, add, group } from "./engine.js";

const BODY = lathe([[0, 0], [0.36, 0], [0.4, 0.05], [0.37, 0.3], [0.26, 0.8], [0.19, 1.02], [0.1, 1.1], [0, 1.1]], 32);

/** Người dáng con cờ, cao chừng 1,6 đơn vị. Trả group kèm left, right (tay, xoay theo z), head, body, idle(t). */
export function person(parent, { shirt = "#5a7fb0", hair = "#2a1a17", skin = "#e0ad82", x = 0, y = 0, z = 0 } = {}) {
  const g = group(parent, x, y, z), body = group(g), head = group(body, 0, 1.34, 0);
  add(body, BODY, mat(shirt));
  add(head, sphere(0.28), mat(skin, { clearcoat: 0, roughness: 0.6 }));
  const cap = add(head, new T.SphereGeometry(0.305, 32, 20, 0, 7, 0, PI * 0.52), mat(hair, { roughness: 0.7 }), 0, 0.02, -0.03);
  cap.rotation.x = -0.38;
  for (const s of [-1, 1]) add(head, sphere(0.034, 16), mat("#1c1412"), s * 0.1, 0.01, 0.265);
  const arm = (s) => {
    const p = group(body, s * 0.24, 0.95, 0);
    add(p, capsule(0.07, 0.42), mat(shirt), s * 0.04, -0.25, 0); add(p, sphere(0.085), mat(skin), s * 0.05, -0.52, 0);
    p.rotation.z = s * 0.28;
    return p;
  };
  Object.assign(g, { left: arm(-1), right: arm(1), head, body });
  g.idle = (t) => { body.scale.y = 1 + sin(t * 2 + x) * 0.008; head.rotation.y = sin(t * 0.7 + x * 2) * 0.15; }; // thở và nhìn quanh
  g.idle(0);
  return g;
}

/** Khối cầu năng lượng có vân chảy và vành quay. Gọi act(t) mỗi khung. */
export function orb(parent, { r = 1, core = "#ff4b3e", vein = "#ff9a1c", rings = 3, x = 0, y = 0, z = 0 } = {}) {
  const g = group(parent, x, y, z);
  const m = new T.ShaderMaterial({
    uniforms: { t: { value: 0 }, a: { value: new T.Color(core) }, b: { value: new T.Color(vein) }, k: { value: 1 } },
    vertexShader: "varying vec3 n,q,e;void main(){q=position;n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);e=normalize(-p.xyz);gl_Position=projectionMatrix*p;}",
    fragmentShader: `varying vec3 n,q,e;uniform float t,k;uniform vec3 a,b;
      float w(vec3 p){float s=0.,m=.5;for(int i=0;i<4;i++){s+=m*(sin(p.x+t)*cos(p.y*1.3-t*.7)+sin(p.z*1.1+t*.6));p=p.zxy*1.9+1.7;m*=.55;}return s*.5+.5;}
      void main(){vec3 d=normalize(q);float f=w(d*2.6+w(d*4.)*1.6),r=1.-abs(dot(normalize(n),normalize(e))),l=pow(1.-abs(fract(f*5.)*2.-1.),7.);
      vec3 c=a*(.22+.35*f);c+=mix(a,b,.75)*l*1.9+mix(a,b,.35)*pow(r,2.4)*3.;gl_FragColor=vec4(c*k,1.);}`,
  });
  add(g, new T.SphereGeometry(r, 64, 40), m).castShadow = false;
  const loops = Array.from({ length: rings }, (_, i) => add(g, new T.TorusGeometry(r * (1.35 + i * 0.24), r * 0.018, 10, 140), glow(i % 2 ? vein : core, 2.6), 0, 0, 0, false));
  g.power = m.uniforms.k; // đổi .value để sáng lên hay tắt đi
  g.act = (t) => {
    m.uniforms.t.value = t * 0.7;
    loops.forEach((q, i) => q.rotation.set(PI / 2 + sin(t * 0.3 + i) * 0.5 + i * 0.4, t * (0.25 + i * 0.12) * (i % 2 ? -1 : 1), i * 0.7));
  };
  g.act(0);
  return g;
}
