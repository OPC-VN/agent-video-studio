import * as THREE from "./three.module.js";

const mint = 0x60ead4;
const indigo = 0x8eafff;
const amber = 0xffc879;
const background = 0x233953;
const ease = (t, a, b) => {
  const f = Math.max(0, Math.min(1, (t-a)/(b-a)));
  return f*f*(3-2*f);
};

function screen(box, group, color, x, y, z) {
  box(group, color, 3.8, 2.4, .12, x, y, z);
  box(group, 0x142b43, 3.56, 2.12, .024, x, y, z+.07);
}

function board(box, group, color, x, y, z) {
  const body = box(group, color, 1.02, .10, .88, x, y, z);
  for (let i=0; i<3; i++) box(group, 0xbce8eb, .10, .03, .55, x-.25+i*.24, y+.06, z);
  return body;
}

function line(group, points, color) {
  const geometry = new THREE.BufferGeometry().setFromPoints(points.map(p => new THREE.Vector3(...p)));
  const stroke = new THREE.Line(geometry, new THREE.LineBasicMaterial({color}));
  group.add(stroke);
  return stroke;
}

function archive(group, box) {
  const archive = new THREE.Group();
  group.add(archive);
  const slots = [];
  for (let i=0;i<3;i++) {
    const slice = new THREE.Group();
    archive.add(slice);
    slice.position.y = -.15+i*.66;
    box(slice, i===2 ? 0x416582 : background, 4.55, .14, 2.62, 0, 0, 0);
    board(box,slice,mint,-1.33,.14,0);
    board(box,slice,indigo,0,.14,0);
    if (i>0) board(box,slice,amber,1.33,.14,0);
    slots.push(slice);
  }
  const ribbon = line(group,[[-2.56,-.19,1.51],[-2.56,1.76,1.51],[-2.42,1.60,1.51]],mint);
  return (t, camera, token) => {
    archive.rotation.y = -.27 + ease(t,.08,.5)*.36;
    slots.forEach((slice,i) => {
      slice.position.y = -.12+i*(.3 + .63*ease(t,.08+i*.07,.52+i*.06));
      slice.position.z = i===2 ? .63*ease(t,.41,.81) : 0;
    });
    token.position.set(-2.56,-.10+1.76*ease(t,.19,.66),1.51);
    ribbon.visible=t>.18;
    camera.position.set(4.1-2.2*ease(t,0,1),4.7,9.15);
    camera.lookAt(0,1.01,0);
  };
}

function commitRegister(group, box) {
  box(group,background,5.3,.18,2.5,0,-.18,0);
  const gateL = box(group,amber,.3,1.70,.34,-.40,.87,0);
  const gateR = box(group,amber,.3,1.70,.34,.40,.87,0);
  const tray = new THREE.Group();
  group.add(tray);
  board(box,tray,0x55818b,1.24,.11,-.45);
  board(box,tray,0x55818b,2.08,.15,.42);
  const arriving = new THREE.Group();
  group.add(arriving);
  const chip = board(box,arriving,amber,0,.2,0);
  const mark = line(group,[[1.20,1.03,.75],[1.50,.72,.75],[2.29,1.40,.75]],mint);
  const rail = line(group,[[-2.62,.12,.55],[-.52,.12,.55],[.8,.12,.55],[2.48,.12,.55]],indigo);
  return (t,camera,token) => {
    const commit=ease(t,.31,.63);
    arriving.position.set(-2.15+3.6*ease(t,.08,.72),.83-.68*ease(t,.47,.78),.58);
    gateL.position.y=.87-commit*.37;
    gateR.position.y=.87+commit*.37;
    chip.material.color.setHex(t<.59 ? amber : mint);
    mark.visible=t>.66;
    token.visible=false;
    rail.visible=t>.13;
    camera.position.set(-5.1+1.8*ease(t,.1,.86),3.8,8.25);
    camera.lookAt(0,.43,0);
  };
}

function cutaway(group,box) {
  const layers = [new THREE.Group(),new THREE.Group(),new THREE.Group()];
  layers.forEach(layer => group.add(layer));
  screen(box,layers[0],indigo,0,0,0);
  box(layers[0],0x3e5480,.82,1.86,.04,-1.22,0,.10);
  for (let i=0;i<4;i++) box(layers[0],i===1 ? mint : indigo,1.15+i%2*.59,.075,.028,.39,.62-i*.39,.11);
  box(layers[1],0x7b62a6,2.65,1.43,.08,.20,.18,0);
  for (let i=0;i<3;i++) box(layers[1],0xe0c4ff,1.4-i*.22,.08,.03,.25,.51-i*.33,.061);
  const dot = new THREE.Mesh(new THREE.RingGeometry(.18,.23,32),
    new THREE.MeshBasicMaterial({color:mint,side:THREE.DoubleSide}));
  layers[2].add(dot);
  return (t,camera,token) => {
    const depth=ease(t,.19,.65);
    layers[0].position.set(-.62*depth,0,-.66*depth);
    layers[1].position.set(.69*depth,.28*depth,.85*depth);
    layers[2].position.set(-.21+ease(t,.47,.88)*1.70,-.55+ease(t,.50,.88)*.66,1.23+depth*.5);
    dot.scale.setScalar(.9+.24*Math.sin(t*22));
    token.visible=false;
    group.rotation.y=.12+.50*depth-.24*ease(t,.73,1);
    camera.position.set(1.25,3.0,9.25-1.15*ease(t,.12,.68));
    camera.lookAt(0,0,0);
  };
}

const spatialModels = {"archive-snapshots":archive, "commit-register":commitRegister, "gpui-cutaway":cutaway};

function placeAt(point, track, time) {
  let end = track.findIndex(pose => pose[0] >= time);
  end = Math.max(1, end < 0 ? track.length - 1 : end);
  const before = track[end - 1], after = track[end];
  const f = ease(time, before[0], after[0]);
  point.set(...before.slice(1).map((value,index) => value + (after[index + 1] - value) * f));
}

function authoredModel(input, group) {
  const meshes = input.models.map(model => {
    const [a,b,c] = model.size;
    let geometry;
    if (model.kind === "box") geometry = new THREE.BoxGeometry(a,b,c);
    else if (model.kind === "cylinder") geometry = new THREE.CylinderGeometry(a,a,b,32);
    else geometry = new THREE.TorusGeometry(a,b,12,48);
    const material = new THREE.MeshStandardMaterial({color:model.color,roughness:.58,metalness:.06});
    const mesh = new THREE.Mesh(geometry, material);
    mesh.rotation.y = model.rotation_y;
    group.add(mesh);
    return mesh;
  });
  return (time,camera,token) => {
    token.visible = false;
    meshes.forEach((mesh,index) => placeAt(mesh.position,input.models[index].poses,time));
    placeAt(camera.position,input.camera,time);
    camera.lookAt(...input.look_at);
  };
}

export function directedModel(model, group, box, plan) {
  if (model === "authored-layout") return authoredModel(JSON.parse(plan),group);
  return spatialModels[model]?.(group,box);
}
