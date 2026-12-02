import * as THREE from "./three.module.js";
import {directedModel} from "./news-spatial-art.js";

const slots = [...document.querySelectorAll("[data-spatial]")];
const timeline = window.__timelines.news;
const renderer = new THREE.WebGLRenderer({alpha:true, antialias:true, preserveDrawingBuffer:true});
renderer.setSize(700, 420);
renderer.setClearColor(0x122133, 0);
const camera = new THREE.PerspectiveCamera(35, 700/420, .1, 60);
const clamp = value => Math.max(0,Math.min(1,value));
function block(group,color,width,height,depth,x,y,z,wireframe=false) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(width,height,depth),
     new THREE.MeshStandardMaterial({color,roughness:.62,wireframe}));
  mesh.position.set(x,y,z);
  group.add(mesh);
  return mesh;
}

function track(group, points) {
  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  group.add(new THREE.Line(geometry, new THREE.LineBasicMaterial({color:0x64dcd0})));
}

function snapshotModel(group, commit) {
  const catalog = new THREE.Mesh(new THREE.CylinderGeometry(.74,.74,1.18,32),
    new THREE.MeshStandardMaterial({color:0x3a9db1,roughness:.55}));
  catalog.position.set(-2.25,.58,0);
  group.add(catalog);
  for (const y of [.30,.60,.90]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.745,.021,7,32),
      new THREE.MeshBasicMaterial({color:0x8cdae7}));
    ring.rotation.x = Math.PI/2;
    ring.position.set(-2.25,y,0);
    group.add(ring);
  }
  const files = [];
  const paths = [];
  for (let i=0;i<3;i++) {
    const z = -1.52 + i*1.44;
    const file = block(group,i===2 ? 0x6363b5 : 0x33788b,1.19,.11,.94,2.02,.21,z);
    for (const marker of [-.27,0,.27]) {
      block(group,0x9cdbdd,.12,.04,.64,2.02+marker,.28,z);
    }
    files.push(file);
    const line = [new THREE.Vector3(-1.49,.18,0),new THREE.Vector3(.18,.18,0),
      new THREE.Vector3(.18,.18,z),new THREE.Vector3(1.38,.18,z)];
    if (commit ? i===2 : i!==2) {
      paths.push(new THREE.CatmullRomCurve3(line,false,"catmullrom",0));
      track(group,line);
    }
  }
  return {files,paths,commit};
}

function editorModel(group) {
  const panel = new THREE.Group();
  panel.position.set(-.42,1.26,-.78);
  group.add(panel);
  block(panel,0x244760,4.75,2.75,.17,0,0,0);
  block(panel,0x355c7a,.98,2.23,.07,-1.78,-.16,.14);
  for (let row=0;row<6;row++) {
    block(panel,row===2?0x7cddd5:0x527699,2.7-row%3*.53,.095,.044,.44,.77-row*.35,.15);
  }
  const overlay = new THREE.Group();
  group.add(overlay);
  block(overlay,0x497fb6,2.55,1.49,.09,0,0,0);
  for (let row=0;row<3;row++) block(overlay,0x9bc6ec,1.75-row*.26,.085,.05,0,.42-row*.40,.068);
  const cursor = block(group,0xa4ffe4,.052,.27,.035,0,0,0);
  return {overlay,cursor};
}

function setup(slot) {
 const model=slot.dataset.spatial;
 const scene=new THREE.Scene();
 scene.add(new THREE.HemisphereLight(0xd6efff,0x3c4265,2.35));
 const lamp=new THREE.DirectionalLight(0xecfbff,3.4);
 lamp.position.set(-4,8,7);scene.add(lamp);
 const group=new THREE.Group();scene.add(group);
 const directed = directedModel(model, group, block, slot.dataset.spatialPlan);
 if (!directed) block(scene,0x1e354e,9,.20,5,0,-.24,0);
 const units=[];
 let story;
 if(directed){
  // Position is calculated from the playhead by the authored model.
 }else if(model==="snapshot-files" || model==="commit-catalog"){
  story=snapshotModel(group,model==="commit-catalog");
 }else if(model==="editor-surfaces"){
  story=editorModel(group);
 }else if(model==="hardware-cutaway"){
  block(group,0x397eae,5.1,2.3,2.4,0,1.04,0,true);
  for(let i=0;i<4;i++) units.push(block(group,i%2?0x656ad9:0x38aeac,4.2,.16,1.82,0,.21+i*.51,0));
  for(let i=0;i<9;i++) block(group,0x899dd0,.17,.23,.27,-2+i*.47,.47,1.35);
 }else if(model==="layer-stack"){
  for(let i=0;i<4;i++) units.push(block(group,0x427559+i*0x151526,5.3-i*.55,.18,3.1-i*.39,0,.24+i*.48,0));
 }else{
  for(let i=0;i<3;i++){
   units.push(block(group,[0x2b9297,0x5861a4,0x855c9b][i],1.34,1.3+i*.24,1.4,-2.35+i*2.35,.65+i*.12,0));
  }
  block(scene,0x61cabd,5,.07,.06,0,.07,.12);
 }
 const token=new THREE.Mesh(new THREE.SphereGeometry(.14,16,16),new THREE.MeshBasicMaterial({color:0x8de5ed}));
 scene.add(token);
 const target=slot.querySelector("canvas").getContext("2d");
 return {slot,model,scene,group,units,token,target,story,directed};
}
const shots=slots.map(setup);

function storyMovement(shot, local, duration) {
  const {story, model, group, token} = shot;
  if (model==="editor-surfaces") {
    const show = clamp(local / Math.min(1.35,duration*.62));
    story.overlay.position.set(.65+.62*show,1.22+.22*show,.06+.87*show);
    story.cursor.position.set(-.55+.48*Math.sin(local*1.6),.98,.0);
    token.visible = false;
    group.rotation.y = .045*Math.sin(local*.7);
    camera.position.set(2.85,3.3,12.1);
    camera.lookAt(0,1.2,0);
    return;
  }
  const phase = local/1.75;
  const route = story.paths[Math.floor(phase)%story.paths.length];
  token.position.copy(route.getPoint(phase%1));
  token.position.y += .12;
  token.visible = true;
  // A snapshot highlights two referenced files; a commit highlights only the new third file.
  story.files.forEach((file,index) => {
    const active=story.commit ? index===2 : index===Math.floor(phase)%2;
    file.material.emissive.setHex(active ? 0x206653 : 0x000000);
    file.material.emissiveIntensity=active ? .48+.48*(phase%1) : 0;
  });
  group.rotation.y = .04*Math.sin(local*.67);
  camera.position.set(.75,7.2,9.1);
  camera.lookAt(0,.45,0);
}

function paint(){
 const t=timeline.time();
 for(const shot of shots){
  const offset=Number(shot.slot.dataset.time), duration=Number(shot.slot.dataset.length);
  if(t<offset||t>=offset+duration) continue;
  const local=t-offset, f=clamp(local/Math.min(2.25,duration*.8));
  if (shot.directed) shot.directed(local/duration,camera,shot.token);
  else if (shot.story) storyMovement(shot,local,duration);
  else {
   const angle=.14*Math.sin(local*.68);
   const cameraPose=shot.model==="hardware-cutaway" ? [6.6+angle,3.4,10] :
      shot.model==="layer-stack" ? [-2.9,7,10.5] : [2.8+angle,7.1,11];
  camera.position.set(...cameraPose);
  camera.lookAt(0,.85,0);
  shot.group.rotation.y=angle;
  shot.units.forEach((unit,j)=>{
   const exposed=clamp(f*1.42-j*.12);
   unit.scale.set(1,.18+.82*exposed,1);
  });
   shot.token.position.set(-2.65+5.3*((local/2.75)%1),shot.model==="spatial-flow"?.20:1.13,1.66);
  }
  renderer.render(shot.scene,camera);
  shot.target.clearRect(0,0,700,420);
  shot.target.drawImage(renderer.domElement,0,0);
 }
}
timeline.eventCallback("onUpdate",paint);
paint();
