// Puts the Blender-sculpted cast on stage. Monsters are one mesh plus glow and eyes; their legs and arms swing in
// the vertex shader. Heroes are assembled on a small rig from race parts and class parts.
import * as THREE from 'three';
import { vcLambert, vcBasic } from './models.js';
import { getKit } from './kits.js';

// ---------------- swinging limbs ----------------
// Each vertex knows how much it swings and around which joint. The angle is per creature, and riding in an unused
// slot of the model matrix keeps every monster on one shared material.
const swing = (m) => {
  m.onBeforeCompile = (s) => {
    // the angle travels in modelMatrix[0][3]; multiplying down the scene graph smears it into the first column, so undo that first
    s.vertexShader = 'attribute vec3 limb;\n' + s.vertexShader
      .replace('void main() {', 'void main() {\nmat4 mw = modelMatrix; float stride = mw[0][3]; mw[0].xyz -= mw[3].xyz * stride; mw[0][3] = 0.0;')
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal = mat3(viewMatrix) * (mat3(mw) * objectNormal);')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat la = limb.x * stride, lc = cos(la), ls = sin(la); vec2 lq = transformed.yz - limb.yz; transformed.yz = limb.yz + vec2(lc * lq.x - ls * lq.y, ls * lq.x + lc * lq.y);')
      .replace('#include <project_vertex>', 'vec4 mvPosition = viewMatrix * (mw * vec4(transformed, 1.0)); gl_Position = projectionMatrix * mvPosition;');
  };
  m.customProgramCacheKey = () => 'swing'; return m;
};
const mobLit = swing(new THREE.MeshLambertMaterial({ vertexColors: true })), mobGlow = swing(new THREE.MeshBasicMaterial({ vertexColors: true }));
const eyeMat = new THREE.MeshBasicMaterial({ vertexColors: true });
export function setWalk(root, v) { const l = root.userData.limbs; if (l) for (const m of l) { m.matrix.elements[3] = v; m.matrixWorldNeedsUpdate = true; } }

const splitEyes = (geos) => { if (geos.eyes && geos.eyeY === undefined) { geos.eyes.computeBoundingBox(); const b = geos.eyes.boundingBox; geos.eyeY = (b.min.y + b.max.y) / 2; geos.eyes.translate(0, -geos.eyeY, 0); } return geos; };
function creature(geos) {
  splitEyes(geos);
  const root = new THREE.Group(), wrap = new THREE.Group(), body = new THREE.Group(), limbs = [];
  wrap.scale.setScalar(1.12); root.add(wrap); wrap.add(body); // a visual-only size bump so faces read at gameplay distance
  for (const [k, plain, moving] of [['lit', vcLambert, mobLit], ['unlit', vcBasic, mobGlow]]) if (geos[k]) {
    const moves = !!geos[k].attributes.limb, m = new THREE.Mesh(geos[k], moves ? moving : plain);
    if (moves) { m.matrixAutoUpdate = false; m.frustumCulled = false; limbs.push(m); }
    body.add(m);
  }
  let eyes = null;
  if (geos.eyes) { eyes = new THREE.Mesh(geos.eyes, eyeMat); eyes.position.y = geos.eyeY; body.add(eyes); }
  root.userData = { body, eyes, limbs, blinkT: Math.random() * 3 };
  return root;
}

const THEME_IDS = ['crypt', 'caves', 'nest', 'frozen', 'hell', 'storm', 'swamp', 'abyss'];
// arch: grunt runner archer caster brute swarmer bomber charger boss. A theme that hasn't downloaded yet sends stand-ins.
export function buildMonster(arch, theme) { const kit = getKit(theme.id) || getKit(THEME_IDS.find((t) => getKit(t))); return creature(kit.mobs[arch] || kit.mobs.grunt); }
export const regular = (name) => creature(getKit('mob_common').models[name]); // wolf imp skeleton chicken rooster lootgoblin dragon phantom
export const buildMinion = (kind) => regular(kind === 'wolf' || kind === 'imp' ? kind : 'skeleton');
export const buildChicken = (royal = false) => regular(royal ? 'rooster' : 'chicken');
export const titleBeast = (name) => creature(getKit('mob_title').models[name]);

// ---------------- heroes ----------------
const cache = new Map();
// Join several kit models into one set of buffers, so a dressed hero stays cheap to draw.
function join(key, names) {
  if (cache.has(key)) return cache.get(key);
  const M = getKit('gear_heroes').models, out = {};
  for (const b of ['lit', 'unlit', 'eyes']) {
    const gs = names.map((n) => M[n] && M[n][b]).filter(Boolean);
    if (!gs.length) continue;
    const g = new THREE.BufferGeometry(); let nv = 0, idx = [];
    for (const s of gs) { const o = nv; for (const i of s.index.array) idx.push(i + o); nv += s.attributes.position.count; }
    for (const a of ['position', 'normal', 'color']) { const arr = new Float32Array(nv * 3); let o = 0; for (const s of gs) { arr.set(s.attributes[a].array, o); o += s.attributes[a].array.length; } g.setAttribute(a, new THREE.BufferAttribute(arr, 3)); }
    g.setIndex(idx); g.computeBoundingSphere(); out[b] = g;
  }
  cache.set(key, out); return out;
}
const dress = (parent, geos) => { if (geos.lit) parent.add(new THREE.Mesh(geos.lit, vcLambert)); if (geos.unlit) parent.add(new THREE.Mesh(geos.unlit, vcBasic)); return parent; };
const WIDE = { orc: 1.12, minotaur: 1.2, golem: 1.22, dwarf: 1.16, dragonborn: 1.12 };
const HAIR = { rogue: '', necro: '', warlock: '', monk: 'hair_', druid: 'hair_' }; // hoods hide it, circlets show it, hats leave the back and sides

export function buildHero(race, cls) {
  const root = new THREE.Group(), body = new THREE.Group(), w = WIDE[race.id] || 1, r = race.id, c = cls.id; root.add(body);
  const at = (x, y, z) => { const g = new THREE.Group(); g.position.set(x, y, z); body.add(g); return g; };
  const legs = [-1, 1].map((s) => dress(at(s * 0.13 * w, 0.36, 0), join('leg_' + c, ['leg_' + c])));
  const torso = dress(at(0, 0, 0), join(`torso_${c}_${r}`, ['torso_' + c, 'extra_' + r])); torso.scale.set(w, 1, w);
  const arms = [-1, 1].map((s) => {
    const pivot = dress(at(s * 0.3 * w, 0.78, 0), join(`arm_${c}_${r}`, ['arm_' + r, 'sleeve_' + c])), hand = new THREE.Group();
    hand.position.set(0, -0.28, 0.04); pivot.add(hand); pivot.userData.hand = hand; pivot.rotation.z = s * 0.2; return pivot;
  });
  const headGeo = splitEyes(join(`head_${c}_${r}`, ['head_' + r, (HAIR[c] ?? 'under_') + r, 'hat_' + c]));
  dress(at(0, 0, 0), headGeo);
  const eyes = new THREE.Mesh(headGeo.eyes, eyeMat); eyes.position.y = headGeo.eyeY; body.add(eyes);
  const M = getKit('gear_heroes').models, floaty = at(...({ necro: [0.52, 1.36, 0], warlock: [-0.54, 1.3, 0.1], druid: [0.5, 1.5, 0] }[c] || [0, 1.74, 0]));
  if (M['float_' + c]) dress(floaty, join('float_' + c, ['float_' + c]));
  let cape = null; if (M['cape_' + c]) { cape = dress(at(0, 0.88, -0.2), join('cape_' + c, ['cape_' + c])); cape.scale.x = w; }
  root.scale.setScalar(race.scale * 1.12);
  const [lArm, rArm] = arms;
  root.userData = { body, arms, legs, cape, eyes, floaty, rightHand: rArm.userData.hand, leftHand: lArm.userData.hand, rightArm: rArm, leftArm: lArm, weapon: null, offhand: null, blinkT: 2, floatyY: floaty.position.y };
  return root;
}

// Shared blink timer for any model carrying userData.eyes
export function tickBlink(model, dt) {
  const u = model.userData;
  if (!u.eyes) return;
  u.blinkT -= dt;
  if (u.blinkT < 0) { u.eyes.scale.y = 0.12; if (u.blinkT < -0.12) { u.blinkT = 2 + Math.random() * 3.5; u.eyes.scale.y = 1; } }
}
