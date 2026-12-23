// Renders a dungeon floor from its Blender kit: baked floor textures, modular walls, liquids with banks and
// bridges, furniture, pools of light, drifting particles and the way down. Everything is instanced, and only
// the instances near the hero are submitted.
import * as THREE from 'three';
import { TS } from './dungeon.js';
import { GEO, basic, vcLambert, vcBasic } from './models.js';
import { getKit, kitModel } from './kits.js';
import { ROOMS } from './data/rooms.js';
import { rand, chance, dist2, pick } from './util.js';

const TORCH_LIGHTS = 3, TEX = 12; // world units covered by one floor texture

// Two-colour lighting per theme: a warm or bright key against a contrasting ambient.
export const LIGHT = {
  crypt: { sky: 0x9a94e0, ground: 0x4a3a58, hemi: 1.5, dir: 0xffd8a8, dirI: 1.0, hero: 0xffc080, heroI: 26 },
  caves: { sky: 0x70d0e0, ground: 0x6a4a38, hemi: 1.75, dir: 0xffd8a0, dirI: 1.6, hero: 0xffb060, heroI: 26 },
  nest: { sky: 0xb090f0, ground: 0x3a4a30, hemi: 1.8, dir: 0xe0ffc0, dirI: 1.2, hero: 0xe8d0ff, heroI: 22 },
  frozen: { sky: 0x90b8f8, ground: 0x48608a, hemi: 1.35, dir: 0xffe0d0, dirI: 1.0, hero: 0xffc890, heroI: 24 },
  hell: { sky: 0x8a70c8, ground: 0x902a10, hemi: 1.8, dir: 0xffb070, dirI: 1.4, hero: 0xff9850, heroI: 26 },
  storm: { sky: 0x80a8f0, ground: 0x4a3828, hemi: 1.45, dir: 0xffd8a0, dirI: 1.0, hero: 0xffe0a8, heroI: 22 },
  swamp: { sky: 0x70d8d0, ground: 0x5a5a30, hemi: 1.8, dir: 0xfff0a8, dirI: 1.5, hero: 0xf0e8a0, heroI: 22 },
  abyss: { sky: 0xb0a8f0, ground: 0x501860, hemi: 1.6, dir: 0xb0f0ff, dirI: 1.2, hero: 0xd0b0ff, heroI: 24 },
};
// Models that cast light: [colour, height, pool size]
const GLOW = {
  candelabra: [0xffa848, 1.4, 5], altar: [0xffa848, 1.6, 7], angel: [0xffa848, 1.6, 3], cauldron: [0xff9030, 1.2, 6], glowcap: [0x30e0c0, 0.8, 4], minecart: [0xffb030, 1, 3],
  eggcluster: [0xa0f050, 0.9, 5], puffs: [0xff70b8, 0.8, 3.5], spidereye: [0xff3050, 1, 3], crystals: [0x60d0ff, 1.2, 5], iceblock: [0x70d8ff, 1, 4], brazier: [0xff8030, 1.6, 7],
  anvil: [0xffa030, 1.2, 3], crucible: [0xff9020, 1.4, 7], coalpile: [0xff5010, 0.6, 3], spikes: [0xff5010, 0.4, 2.5], tesla: [0x50d0ff, 2, 6], boiler: [0xff8a28, 1, 4], console: [0x50d8ff, 1.2, 4], lamp: [0xffd860, 2, 6],
  glowshroom: [0xb8f040, 0.8, 4], witchpot: [0xc060e0, 1.2, 6], frog: [0xb8f040, 1.6, 3.5], deadtree: [0xb8f040, 1.2, 3], crystal: [0xff50e0, 1.2, 5], eyestalk: [0x40f0d8, 1.8, 4], obelisk: [0x40f0d8, 1.2, 4], arch: [0x8040ff, 1.4, 6], books: [0x40f0d8, 1.2, 3], shards: [0x40f0d8, 0.6, 2.5],
  pentacle: [0xff5010, 0.5, 7], runecircle: [0xe050e0, 0.5, 7], floorplate: [0x40c8f0, 0.5, 6], torch: [0xff9038, 1.9, 6.5],
  wt1: { crypt: [0xffb050, 1.4, 5], caves: [0xffb050, 1.8, 6], frozen: [0x70d8ff, 1.4, 4], hell: [0xff6818, 1.2, 7], abyss: [0xff50e0, 1.6, 5] },
  wt2: { crypt: [0xb080ff, 1.8, 6], caves: [0xc060ff, 1.2, 5], nest: [0xa0f050, 1.2, 6], hell: [0xff6818, 1, 8], swamp: [0xb8f040, 1.2, 4], abyss: [0x60f0e0, 1.4, 4] },
  wt3: { caves: [0x30e0c0, 1.5, 4], frozen: [0xffa040, 1.8, 7], storm: [0x50d8ff, 2, 6], swamp: [0xb8f040, 1.4, 4] }, wt4: { hell: [0xff6818, 1, 5], storm: [0x50d8ff, 1.6, 5], abyss: [0xff50e0, 1.8, 5], frozen: [0x60d0ff, 1.2, 5] },
  boss: { crypt: [0xffb050, 2, 12], caves: [0xffa030, 2, 12], nest: [0xa0f050, 2, 12], frozen: [0x60d0ff, 2, 12], hell: [0xff6818, 2, 14], storm: [0x50d8ff, 2, 12], swamp: [0xb8f040, 2, 11], abyss: [0xff50e0, 2, 13] },
};

let dotTex = null;
function dotTexture() {
  if (dotTex) return dotTex;
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.45)'); gr.addColorStop(0.7, 'rgba(255,255,255,0.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  return (dotTex = new THREE.CanvasTexture(c));
}

const PARTICLES = {
  crypt: { color: 0xe8d8b0, n: 110, size: 0.12, vel: [0.15, 0.05, 0.15], opacity: 0.5 },
  caves: { color: 0x70f0d8, n: 80, size: 0.13, vel: [0.2, 0.2, 0.2], opacity: 0.7, additive: true },
  nest: { color: 0xd0f090, n: 120, size: 0.14, vel: [0.25, 0.15, 0.25], opacity: 0.6 },
  frozen: { color: 0xffffff, n: 220, size: 0.16, vel: [0.3, -1.1, 0.3], opacity: 0.85 },
  hell: { color: 0xff8030, n: 180, size: 0.16, vel: [0.3, 1.4, 0.3], opacity: 0.95, additive: true },
  storm: { color: 0x90d8ff, n: 90, size: 0.12, vel: [1.6, 0.6, 1.6], opacity: 0.9, additive: true, jitter: true },
  swamp: { color: 0xe0ff70, n: 80, size: 0.2, vel: [0.5, 0.25, 0.5], opacity: 0.9, additive: true, jitter: true },
  abyss: { color: 0xe090ff, n: 140, size: 0.15, vel: [0.15, 0.6, 0.15], opacity: 0.85, additive: true },
};

// ---- liquids: one small shader, eight personalities. a = deep, b = shallow, c = highlight
const LIQ = {
  water: { a: 0x10283c, b: 0x2a6078, c: 0xa8e0e8, flow: 0.25, glow: 0 }, pool: { a: 0x0a4a52, b: 0x20a8a0, c: 0xb0fff0, flow: 0.2, glow: 0.35 },
  acid: { a: 0x3a5a10, b: 0x90c828, c: 0xf0ff90, flow: 0.35, glow: 0.7 }, icewater: { a: 0x123a68, b: 0x3a88c0, c: 0xffffff, flow: 0.15, glow: 0.1 },
  lava: { a: 0xb82a04, b: 0xff7a14, c: 0xfff080, flow: 0.22, glow: 1 }, shock: { a: 0x0a2a58, b: 0x1c80c8, c: 0xd0ffff, flow: 0.9, glow: 0.8 },
  bog: { a: 0x20301a, b: 0x4e6a2a, c: 0xc0e060, flow: 0.12, glow: 0.05 }, void: { a: 0x0c0420, b: 0x3a1470, c: 0xffc0ff, flow: 0.1, glow: 0.9 },
};
function liquidMaterial(kind, fogColor) {
  const L = LIQ[kind], col = (h) => ({ value: new THREE.Color(h) });
  return new THREE.ShaderMaterial({
    uniforms: { a: col(L.a), b: col(L.b), c: col(L.c), t: { value: 0 }, flow: { value: L.flow }, star: { value: kind === 'void' ? 1 : 0 }, crust: { value: kind === 'lava' ? 1 : 0 }, lum: { value: 1 }, fogC: { value: new THREE.Color(fogColor) }, fogN: { value: 20 }, fogF: { value: 42 } },
    vertexShader: 'attribute float shore; varying vec2 p; varying float s; varying float d; void main(){ p = position.xz; s = shore; vec4 v = modelViewMatrix * vec4(position, 1.0); d = -v.z; gl_Position = projectionMatrix * v; }',
    fragmentShader: `precision highp float; varying vec2 p; varying float s; varying float d; uniform vec3 a, b, c, fogC; uniform float t, flow, star, crust, lum, fogN, fogF;
      float h(vec2 q){ q = fract(q * vec2(0.1031, 0.1130)); q += dot(q, q.yx + 33.33); return fract((q.x + q.y) * q.x * 13.7); }
      float n(vec2 q){ vec2 i = floor(q), f = fract(q); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      void main(){
        float w = n(p * 0.8 + t * flow) * 0.6 + n(p * 1.9 - t * flow * 1.3 + 7.0) * 0.4;
        float v = abs(n(p * 1.5 + vec2(w * 1.6, t * flow * 0.8)) - 0.5) * 2.0;           // ridged: caustics, or cracks in the crust
        vec3 col = mix(a, b, smoothstep(0.25, 0.8, w));
        col = mix(col, c, smoothstep(0.16, 0.0, v) * mix(0.45, 0.95, crust));
        col = mix(col, c, smoothstep(0.62, 1.0, s + (w - 0.5) * 0.35) * 0.55);             // foam where it meets the bank
        if (star > 0.5) { vec2 g = p * 2.2, i = floor(g); float r = h(i); float k = step(0.8, r) * smoothstep(0.16, 0.0, length(fract(g) - 0.3 - 0.4 * vec2(h(i + 3.0), h(i + 9.0)))); col += c * k * (0.6 + 0.4 * sin(t * 3.0 + r * 40.0)); }
        gl_FragColor = vec4(mix(col * lum, fogC, smoothstep(fogN, fogF, d)), 1.0);
        #include <colorspace_fragment>
      }`,
  });
}

// Instances of many models, resubmitted only for the area around the hero.
class Scatter {
  constructor(group) { this.group = group; this.sets = new Map(); this.x = 1e9; }
  add(name, models, m) { let s = this.sets.get(name); if (!s) this.sets.set(name, (s = { geos: models[name], list: [], meshes: [] })); s.list.push(m); }
  build() {
    for (const s of this.sets.values()) {
      s.xz = s.list.map((m) => [m.elements[12], m.elements[14]]);
      for (const k of ['lit', 'unlit']) if (s.geos[k]) { const im = new THREE.InstancedMesh(s.geos[k], k === 'lit' ? vcLambert : vcBasic, s.list.length); im.frustumCulled = false; this.group.add(im); s.meshes.push(im); }
    }
  }
  update(px, pz, rx, north, south) {
    if (Math.abs(px - this.x) < 2.5 && Math.abs(pz - this.z) < 2.5 && rx === this.rx) return;
    this.x = px; this.z = pz; this.rx = rx;
    for (const s of this.sets.values()) {
      let n = 0;
      s.list.forEach((m, i) => { const [x, z] = s.xz[i]; if (Math.abs(x - px) < rx && z - pz > -north && z - pz < south) { for (const im of s.meshes) im.setMatrixAt(n, m); n++; } });
      for (const im of s.meshes) { im.count = n; im.visible = n > 0; im.instanceMatrix.needsUpdate = true; }
    }
  }
  dispose() { for (const s of this.sets.values()) for (const im of s.meshes) im.dispose(); }
}

export function buildWorld(scene, d, theme, lights) {
  const group = new THREE.Group(), disposables = [], kit = getKit(theme.id), common = getKit('common').models, M = kit.models, cfg = ROOMS[theme.id];
  const { W, H, grid } = d, at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? 0 : grid[y * W + x]), bridge = (x, y) => d.bridges.has(y * W + x);
  const sc = new Scatter(group), lightSpots = [];
  const q = new THREE.Quaternion(), e = new THREE.Euler(), pos = new THREE.Vector3(), scl = new THREE.Vector3();
  const mat = (x, y, z, r = 0, s = 1) => new THREE.Matrix4().compose(pos.set(x, y, z), q.setFromEuler(e.set(0, r, 0)), scl.setScalar(s));
  const lit = (name, x, z, r = 0, off = 0) => { let g = GLOW[name]; if (g && !Array.isArray(g)) g = g[theme.id]; if (g) lightSpots.push({ x: x + Math.sin(r) * off, y: g[1], z: z + Math.cos(r) * off, color: g[0], size: g[2] }); };
  const hash = (x, y, k = 0) => { const v = Math.sin(x * 127.1 + y * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };

  // ---- floors: two surfaces, shaded into the walls and lightly tinted so nothing repeats
  const holed = !d.isBoss, ex = d.end.cx, ey = d.end.cy, inHole = (x, y) => holed && Math.abs(x - ex) <= 1 && Math.abs(y - ey) <= 1;
  const surf = [{ P: [], C: [], I: [] }, { P: [], C: [], I: [] }];
  const shade = (x, z) => {
    // distance to the nearest wall tile, for a soft contact shadow
    let m = 9; const tx = Math.floor(x / TS), ty = Math.floor(z / TS);
    for (let j = ty - 1; j <= ty + 1; j++) for (let i = tx - 1; i <= tx + 1; i++) { const v = at(i, j); if (v !== 0) continue; const dx = Math.max(i * TS - x, 0, x - (i + 1) * TS), dz = Math.max(j * TS - z, 0, z - (j + 1) * TS); m = Math.min(m, Math.hypot(dx, dz)); }
    return 0.42 + 0.58 * Math.min(1, m / 1.5);
  };
  const vert = (s, x, z) => { const k = shade(x, z), w = Math.sin(x * 0.21 + z * 0.13) * 0.5 + Math.sin(x * 0.09 - z * 0.17 + 2) * 0.5; s.P.push(x, 0, z); s.C.push(k * (1 + w * 0.12), k * (1 + w * 0.03), k * (1 - w * 0.1)); return s.P.length / 3 - 1; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const v = at(x, y); if (v === 2 || bridge(x, y) || inHole(x, y)) continue;
    if (!v) { let any = false; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (at(x + i, y + j)) any = true; if (!any) continue; } // ground runs on under the walls
    const s = surf[v && d.roomOf[y * W + x] >= 0 ? 0 : 1], ids = [];
    for (let j = 0; j <= 2; j++) for (let i = 0; i <= 2; i++) ids.push(vert(s, x * TS + i, y * TS + j));
    for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const o = j * 3 + i; s.I.push(ids[o], ids[o + 3], ids[o + 1], ids[o + 1], ids[o + 3], ids[o + 4]); }
  }
  if (holed) { // the floor opens around the stairwell
    const s = surf[0], cx = (ex + 0.5) * TS, cz = (ey + 0.5) * TS, n = 32, A = [], B = [];
    for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, c = Math.cos(a), q2 = Math.sin(a), k = 3 / Math.max(Math.abs(c), Math.abs(q2)); A.push(vert(s, cx + c * 1.62, cz + q2 * 1.62)); B.push(vert(s, cx + c * k, cz + q2 * k)); }
    for (let i = 0; i < n; i++) s.I.push(A[i], A[i + 1], B[i], B[i], A[i + 1], B[i + 1]);
  }
  surf.forEach((s, k) => {
    if (!s.I.length) return;
    const g = new THREE.BufferGeometry(), n = s.P.length / 3, uv = new Float32Array(n * 2), nr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { uv[i * 2] = s.P[i * 3] / TEX; uv[i * 2 + 1] = -s.P[i * 3 + 2] / TEX; nr[i * 3 + 1] = 1; }
    g.setAttribute('position', new THREE.Float32BufferAttribute(s.P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(s.C, 3)); g.setIndex(s.I);
    const mesh = new THREE.Mesh(g, k ? kit.floorB : kit.floorA); mesh.frustumCulled = false; group.add(mesh); disposables.push(g);
  });

  // ---- liquids, their banks, and bridges
  let liquid = null;
  const isWet = (x, y) => at(x, y) === 2 || bridge(x, y);
  {
    const P = [], S = [], I = [];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      if (!isWet(x, y)) continue;
      const o = P.length / 3;
      for (let j = 0; j <= 2; j++) for (let i = 0; i <= 2; i++) {
        P.push(x * TS + i, -0.42, y * TS + j);
        // 1 on a shoreline vertex, 0 in open water
        const near = [[i === 0 ? -1 : i === 2 ? 1 : 0, 0], [0, j === 0 ? -1 : j === 2 ? 1 : 0], [i === 0 ? -1 : i === 2 ? 1 : 0, j === 0 ? -1 : j === 2 ? 1 : 0]];
        S.push(near.some(([a, b]) => !isWet(x + a, y + b)) ? 1 : 0);
      }
      for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const k = o + j * 3 + i; I.push(k, k + 3, k + 1, k + 1, k + 3, k + 4); }
      for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) if (!isWet(x + dx, y + dy)) sc.add('bank', M, mat((x + 0.5 + dx * 0.5) * TS, 0, (y + 0.5 + dy * 0.5) * TS, Math.atan2(-dx, -dy)));
      if (bridge(x, y)) sc.add('bridge', M, mat((x + 0.5) * TS, 0.02, (y + 0.5) * TS, d.bridges.get(y * W + x) ? 0 : Math.PI / 2));
      else if (LIQ[d.liquid].glow > 0.5 && (x + y) % 2 === 0) lightSpots.push({ x: (x + 0.5) * TS, y: 0.6, z: (y + 0.5) * TS, color: LIQ[d.liquid].b, size: 6.5, soft: 0.5 });
    }
    if (I.length) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('shore', new THREE.Float32BufferAttribute(S, 1)); g.setIndex(I);
      liquid = liquidMaterial(d.liquid, theme.fog); const mesh = new THREE.Mesh(g, liquid); mesh.frustumCulled = false; group.add(mesh); disposables.push(g, liquid);
    }
  }

  // ---- walls: tall and detailed where you see their faces, low where they would hide the floor behind them
  const nVar = Object.keys(M).filter((n) => n.startsWith('wt')).length, dark = [];
  // 2 = tall, 1 = low, 0 = not a wall. Side walls stay low: a lone tall one would show its hollow end to the camera.
  const touches = (x, y) => { for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (at(x + i, y + j)) return true; return false; };
  const heights = new Map(), height = (x, y) => {
    const k = y * W + x; if (heights.has(k)) return heights.get(k);
    let h = 0;
    if (x >= 0 && y >= 0 && x < W && y < H && !at(x, y) && touches(x, y)) h = at(x, y - 1) || at(x - 1, y - 1) || at(x + 1, y - 1) || at(x, y - 2) || !(at(x, y + 1) || (!at(x - 1, y) && !at(x + 1, y) && (at(x - 1, y + 1) || at(x + 1, y + 1)))) ? 1 : 2;
    heights.set(k, h); return h;
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (at(x, y)) continue;
    const N = at(x, y - 1), S = at(x, y + 1), E = at(x + 1, y), Wt = at(x - 1, y), any = N || S || E || Wt || at(x - 1, y - 1) || at(x + 1, y - 1) || at(x - 1, y + 1) || at(x + 1, y + 1);
    const low = height(x, y) === 1;
    const cx = (x + 0.5) * TS, cz = (y + 0.5) * TS, h = hash(x, y);
    if (!any) {
      // solid ground behind the walls, so rooms sit inside something
      let near = false; for (let j = -2; j <= 2 && !near; j++) for (let i = -2; i <= 2; i++) if (at(x + i, y + j)) { near = true; break; }
      if (near) dark.push([cx, cz, at(x, y - 2) || at(x - 1, y - 2) || at(x + 1, y - 2) || at(x, y - 3) ? 0.7 + h * 0.3 : 2.2 + h * 0.7]);
      continue;
    }
    if (low) { sc.add(h < 0.75 ? 'wl0' : 'wl1', M, mat(cx, 0, cz, Math.floor(h * 97) % 4 * Math.PI / 2)); continue; }
    if (!S || E || Wt) { sc.add('pt', M, mat(cx, 0, cz, d.organic ? h * 6.28 : 0)); continue; }
    // close off any end that isn't butted against another tall wall
    if (!d.organic) for (const [dx, r] of [[1, Math.PI / 2], [-1, -Math.PI / 2]]) if (height(x + dx, y) !== 2) sc.add('wt0', M, mat(cx, 0, cz, r, 0.998));
    const rot = 0, v = h < 0.52 ? 0 : 1 + Math.floor(((h - 0.52) / 0.48) * (nVar - 1)), name = 'wt' + Math.min(nVar - 1, v);
    sc.add(name, M, mat(cx, 0, cz, rot)); lit(name, cx, cz, rot, 1.9);
    if (v === 0 && chance(cfg.torches * 2)) { const ox = Math.sin(rot), oz = Math.cos(rot); sc.add('torch', common, mat(cx + ox * 1.16, 1.55, cz + oz * 1.16, rot)); lit('torch', cx, cz, rot, 2.0); }
  }
  if (dark.length) {
    const g = new THREE.BoxGeometry(TS, 1, TS).translate(0, 0.5, 0), m = new THREE.MeshLambertMaterial({ color: new THREE.Color(theme.wall).multiplyScalar(0.28) }), im = new THREE.InstancedMesh(g, m, dark.length);
    dark.forEach(([x, z, hh], i) => im.setMatrixAt(i, new THREE.Matrix4().makeScale(1, hh, 1).setPosition(x, 0, z))); im.frustumCulled = false; group.add(im); disposables.push(g, m, im);
  }

  // ---- furniture
  for (const o of d.objects) { if (!M[o.n]) continue; sc.add(o.n, M, mat(o.x, 0, o.z, o.r, o.s)); lit(o.n, o.x, o.z, o.r, o.n === 'boss' ? 2.5 : 0.3); }
  sc.build();

  // ---- pools of coloured light on the floor: cheap, and they do most of the mood
  const poolGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), poolMat = new THREE.MeshBasicMaterial({ map: dotTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 });
  const pools = new THREE.InstancedMesh(poolGeo, poolMat, Math.max(1, lightSpots.length)), c = new THREE.Color();
  pools.count = lightSpots.length; pools.frustumCulled = false; pools.renderOrder = 1;
  lightSpots.forEach((l, i) => { pools.setMatrixAt(i, new THREE.Matrix4().makeScale(l.size, 1, l.size).setPosition(l.x, 0.05 + (i % 7) * 0.004, l.z)); pools.setColorAt(i, c.set(l.color).multiplyScalar(l.soft || 1)); });
  group.add(pools); disposables.push(poolGeo, poolMat, pools);

  // ---- the way down
  const stairs = new THREE.Group(), [sx, sz] = d.tileCenter(ex, ey), model = kitModel('portal'); stairs.add(model);
  if (d.isBoss) { const cap = new THREE.Mesh(GEO.disc(), basic(0x05040a)); cap.scale.setScalar(1.6); cap.position.y = 0.04; stairs.add(cap); }
  const well = new THREE.Mesh(GEO.disc(), basic(0x3a70ff, 0.35, true)); well.scale.setScalar(1.55); well.position.y = d.isBoss ? 0.06 : -0.7;
  const beam = new THREE.Mesh(GEO.cyl(), basic(0x60a0ff, 0.1, true)); beam.scale.set(1.35, 5, 1.35); beam.position.y = 2.2; stairs.add(well, beam);
  stairs.position.set(sx, 0, sz); stairs.visible = !d.isBoss; group.add(stairs);

  // ---- particles
  const pc = PARTICLES[theme.id], N = pc.n, R = 15, pPos = new Float32Array(N * 3), pVel = new Float32Array(N * 3), pPh = new Float32Array(N);
  for (let i = 0; i < N; i++) { pPos[i * 3] = rand(-R, R); pPos[i * 3 + 1] = rand(0, 5); pPos[i * 3 + 2] = rand(-R, R); pVel[i * 3] = rand(-1, 1) * pc.vel[0]; pVel[i * 3 + 1] = pc.vel[1] * rand(0.5, 1.3); pVel[i * 3 + 2] = rand(-1, 1) * pc.vel[2]; pPh[i] = rand(0, 10); }
  const pGeo = new THREE.BufferGeometry(); pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3).setUsage(THREE.DynamicDrawUsage));
  const pMat = new THREE.PointsMaterial({ color: pc.color, size: pc.size * 2.2, map: dotTexture(), transparent: true, opacity: pc.opacity, depthWrite: false, blending: pc.additive ? THREE.AdditiveBlending : THREE.NormalBlending });
  const points = new THREE.Points(pGeo, pMat); points.frustumCulled = false; group.add(points); disposables.push(pGeo, pMat);

  scene.add(group);
  let lightT = 0; const pool = lights ? lights.torches : []; for (const l of pool) l.intensity = 0;
  return {
    group, stairs, stairsPos: { x: sx, z: sz }, pools: poolMat, liquid,
    update(dt, now, player, view = 1) {
      const px = player.x, pz = player.z;
      sc.update(px, pz, Math.max(13, 15 * view * Math.min(2.2, innerWidth / innerHeight * 1.5)) + 3, 30 * view, 13 * view + 3);
      if (liquid) { liquid.uniforms.t.value = now; liquid.uniforms.fogN.value = scene.fog.near; liquid.uniforms.fogF.value = scene.fog.far; }
      for (let i = 0; i < N; i++) {
        let x = pPos[i * 3] + pVel[i * 3] * dt, y = pPos[i * 3 + 1] + pVel[i * 3 + 1] * dt, z = pPos[i * 3 + 2] + pVel[i * 3 + 2] * dt;
        if (pc.jitter) { x += Math.sin(now * 2 + pPh[i]) * dt * 0.8; y += Math.cos(now * 3 + pPh[i]) * dt * 0.4; }
        if (y > 5.5) y = 0; if (y < 0) y = 5.5;
        if (x - px > R) x -= 2 * R; else if (x - px < -R) x += 2 * R;
        if (z - pz > R) z -= 2 * R; else if (z - pz < -R) z += 2 * R;
        pPos[i * 3] = x; pPos[i * 3 + 1] = y; pPos[i * 3 + 2] = z;
      }
      pGeo.attributes.position.needsUpdate = true;
      const fl = 0.93 + Math.sin(now * 9) * 0.04 + Math.sin(now * 23) * 0.03;
      vcBasic.color.setScalar(fl);
      const fm = [kit.floorA, kit.floorB]; for (const m of fm) if (m.emissiveMap) m.emissiveIntensity = 0.9 + Math.sin(now * 1.7) * 0.25;
      // hand the pooled point lights to the nearest light sources
      lightT -= dt;
      if (lightT <= 0 && pool.length) {
        lightT = 0.35;
        const near = lightSpots.filter((l) => !l.soft).map((l) => [dist2(l.x, l.z, px, pz), l]).filter(([dd]) => dd < 16 * 16).sort((a, b) => a[0] - b[0]).slice(0, pool.length);
        pool.forEach((L, k) => { const s = near[k]; if (!s) { L.userData.on = false; return; } L.userData.on = true; L.position.set(s[1].x, s[1].y, s[1].z); L.color.set(s[1].color); L.userData.seed = k * 1.7; });
      }
      for (const L of pool) { const target = L.userData.on ? 15 * (0.85 + Math.sin(now * 9 + L.userData.seed) * 0.08) : 0; L.intensity += (target - L.intensity) * Math.min(1, dt * 6); }
      if (stairs.visible) well.scale.setScalar(1.5 + Math.sin(now * 2) * 0.06);
    },
    dispose() { scene.remove(group); sc.dispose(); for (const x of disposables) x.dispose && x.dispose(); for (const L of pool) { L.intensity = 0; L.userData.on = false; } },
  };
}

export function setupLights(scene) {
  const hemi = new THREE.HemisphereLight(0xffffff, 0x404040, 1), dir = new THREE.DirectionalLight(0xffffff, 1), player = new THREE.PointLight(0xffc080, 26, 20, 1.4);
  dir.position.set(-7, 14, 9); player.position.set(0, 4, 0);
  // a fixed pool so the shader light count never changes (no recompiles between floors)
  const torches = [];
  for (let i = 0; i < TORCH_LIGHTS; i++) { const l = new THREE.PointLight(0xffa040, 0, 11, 1.6); l.userData = { on: false, seed: i }; torches.push(l); scene.add(l); }
  scene.add(hemi, dir, player);
  return { hemi, dir, player, torches };
}

export function applyTheme(scene, lights, theme) {
  const L = LIGHT[theme.id];
  scene.background = new THREE.Color(theme.fog); scene.fog = new THREE.Fog(theme.fog, 20, 42);
  lights.hemi.color.set(L.sky); lights.hemi.groundColor.set(L.ground); lights.hemi.intensity = L.hemi;
  lights.dir.color.set(L.dir); lights.dir.intensity = L.dirI;
  lights.player.color.set(L.hero); lights.player.intensity = L.heroI; lights.player.distance = 20;
}
