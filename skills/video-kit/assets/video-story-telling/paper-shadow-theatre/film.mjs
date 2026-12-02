import * as THREE from "three";
import {
  W, H, ink, night, ochre, jade, lerp, clamp, soften, surface, shape, box, line, label, grain,
  roomArt, shelvesArt, personArt, counterArt, bookArt, scannerArt,
} from "./art.mjs";

const sceneCanvas = document.querySelector("#room");
const proofCanvas = document.querySelector("#proof");
const pen = proofCanvas.getContext("2d");
const renderer = new THREE.WebGLRenderer({canvas: sceneCanvas, alpha: false, antialias: true});
renderer.setSize(W, H, false);
renderer.setClearColor(night);
const scene = new THREE.Scene();
const distance = 1500;
const camera = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / distance) * 180 / Math.PI, W / H, 1, 3000);

function panel(art, depth) {
  const texture = new THREE.CanvasTexture(art);
  texture.colorSpace = THREE.SRGBColorSpace;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(art.width, art.height), new THREE.MeshBasicMaterial({
    map: texture, transparent: true, depthWrite: false, toneMapped: false,
  }));
  mesh.renderOrder = depth;
  scene.add(mesh);
  return mesh;
}

function place(mesh, x, y, size = 1, flip = false) {
  const scale = size * (distance - mesh.renderOrder) / distance;
  mesh.scale.set((flip ? -1 : 1) * scale, scale, 1);
  mesh.position.set((x - W / 2) * scale / size, (H / 2 - y) * scale / size, mesh.renderOrder);
}

for (const [layer, depth] of [[roomArt(),-335],[shelvesArt(),-155],[counterArt(),32]]) {
  place(panel(layer, depth), W/2, H/2);
}
const librarian = panel(personArt("linh"), -10);
const visitor = panel(personArt("an"), 10);
const lamp = panel(scannerArt(), 45);
const armsArt = surface(W,H), arms = armsArt.getContext("2d");
const armLayer = panel(armsArt, 58);
place(armLayer,W/2,H/2);
const volume = panel(bookArt(), 61);

function sleeve(color, shoulder, wrist) {
  const [sx,sy] = shoulder, [wx,wy] = wrist;
  const dy = wx > sx ? 12 : 17;
  shape(arms, color, `M${sx-8} ${sy-16} Q${(sx+wx)/2} ${sy+dy} ${wx} ${wy-5} L${wx+1} ${wy+17} Q${(sx+wx)/2} ${sy+dy+45} ${sx-8} ${sy+18}Z`);
  shape(arms, "#b68363", `M${wx-13} ${wy-5}Q${wx} ${wy-15} ${wx+17} ${wy-3}L${wx+19} ${wy+7}Q${wx+4} ${wy+18} ${wx-13} ${wy+13}Z`);
}

function drawRoom(local, isHandoff) {
  const sway = soften(local / 6);
  camera.position.set(isHandoff ? lerp(23,-30,sway) : lerp(-37,15,sway), 8, distance);
  camera.lookAt(isHandoff ? 12 : -16, 0, 0);
  camera.zoom = isHandoff ? 1.05 : lerp(1.0,1.045,sway);
  camera.updateProjectionMatrix();
  place(librarian, 413, 339 + Math.sin(local*1.12)*2, .90);
  place(visitor, 920, 365 - Math.sin(local*1.1)*2, 1.04, true);
  place(lamp, 693, 449, .73);
  const bookX = isHandoff ? lerp(576,815,soften((local-1.1)/3.85)) : lerp(526,646,soften(local/2.52));
  const bookY = isHandoff ? lerp(501,466,soften((local-2)/3)) : 496;
  place(volume, bookX, bookY, .62);
  arms.clearRect(0,0,W,H);
  const letGo = isHandoff ? soften((local-4.75)/.65) : 0;
  const reach = isHandoff ? soften((local-1.5)/3.1) : 0;
  sleeve("#39434b", [463,375], [lerp(bookX-58,491,letGo),lerp(bookY+23,478,letGo)]);
  sleeve("#35484d", [869,386], [lerp(864,bookX+35,reach),lerp(501,bookY+34,reach)]);
  const scan = isHandoff ? 0 : Math.max(0,1-Math.abs(local-2.52)/.27);
  if (scan) {
    line(arms,`rgba(210,255,207,${scan*.75})`,3,[[678,414],[653,472]]);
    line(arms,`rgba(172,238,187,${scan*.5})`,9,[[678,414],[653,472]]);
  }
  armLayer.material.map.needsUpdate = true;
  renderer.render(scene,camera);
  return {bookX, bookY};
}

const paper = surface(W,H);
const flat = paper.getContext("2d");
const paperLight = flat.createRadialGradient(640,330,80,640,330,712);
paperLight.addColorStop(0,"#efcf97");
paperLight.addColorStop(.7,"#d2a877");
paperLight.addColorStop(1,"#935f47");
box(flat,paperLight,0,0,W,H);
grain(flat,W,H,36000,"#47263833");
const route = [[267,135],[208,135],[208,400],[255,400]];
const cumulative = [0,59,324,371];
const arrival = 4.8;
function routePoint(progress) {
  const length = clamp(progress)*cumulative.at(-1);
  const segment = length <= cumulative[1] ? 0 : length <= cumulative[2] ? 1 : 2;
  const fraction = (length-cumulative[segment])/(cumulative[segment+1]-cumulative[segment]);
  return route[segment].map((component,i)=>lerp(component,route[segment+1][i],fraction));
}

function drawProof(local) {
  pen.drawImage(paper,0,0);
  box(pen,"#66423466",263,209,828,333);
  box(pen,"#f3d9a4",255,200,828,336);
  box(pen,"#213b39",267,88,205,93);
  label(pen,"DB-104",288,142,42,"#f6ddab","Arial");
  label(pen,"Sách",287,253,34,ink);
  line(pen,"#99734e",2,[[284,270],[1051,270]]);
  const columns = [280,554,856];
  for (const [i,text] of ["Mã bản","Nhan đề","Tình trạng"].entries()) label(pen,text,columns[i]+8,302,23,"#604734","Arial");
  const rows = [["DB-101","Mây đêm","Còn sách"],["DB-104","Bầu trời","Còn sách"],["DB-112","Bầu trời","Đang mượn"]];
  const reached = local >= arrival;
  for (const [idx,row] of rows.entries()) {
    const y=345+idx*55;
    if(idx===1 && reached) {
      box(pen,"#b0c4a0",254,375,829,53);
      const pulse = Math.exp(-(local-arrival)*4);
      box(pen,`rgba(255,246,192,${pulse*.40})`,254,375,829,53);
      box(pen,"#37786a",254,375,4,53);
    }
    for (const [j,text] of row.entries()) label(pen,text,columns[j]+8,y+9,29,idx===1 ? "#294e43" : ink,"Arial");
    line(pen,"#b68f66",1,[[280,y+27],[1051,y+27]]);
  }
  if(local>=2.85) {
    line(pen,reached ? "#307361" : "#507765",reached ? 3 : 2,route);
    if (!reached) {
      const [x,y]=routePoint((local-2.85)/(arrival-2.85));
      pen.beginPath();
      pen.arc(x,y,6,0,Math.PI*2);
      pen.fillStyle="#254f49";
      pen.fill();
    }
  }
  return {reached, phase:local<2.85 ? "waiting" : reached ? "arrived" : "moving"};
}

export function draw(time) {
  const isProof = time >= 6 && time < 12;
  sceneCanvas.hidden = isProof;
  proofCanvas.hidden = !isProof;
  if (isProof) return {mode:"2d", ...drawProof(time-6)};
  return {mode:"layered-3d", ...drawRoom(time>=12 ? time-12 : time,time>=12)};
}
