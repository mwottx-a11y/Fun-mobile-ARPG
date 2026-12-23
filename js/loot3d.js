// Loot you can't miss: the actual item, big and turning in its rarity colour, with a light column, a name tag,
// and an arrow at the screen edge when something good is lying out of view.
import * as THREE from 'three';
import { vcLambert, vcBasic, GEO, basic } from './models.js';
import { getKit } from './kits.js';
import { RARITIES, rarityIndex } from './data/items.js';

const tints = new Map();
const tint = (hex) => { if (!tints.has(hex)) tints.set(hex, new THREE.MeshBasicMaterial({ color: hex, vertexColors: true })); return tints.get(hex); };
// The model for an item type; gems, edges and glowing parts take the rarity colour.
export function itemModel(type, hex = 0xffffff) {
  const M = getKit('gear_items').models, m = M[type] || M.sword, g = new THREE.Group();
  if (m.lit) g.add(new THREE.Mesh(m.lit, vcLambert)); if (m.unlit) g.add(new THREE.Mesh(m.unlit, vcBasic)); if (m.accent) g.add(new THREE.Mesh(m.accent, tint(hex)));
  return g;
}
const bounds = new Map();
function boundsOf(type) {
  if (!bounds.has(type)) { const b = new THREE.Box3(), m = getKit('gear_items').models[type] || getKit('gear_items').models.sword; for (const k in m) if (m[k].isBufferGeometry) { m[k].computeBoundingBox(); b.union(m[k].boundingBox); } const s = b.getSize(new THREE.Vector3()); bounds.set(type, { c: b.getCenter(new THREE.Vector3()), size: Math.max(s.x, s.y, s.z) }); }
  return bounds.get(type);
}

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const tex = {}, mats = new Map();
function textures() {
  if (tex.halo) return tex;
  tex.halo = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(0.4, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
  tex.beam = canvasTex(32, 128, (x) => { for (let i = 0; i < 128; i++) { const v = i / 127, g = x.createLinearGradient(0, 0, 32, 0), a = v * v; g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, `rgba(255,255,255,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, i, 32, 1); } });
  tex.rays = canvasTex(256, 256, (x) => { x.translate(128, 128); for (let i = 0; i < 12; i++) { const L = i % 2 ? 84 : 126, w = i % 2 ? 0.1 : 0.15, g = x.createRadialGradient(0, 0, 0, 0, 0, L); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, L, (i / 12) * 6.283 - w, (i / 12) * 6.283 + w); x.fill(); } });
  return tex;
}
const glowMat = (map, hex, opacity, Kind = THREE.MeshBasicMaterial) => { const k = `${map}${hex}${opacity}${Kind.name}`; if (!mats.has(k)) mats.set(k, new Kind({ map: textures()[map], color: hex, opacity, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, ...(Kind === THREE.MeshBasicMaterial ? { side: THREE.DoubleSide } : {}) })); return mats.get(k); };
const flat = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), upright = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
const LONG = new Set(['sword', 'axe', 'mace', 'dagger', 'staff', 'wand', 'bow', 'spear', 'scythe', 'hammer', 'scepter', 'crossbow', 'quiver']);

export function buildDrop(item, rar) {
  const g = new THREE.Group(), ri = rarityIndex(rar.id), type = item.type, b = boundsOf(type), spin = new THREE.Group(), m = itemModel(type, rar.hex), hex = rar.hex;
  spin.traverse((o) => { o.renderOrder = 3; }); m.traverse((o) => { o.renderOrder = 3; });
  const size = (LONG.has(type) ? 1.75 : 1.3) * (1 + ri * 0.05); m.position.copy(b.c).multiplyScalar(-1);
  const lean = new THREE.Group(); lean.add(m); lean.scale.setScalar(size / b.size); if (LONG.has(type)) lean.rotation.z = -0.55; spin.add(lean); g.add(spin);
  const add = (geo, mat, s, y = 0.05) => { const o = new THREE.Mesh(geo, mat); o.scale.set(...s); o.position.y = y; g.add(o); return o; };
  const pool = add(flat, glowMat('halo', hex, 0.5), [2.4 + ri * 0.25, 1, 2.2 + ri * 0.25], 0.06), ring = add(GEO.ring(), basic(hex, 0.85, true), [0.72, 1, 0.72], 0.07);
  const halo = new THREE.Sprite(glowMat('halo', hex, ri ? 0.5 : 0.25, THREE.SpriteMaterial)); halo.scale.setScalar(2 + ri * 0.18); halo.position.y = 0.85; g.add(halo);
  let beam = null, rays = null;
  if (ri >= 1) { beam = add(upright, glowMat('beam', hex, 0.35 + ri * 0.1), [0.55 + ri * 0.16, 2.2 + ri * 1.35, 1], 0.05); }
  if (ri >= 3) { rays = new THREE.Sprite(glowMat('rays', hex, 0.6, THREE.SpriteMaterial).clone()); rays.scale.setScalar(2.6 + (ri - 3) * 0.7); rays.position.y = 0.85; g.add(rays); }
  // the glow is painted behind the item, never across it
  for (const o of [halo, rays]) if (o) { o.material.transparent = false; o.material.depthTest = false; o.renderOrder = 2; }
  g.userData = { spin, halo, ring, pool, beam, rays, ri };
  return g;
}
export function buildGold(mult = 1) {
  const g = new THREE.Group(), spin = new THREE.Group(), big = mult >= 2, m = itemModel(big ? 'coins' : 'coin'); if (!big) { m.rotation.x = Math.PI / 2; m.position.y = 0.2; }
  spin.add(m); spin.scale.setScalar(big ? 1.25 : 1.35); const halo = new THREE.Mesh(flat, glowMat('halo', 0xffc030, 0.6)); halo.scale.set(1.3, 1, 1.3); halo.position.y = 0.05; g.add(spin, halo); g.userData = { spin, coin: !big }; return g;
}
export function animateDrop(mesh, t, dt, yaw) {
  const u = mesh.userData;
  if (u.ri === undefined) { if (u.coin) u.spin.rotation.y += dt * 4; return; }
  u.spin.rotation.y += dt * 1.8; u.spin.position.y = 0.85 + Math.sin(t * 2.6) * 0.1;
  const p = 1 + Math.sin(t * 4) * 0.1; u.ring.scale.set(0.72 * p, 1, 0.72 * p);
  if (u.rays) u.rays.material.rotation = t * 0.7;
}

// ---------------- name tags and edge arrows ----------------
export class LootTags {
  constructor(el) { this.el = el; this.v = new THREE.Vector3(); }
  tag(d) {
    const r = RARITIES[rarityIndex(d.item.rarity)], ri = rarityIndex(r.id), e = document.createElement('div');
    e.className = 'loot-tag r' + ri; e.style.setProperty('--c', r.color); const s = document.createElement('span'), a = document.createElement('i'); s.textContent = d.item.name; a.textContent = '➤'; e.append(a, s); this.el.append(e); d.tag = e; d.ri = ri;
  }
  drop(d) { if (d.tag) { d.tag.remove(); d.tag = null; } }
  clear() { this.el.innerHTML = ''; }
  update(drops, camera, player) {
    const W = innerWidth, H = innerHeight, placed = [];
    const list = drops.filter((d) => d.item).map((d) => [d, (d.pos.x - player.x) ** 2 + (d.pos.z - player.z) ** 2]).sort((a, b) => b[0].ri - a[0].ri || a[1] - b[1]);
    list.forEach(([d, d2], i) => {
      const e = d.tag, v = this.v.set(d.pos.x, 2.25, d.pos.z).project(camera), x = (v.x * 0.5 + 0.5) * W, y0 = (-v.y * 0.5 + 0.5) * H, on = v.z < 1 && x > 10 && x < W - 10 && y0 > 90 && y0 < H - 20;
      if (on) {
        if (i > 16 || (d.ri === 0 && d2 > 64)) { e.style.display = 'none'; return; }
        let y = y0; const w = e._w || (e._w = d.item.name.length * 6.6 + 16);
        for (let k = 0; k < 8 && placed.some((q) => Math.abs(q.x - x) < (q.w + w) / 2 && Math.abs(q.y - y) < 19); k++) y -= 19;
        const tx = Math.max(w / 2 + 4, Math.min(W - w / 2 - 4, x));
        placed.push({ x, y, w }); e.style.display = ''; e.classList.remove('off'); e.style.transform = `translate(${tx | 0}px,${y | 0}px) translate(-50%,-100%)`;
      } else if (d.ri >= 2 && i < 8) { // point the way from the edge of the screen
        const cx = W / 2, cy = H * 0.46; let dx = x - cx, dy = y0 - cy; if (v.z >= 1) { dx = -dx; dy = -dy; } const k = Math.min((W / 2 - 24) / Math.abs(dx || 1), (dy < 0 ? cy - 210 : H - cy - 250) / Math.abs(dy || 1));
        e.style.display = ''; e.classList.add('off'); e.style.transform = `translate(${(cx + dx * k) | 0}px,${(cy + dy * k) | 0}px) translate(-50%,-50%)`; e.firstChild.style.transform = `rotate(${Math.atan2(dy, dx)}rad)`;
      } else e.style.display = 'none';
    });
  }
}
