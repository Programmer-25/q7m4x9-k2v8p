import * as THREE from 'three';
import { makeHuman } from './human.js';
import { materials } from './materials.js';
import { cam, place, lerp, smooth, easeInOut, range, shake, V } from './anim.js';

export const DURATION = 29.49;
export const CAPTIONS = [
  [0.0, 'IF YOU NEVER SLEEP...'], [2.0, 'YOUR BRAIN STARTS TO STRUGGLE'],
  [3.5, 'AFTER ONE NIGHT'], [5.0, 'YOUR REACTION TIME SLOWS'],
  [7.0, 'YOUR FOCUS STARTS TO SLIP'], [9.0, 'EVEN SIMPLE TASKS FEEL HARD'],
  [11.0, 'THEN YOUR BRAIN MISREADS THINGS'], [14.0, 'SHADOWS CAN LOOK REAL'],
  [17.2, 'YOUR SENSE OF REALITY CAN SHIFT'], [20.5, 'YOUR BODY NEEDS RECOVERY'],
  [23.2, 'SLEEP HELPS RESET YOUR BRAIN'], [26.0, 'DON’T IGNORE THE WARNING SIGNS', 29.2],
];
export const FADES = [[13.72, 13.9, 14.0, 14.15]];

const M = materials();
const mat = (color, roughness = 0.75, metalness = 0) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness });
const wood = mat(0x68412c), linen = mat(0xd5d0c6), blue = mat(0x183d67);
const dark = mat(0x101a2d), glass = mat(0x142b4d, 0.18, 0.25);
const gold = mat(0xd9a54d, 0.32, 0.55), red = new THREE.MeshBasicMaterial({color:0xff344d});
function box(scene, size, pos, material, bevel = 0) {
  const g = new THREE.BoxGeometry(...size);
  const m = new THREE.Mesh(g, material);
  m.position.set(...pos);
  if (bevel) { const b = new THREE.Mesh(g, material); b.position.copy(m.position); }
  m.castShadow = true; m.receiveShadow = true; scene.add(m); return m;
}
function sphere(scene, radius, pos, material, scale = [1,1,1]) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(radius, 32, 24), material);
  m.position.set(...pos); m.scale.set(...scale); m.castShadow = true; m.receiveShadow = true; scene.add(m); return m;
}
function room(scene, sunrise = false) {
  box(scene, [10,.18,10], [0,-.12,0], mat(0x29364a));
  box(scene, [10,7,.18], [0,3.4,-2.7], mat(sunrise ? 0x607b9b : 0x172944));
  box(scene, [3.2,2.2,.12], [-2.7,3.4,-2.57], glass);
  box(scene, [.08,2.2,.15], [-2.7,3.4,-2.45], gold);
  box(scene, [3.2,.08,.15], [-2.7,3.4,-2.45], gold);
  box(scene, [10,.08,.08], [0,.12,-2.55], wood);
  box(scene, [3.8,.3,4.3], [0,.36,-.25], wood);
  box(scene, [3.65,.34,4.15], [0,.62,-.25], linen);
  box(scene, [1.2,.22,.8], [-.9,.88,-1.45], linen);
  box(scene, [1.2,.22,.8], [.9,.88,-1.45], linen);
  box(scene, [3.55,.2,2.0], [0,.82,.55], blue);
  box(scene, [.22,1.2,.22], [-1.7,.65,-1.95], wood);
  box(scene, [.22,1.2,.22], [1.7,.65,-1.95], wood);
  // warm bedside light
  const lamp = new THREE.PointLight(sunrise ? 0xffd59b : 0x8dbbff, sunrise ? 90 : 28, 7);
  lamp.position.set(2.2,2.1,-1.1); scene.add(lamp);
  return lamp;
}
function clock(scene, pos, scale = 1) {
  const g = new THREE.Group(); g.position.set(...pos); g.scale.setScalar(scale); scene.add(g);
  const face = new THREE.Mesh(new THREE.CylinderGeometry(.38,.38,.13,48), gold); face.rotation.x=Math.PI/2; g.add(face);
  const dial = new THREE.Mesh(new THREE.CircleGeometry(.32,48), linen); dial.position.z=.075; g.add(dial);
  for(let i=0;i<12;i++){const a=i*Math.PI/6; const dot=sphere(scene,.018,[pos[0]+Math.sin(a)*.26*scale,pos[1]+Math.cos(a)*.26*scale,pos[2]+.09*scale],dark); dot.parent.remove(dot); g.add(dot); dot.position.set(Math.sin(a)*.26,Math.cos(a)*.26,.09);}
  const hand1=box(g,[.025,.2,.025],[0,.07,.105],dark); const hand2=box(g,[.19,.025,.025],[.08,-.04,.105],dark);
  return {g,hand1,hand2};
}
function character(scene, position = [0,0,0]) {
  const h=makeHuman('casual'); h.root.position.set(...position); scene.add(h.root); return h;
}
function baseScene(makeStage, sunrise = false) {
  const scene=makeStage({shadowSize:4,sunDir:[-3,6,4],sun:sunrise?2.8:2.1});
  const lamp=room(scene,sunrise); return {scene,lamp};
}
function idle(h,t,extra={}) {
  h.setPose({chest:[Math.sin(t*1.5)*.012,0,0],...extra});
}

function shot1({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,.88,-.2]); h.root.scale.setScalar(1.12); h.root.rotation.x=-Math.PI/2;
  const cl=clock(scene,[2.25,1.2,.2],.9);
  const c=cam(38);
  return {scene,camera:c,update(t){
    cl.hand1.rotation.z=-t*.9; cl.hand2.rotation.z=t*.2;
    const k=smooth(range(t,0,3.2));
    place(c,[lerp(3.4,2.5,k),lerp(3.2,2.7,k),lerp(5.7,4.7,k)],[0,.8,-.3]);
    return {dof:{focus:5,aperture:.003,maxblur:.008},bloom:.3};
  }};
}
function shot2({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,.62,0]); const cl=clock(scene,[2.1,1.4,-.1],.72);
  const c=cam(36);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.2,2.8));
    h.setPose({chest:[-.12*k,0,0],neck:[-.08*k,0,0],head:[-.12*k,0,0],
      lSh:[-.7*k,0,.4*k],rSh:[-.7*k,0,-.4*k],lEl:[-.5*k,0,0],rEl:[-.5*k,0,0]});
    h.setMouth(.15+.65*k);
    cl.hand1.rotation.z=-t*1.5; cl.hand2.rotation.z=t*.7;
    place(c,[lerp(2.7,1.5,k),lerp(2.6,2.0,k),lerp(5.7,4.0,k)],[0,1.35,0]);
    return {dof:{focus:4,aperture:.004,maxblur:.01},bloom:.35};
  }};
}
function shot3({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,0,0]); const cl=clock(scene,[1.0,1.55,0],1.05);
  const c=cam(31);
  const glow=new THREE.PointLight(0xffb55e,0,2); glow.position.set(0,1.5,.7); scene.add(glow);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.1,2.8));
    cl.g.rotation.y=t*.5; cl.hand1.rotation.z=-t*2.8; cl.hand2.rotation.z=t*1.8;
    h.setPose({head:[.12*k,0,.08*k],lSh:[-.25,0,.2],rSh:[-.25,0,-.2],lEl:[-.65*k,0,0],rEl:[-.65*k,0,0]});
    h.setMouth(.25*k); glow.intensity=2.5*k;
    place(c,[lerp(2.2,2.0,k),lerp(2.6,2.35,k),lerp(6.4,5.9,k)],[.35,1.45,0]);
    return {dof:{focus:5.8,aperture:.002,maxblur:.006},bloom:.28};
  }};
}
function shot4({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,0,.15]);
  box(scene,[2.8,.12,1.1],[-.1,1.05,-.8],wood);
  box(scene,[.12,1.1,.12],[-1.3,.5,-.8],wood); box(scene,[.12,1.1,.12],[1.1,.5,-.8],wood);
  box(scene,[1.4,.85,.08],[-.1,1.75,-1.2],dark);
  box(scene,[1.26,.68,.035],[-.1,1.75,-1.14],glass);
  for(let i=0;i<5;i++) box(scene,[.34,.025,.26],[-.8+i*.34,1.12,-.25],linen);
  const c=cam(37);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.2,3.1));
    h.setPose({chest:[.08*k,0,0],head:[.22*k,0,.05],neck:[.12*k,0,0],
      lSh:[-.4,0,.35],rSh:[-.4,0,-.35],lEl:[-.8,0,0],rEl:[-.8,0,0],
      lHip:[.06*Math.sin(t*5),0,0],rHip:[-.06*Math.sin(t*5),0,0]});
    h.setMouth(.08+.25*k);
    place(c,[lerp(2.8,1.5,k),2.4,lerp(5.8,4.2,k)],[-.1,1.25,-.25]);
    return {dof:{focus:4,aperture:.003,maxblur:.009},bloom:.3};
  }};
}
function shot5({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,0,.25]);
  const shadowMat=new THREE.MeshStandardMaterial({color:0x050914,roughness:1});
  const silhouette=new THREE.Group(); scene.add(silhouette);
  const torso=new THREE.Mesh(new THREE.CapsuleGeometry(.34,.65,8,24),shadowMat); torso.position.y=1.2; silhouette.add(torso);
  const head=new THREE.Mesh(new THREE.SphereGeometry(.3,32,24),shadowMat); head.position.y=2.05; silhouette.add(head);
  const arm1=new THREE.Mesh(new THREE.CapsuleGeometry(.11,.7,6,16),shadowMat); arm1.position.set(-.45,1.45,0); arm1.rotation.z=-.35; silhouette.add(arm1);
  const arm2=arm1.clone(); arm2.position.x=.45; arm2.rotation.z=.35; silhouette.add(arm2);
  silhouette.position.set(.5,0,-2.45); silhouette.scale.set(1.15,1.2,1);
  const c=cam(34);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.3,2.7));
    h.setPose({head:[-.15*k,.25*k,0],chest:[-.1*k,0,0],lSh:[-.9*k,0,.6*k],rSh:[-.9*k,0,-.6*k]});
    h.setMouth(.7*k);
    silhouette.scale.y=1.2+.08*Math.sin(t*3);
    place(c,[lerp(2.6,1.0,k),2.3,lerp(5.5,4.1,k)],[.15,1.25,-.5]);
    return {dof:{focus:4,aperture:.004,maxblur:.01},bloom:.4};
  }};
}
function shot6({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,0,0]);
  const redGlow=new THREE.PointLight(0xff314f,0,3); redGlow.position.set(0,1.7,.5); scene.add(redGlow);
  const eyeHalo=new THREE.Mesh(new THREE.TorusGeometry(.23,.025,12,48),new THREE.MeshBasicMaterial({color:0xff334f,transparent:true,opacity:.0}));
  eyeHalo.position.set(0,1.82,.62); scene.add(eyeHalo);
  const c=cam(28);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.2,3.3));
    h.setPose({head:[.02,0,0],neck:[0,0,0]}); h.setMouth(.1+.4*k);
    redGlow.intensity=18*k; eyeHalo.material.opacity=.8*k; eyeHalo.scale.setScalar(.4+k*1.5);
    place(c,[lerp(1.0,.22,k),lerp(2.05,1.8,k),lerp(3.6,2.5,k)],[0,1.82,.2]);
    return {dof:{focus:2.2,aperture:.012,maxblur:.018},bloom:.8};
  }};
}
function shot7({makeStage}) {
  const {scene}=baseScene(makeStage);
  const h=character(scene,[0,0,.2]);
  const papers=[];
  for(let i=0;i<8;i++){const p=box(scene,[.42,.02,.32],[Math.sin(i*3)*1.5,.04,Math.cos(i*2)*1.1],linen);papers.push(p);}
  const c=cam(38);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.1,3.8));
    h.root.rotation.z=.65*k; h.root.position.y=-.45*k;
    h.setPose({chest:[-.25*k,0,0],head:[-.35*k,0,.1],lSh:[-.9*k,0,.45],rSh:[-.9*k,0,-.45],lEl:[-.5,0,0],rEl:[-.5,0,0],drop:-.3*k});
    h.setMouth(.8*k);
    papers.forEach((p,i)=>{p.rotation.z=Math.sin(t*2+i)*.4*k;p.position.y=.04+Math.abs(Math.sin(t*2+i))*.12*k;});
    const s=shake(t,1.5,4);
    place(c,[2.4+s[0],lerp(2.3,1.6,k),lerp(5.7,4.4,k)],[0,1.0,0]);
    return {dof:{focus:4,aperture:.003,maxblur:.009},bloom:.35};
  }};
}
function shot8({makeStage}) {
  const {scene}=baseScene(makeStage,true);
  const h=character(scene,[0,0,0]);
  const c=cam(38);
  return {scene,camera:c,update(t){
    const k=smooth(range(t,.1,3.7));
    h.setPose({head:[-.1*(1-k),0,0],chest:[.06*Math.sin(t*1.4),0,0],lSh:[-.5*(1-k),0,.2],rSh:[-.5*(1-k),0,-.2]});
    h.setMouth(0);
    place(c,[lerp(2.7,1.7,k),lerp(2.4,2.15,k),lerp(5.8,4.7,k)],[0,1.25,0]);
    return {dof:{focus:4,aperture:.003,maxblur:.008},bloom:.45,exposure:1.05};
  }};
}
export const SHOTS=[
 {start:0,end:3.5,build:shot1},
 {start:3.5,end:6.6,build:shot2},
 {start:6.6,end:10.2,build:shot3},
 {start:10.2,end:13.8,build:shot4},
 {start:13.8,end:17.2,build:shot5},
 {start:17.2,end:21.2,build:shot6},
 {start:21.2,end:25.5,build:shot7},
 {start:25.5,end:DURATION+1,build:shot8},
];
