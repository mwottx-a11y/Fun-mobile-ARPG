// Procedural low-poly meshes for heroes, monsters, loot and props. Geometries and
// materials are shared and cached to keep mobile draw/alloc costs low.
import * as THREE from 'three';
import { kitModel } from './kits.js';
import { itemModel } from './loot3d.js';

const geoCache = new Map();
const matCache = new Map();
export function geo(key, make) { if (!geoCache.has(key)) geoCache.set(key, make()); return geoCache.get(key); }
export function lambert(color, emissive = 0) {
  const k = `l${color}_${emissive}`;
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshLambertMaterial({ color, emissive, emissiveIntensity: emissive ? 0.6 : 0 }));
  return matCache.get(k);
}
export function basic(color, opacity = 1, additive = false) {
  const k = `b${color}_${opacity}_${additive}`;
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshBasicMaterial({ color, transparent: opacity < 1 || additive, opacity, depthWrite: !(opacity < 1 || additive), blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending }));
  return matCache.get(k);
}

const G = {
  capsule: () => geo('capsule', () => new THREE.CapsuleGeometry(0.33, 0.55, 4, 10)),
  sphere: () => geo('sphere', () => new THREE.SphereGeometry(1, 12, 10)),
  lowSphere: () => geo('lowsphere', () => new THREE.SphereGeometry(1, 7, 5)),
  box: () => geo('box', () => new THREE.BoxGeometry(1, 1, 1)),
  cyl: () => geo('cyl', () => new THREE.CylinderGeometry(1, 1, 1, 8)),
  cone: () => geo('cone', () => new THREE.ConeGeometry(1, 1, 8)),
  oct: () => geo('oct', () => new THREE.OctahedronGeometry(1, 0)),
  ring: () => geo('ring', () => new THREE.RingGeometry(0.85, 1, 32).rotateX(-Math.PI / 2)),
  disc: () => geo('disc', () => new THREE.CircleGeometry(1, 32).rotateX(-Math.PI / 2)),
};
export { G as GEO };

export function part(g, mat, sx, sy, sz, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(g, mat);
  m.scale.set(sx, sy, sz); m.position.set(x, y, z);
  return m;
}

export function setHeroGear(model, weaponItem, offhandItem, rarityHexOf) {
  const u = model.userData;
  if (u.weapon) u.rightHand.remove(u.weapon);
  if (u.offhand) u.leftHand.remove(u.offhand);
  u.weapon = weaponItem ? itemModel(weaponItem.type, rarityHexOf(weaponItem)) : null;
  u.offhand = offhandItem ? itemModel(offhandItem.type, rarityHexOf(offhandItem)) : null;
  if (u.weapon) { u.weapon.rotation.x = 0.4; u.rightHand.add(u.weapon); }
  if (u.offhand) { u.offhand.position.z = 0.1; u.leftHand.add(u.offhand); }
}

// Collapse a group of coloured parts into at most two meshes (lit + unlit) with vertex colours.
// Cuts per-monster draw calls from ~8-12 down to 2 for mobile GPUs.
export const vcLambert = new THREE.MeshLambertMaterial({ vertexColors: true });
export const vcBasic = new THREE.MeshBasicMaterial({ vertexColors: true });
export function mergeGroup(group) {
  group.updateMatrixWorld(true);
  const buckets = {};
  group.traverse((o) => {
    if (!o.isMesh) return;
    const unlit = o.material.isMeshBasicMaterial;
    let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.applyMatrix4(o.matrixWorld);
    const col = o.material.color.clone();
    if (o.material.emissive && o.material.emissiveIntensity) col.lerp(o.material.emissive, 0.35).multiplyScalar(1.25);
    const n = g.attributes.position.count, ca = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { ca[i * 3] = col.r; ca[i * 3 + 1] = col.g; ca[i * 3 + 2] = col.b; }
    const key = o.userData.bucket || (unlit ? 'unlit' : 'lit');
    (buckets[key] || (buckets[key] = [])).push({ pos: g.attributes.position.array, nrm: g.attributes.normal.array, col: ca });
  });
  const out = {};
  for (const k in buckets) {
    const list = buckets[k];
    if (!list.length) continue;
    const total = list.reduce((a, b) => a + b.pos.length, 0);
    const P = new Float32Array(total), N = new Float32Array(total), C = new Float32Array(total);
    let off = 0;
    for (const b of list) { P.set(b.pos, off); N.set(b.nrm, off); C.set(b.col, off); off += b.pos.length; }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    g.setAttribute('color', new THREE.BufferAttribute(C, 3));
    g.computeBoundingSphere();
    out[k] = g;
  }
  return out;
}
export function buildChest() {
  const g = kitModel('chest'), lid = kitModel('chestlid');
  lid.position.set(0, 0.56, -0.36); g.add(lid); g.userData.lid = lid; // hinged at the back
  return g;
}
export function buildPot() { const g = kitModel('pot' + Math.floor(Math.random() * 3)); g.rotation.y = Math.random() * 6.28; return g; }
export function buildShrine(color) {
  const g = kitModel('shrine'), crystal = part(G.oct(), basic(color), 0.3, 0.48, 0.3, 0, 1.95, 0);
  g.add(crystal, part(G.disc(), basic(color, 0.3, true), 1.7, 1, 1.7, 0, 0.05, 0));
  g.userData.crystal = crystal;
  return g;
}
// The travelling merchant: a painted cart, wares, and a goblin who drives a hard bargain.
export function buildMerchant() {
  const g = new THREE.Group(), cart = kitModel('stall'); cart.position.z = -0.9; g.add(cart);
  const lantern = part(G.sphere(), basic(0xffa040, 0.25, true), 0.45, 0.45, 0.45, 1.3, 1.85, -0.5);
  g.add(lantern, part(G.disc(), basic(0xffc860, 0.2, true), 2.8, 1, 2.2, 0, 0.05, -0.4)); g.userData.lantern = lantern;
  return g;
}
