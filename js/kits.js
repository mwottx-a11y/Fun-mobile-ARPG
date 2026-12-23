// Loads the Blender-built dungeon kits (see art/). Each theme is a module of quantised, AO-baked models plus
// floor textures, fetched the first time it is needed; the rest arrive quietly in the background.
import * as THREE from 'three';
import { vcLambert, vcBasic } from './models.js';

const kits = new Map(), pending = new Map();
let retries = 0;
const GLOW_FLOORS = new Set(['hell_a', 'hell_b', 'storm_a', 'abyss_a', 'abyss_b']);
// Needed on every floor: props, the regulars, heroes, and items.
const CORE = ['common', 'mob_common', 'gear_heroes', 'gear_items'];
export const getKit = (id) => kits.get(id);
export const coreReady = () => CORE.every((k) => kits.has(k));
export const loadCore = () => Promise.all(CORE.map(loadKit));

function decode({ index, data }) {
  const bin = atob(data), n = bin.length, bytes = new Uint8Array(n);
  for (let i = 0; i < n; i++) bytes[i] = bin.charCodeAt(i);
  const out = {};
  for (const name in index) {
    out[name] = {};
    for (const key in index[name]) {
      const [off, nv, ni, scale, moves] = index[name][key];
      const q = new Int16Array(bytes.buffer, off, nv * 3), idx = new Uint16Array(bytes.buffer, off + nv * 6, ni), nor = new Int8Array(bytes.buffer, off + nv * 6 + ni * 2, nv * 3), col = new Uint8Array(bytes.buffer, off + nv * 9 + ni * 2, nv * 3);
      const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3);
      for (let i = 0; i < nv * 3; i++) { P[i] = (q[i] / 32000) * scale; N[i] = nor[i] / 120; const c = col[i] / 255; C[i] = c * c; }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3));
      if (moves) { const b = new Int8Array(bytes.buffer, off + nv * 12 + ni * 2, nv * 3), L = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { L[i * 3] = b[i * 3] / 120; L[i * 3 + 1] = b[i * 3 + 1] / 30; L[i * 3 + 2] = b[i * 3 + 2] / 60; } g.setAttribute('limb', new THREE.BufferAttribute(L, 3)); }
      g.setIndex(new THREE.BufferAttribute(idx.slice(), 1)); g.computeBoundingSphere();
      out[name][{ l: 'lit', g: 'unlit', e: 'eyes', a: 'accent' }[key]] = g;
    }
  }
  return out;
}
const loader = new THREE.TextureLoader();
const texture = async (file, srgb) => {
  const t = await loader.loadAsync(new URL(`../assets/${file}.webp`, import.meta.url).href);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
async function floor(name) {
  const [map, normalMap, emissiveMap] = await Promise.all([texture(name, true), texture(name + '_n', false), GLOW_FLOORS.has(name) ? texture(name + '_g', true) : null]);
  // cooler Abyss floors, so its purple residents stand out against them
  return new THREE.MeshLambertMaterial({ color: name.startsWith('abyss') ? 0x9ae0d0 : 0xffffff, map, normalMap, normalScale: new THREE.Vector2(1.1, 1.1), vertexColors: true, ...(emissiveMap ? { emissiveMap, emissive: 0xffffff } : {}) });
}

export function loadKit(id) {
  if (kits.has(id)) return Promise.resolve(kits.get(id));
  if (!pending.has(id)) pending.set(id, (async () => {
    const theme = !CORE.includes(id) && id !== 'mob_title', get = (n) => import(`./kits/${n}.js${retries ? '?r=' + retries : ''}`);
    const [mod, mobs, a, b] = await Promise.all([get(id), theme ? get('mob_' + id) : null, theme ? floor(id + '_a') : null, theme ? floor(id + '_b') : null]);
    const kit = { models: decode(mod), mobs: mobs && decode(mobs), floorA: a, floorB: b };
    kits.set(id, kit); return kit;
  })().catch((e) => { retries++; throw e; }).finally(() => pending.delete(id)));
  return pending.get(id);
}

// One standalone copy of a kit model (chests, shrines, the merchant's cart).
export function kitModel(name, id = 'common') {
  const g = new THREE.Group(), m = kits.get(id).models[name];
  if (m.lit) g.add(new THREE.Mesh(m.lit, vcLambert));
  if (m.unlit) g.add(new THREE.Mesh(m.unlit, vcBasic));
  return g;
}
