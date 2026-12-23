// Game controller: owns the scene, the hero runtime, all entities and the main loop.
import * as THREE from 'three';
import { generateDungeon, moveWithCollision, hasLOS, TS, FLOOR } from './dungeon.js';
import { buildWorld, setupLights, applyTheme } from './world.js';
import { buildMerchant } from './models.js';
import { getKit, loadKit, coreReady, loadCore } from './kits.js';
import { isShopFloor, ensureShop } from './shop.js';
import { buildHero, buildMinion, tickBlink, setWalk } from './characters.js';
import { buildDrop, buildGold, animateDrop, LootTags } from './loot3d.js';
import { setHeroGear, buildChest, buildPot, buildShrine, GEO, basic, lambert } from './models.js';
import { FX } from './fx.js';
import { TitleScene } from './title3d.js';
import { Input } from './input.js';
import { computeStats, xpToNext, ELEM_COLORS } from './stats.js';
import { classById, UNLOCK_LEVELS } from './data/classes.js';
import { raceById } from './data/races.js';
import { floorTheme, ARCHETYPES } from './data/enemies.js';
import { Fate } from './fate.js';
import { blobTexture } from './textures.js';
import { RARITIES, rarityIndex } from './data/items.js';
import { generateItem, salvageValue } from './loot.js';
import { castSkill, skillCost, skillRange, effectiveSkill, pullIn } from './skills.js';
import { playerHit, hurtPlayer, healPlayer, killEnemy } from './combat.js';
import { createEnemy, updateEnemy, rollEliteMods, animateEnemy } from './ai.js';
import { BARKS, BOSS_LINES } from './data/barks.js';
import { AUG_LEVELS } from './data/augments.js';
import { rand, randi, pick, chance, dist2, clamp, weighted, power, fmt, shuffle } from './util.js';
import { saveHero } from './save.js';
import { sfx, setMuted } from './sfx.js';

export const INV_SIZE = 48;
const ACTIVE_R2 = 34 * 34;

const SHRINES = [
  { id: 'power', name: 'Shrine of Power', color: 0xff4040, icon: '💪', mods: { dmgPct: 60 }, desc: '+60% damage' },
  { id: 'haste', name: 'Shrine of Haste', color: 0x40ff80, icon: '⚡', mods: { atkSpd: 40, moveSpd: 30, cdr: 20 }, desc: '+40% attack speed, +30% movement' },
  { id: 'fortune', name: 'Shrine of Fortune', color: 0xffd040, icon: '💰', mods: { mf: 150, gf: 150 }, desc: '+150% magic & gold find' },
  { id: 'protect', name: 'Shrine of Protection', color: 0x4080ff, icon: '🛡️', mods: { dr: 35, resAll: 25 }, desc: '+35% damage reduction' },
  { id: 'wisdom', name: 'Shrine of Wisdom', color: 0xc060ff, icon: '📚', mods: { xp: 75, manaRegenPct: 200 }, desc: '+75% experience' },
  { id: 'carnage', name: 'Shrine of Carnage', color: 0xff8020, icon: '🔥', mods: { critChance: 25, critDmg: 75, aoe: 30 }, desc: '+25% crit chance, +30% area' },
];

export class Game {
  constructor(canvas, ui) {
    this.ui = ui;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.5, 120);
    this.lights = setupLights(this.scene);
    this.fx = new FX(this.scene, this.camera, ui.dmgLayer);
    this.input = new Input();
    this.timers = [];
    this.enemies = []; this.activeEnemies = []; this.projectiles = []; this.projPool = [];
    this.hazards = []; this.minions = []; this.drops = []; this.props = []; this.orbits = [];
    this.running = false; this.paused = false;
    this.camShake = 0; this.zoom = 1;
    this.clock = new THREE.Clock();
    this.saveT = 0; this.mapT = 0; this.hudT = 0;
    this.aimLine = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 1).translate(0, 0.5, 0).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffe080, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    this.aimRing = new THREE.Mesh(GEO.ring(), basic(0xffe080, 0.8, true));
    this.aimLine.visible = this.aimRing.visible = false;
    this.scene.add(this.aimLine, this.aimRing);
    // soft contact shadows under every character, one draw call
    this.blobs = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTexture(), transparent: true, depthWrite: false }), 160);
    this.blobs.frustumCulled = false; this.blobs.renderOrder = 1;
    this.scene.add(this.blobs);
    this.fate = new Fate(this); this.tags = new LootTags(document.getElementById('loot-tags'));
    this.titleScene = new TitleScene(document.getElementById('title-pipes'));
    this.resize();
    addEventListener('resize', () => this.resize());
    this.renderer.setAnimationLoop(() => this.frame());
  }

  // Auto quality: lower the render resolution when the frame rate drops, raise it back when there's headroom.
  adaptResolution(dt) {
    if (this.qualityMode !== 'auto') return;
    this.fpsAcc = (this.fpsAcc || 0) + dt; this.fpsN = (this.fpsN || 0) + 1;
    if (this.fpsAcc < 2) return;
    const fps = this.fpsN / this.fpsAcc; this.fpsAcc = 0; this.fpsN = 0;
    const max = Math.min(devicePixelRatio, 1.75);
    if (fps < 42 && this.pr > 0.6) { this.pr = Math.max(0.6, this.pr - 0.25); this.good = 0; this.setQuality(this.pr); }
    else if (fps > 57 && this.pr < max && ++this.good >= 3) { this.pr = Math.min(max, this.pr + 0.25); this.good = 0; this.setQuality(this.pr); }
  }

  resize() {
    const w = innerWidth, h = innerHeight;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.fov = w < h ? 62 : 50;
    this.camera.updateProjectionMatrix();
    if (this.titleScene) this.titleScene.resize(w, h);
  }
  setQuality(q) {
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, q));
    // at the lowest setting, drop the torch point lights too (one shader recompile)
    const lightsOn = q > 0.8;
    for (const l of this.lights.torches) l.visible = lightsOn;
    this.resize();
  }

  // ---------- hero lifecycle ----------
  startHero(hero) {
    this.hero = hero;
    if (!hero.reqVersion) {
      // equipment gained attribute requirements: refund spent points once so old heroes can re-plan
      hero.reqVersion = 1;
      const spent = Object.values(hero.alloc).reduce((a, b) => a + b, 0);
      if (spent > 0) { for (const k in hero.alloc) hero.alloc[k] = 0; hero.statPoints += spent; this.ui.toast(`Gear now has attribute requirements: your ${spent} attribute points were refunded`, 'epic'); }
    }
    this.cls = classById(hero.cls); this.race = raceById(hero.race);
    if (this.player && this.player.mesh) this.scene.remove(this.player.mesh);
    const mesh = buildHero(this.race, this.cls);
    this.scene.add(mesh);
    this.player = {
      pos: mesh.position, mesh, radius: 0.4, hp: 1, mana: 1, facing: 0, atkT: 0, castLock: 0,
      cds: [0, 0, 0, 0, 0], buffs: [], dash: null, invuln: 0, potionCd: 0, chillT: 0, burnT: 0, burnDps: 0,
      poisonT: 0, poisonDps: 0, phoenixCd: 0, secondWindCd: 0, souls: 0, soulT: 0, swing: 0, dead: false, hurtFlash: 0,
      lastTile: -1, trailT: 0, staticT: 0, meteorT: 0,
    };
    this.applySettings();
    this.recompute(true);
    this.running = true; this.paused = false;
    this.loadFloor(hero.floor || 1);
    this.keepAwake();
  }

  applySettings() {
    const st = this.hero.settings || (this.hero.settings = {});
    this.zoom = st.zoom || 1;
    if (st.quality === undefined) st.quality = 'auto';
    if (st.vibrate === undefined) st.vibrate = true;
    this.qualityMode = st.quality;
    if (st.quality === 'auto') { this.pr = this.pr || Math.min(devicePixelRatio, 1.5); this.good = 0; }
    if (st.sound === undefined) st.sound = true;
    setMuted(!st.sound);
    this.setQuality(st.quality === 'auto' ? this.pr : st.quality);
  }

  recompute(full = false) {
    const p = this.player;
    const prevMax = this.stats ? this.stats.maxHp : 0, prevMana = this.stats ? this.stats.maxMana : 0;
    this.stats = computeStats(this.hero, p.buffs);
    if (full) { p.hp = this.stats.maxHp; p.mana = this.stats.maxMana; }
    else {
      if (prevMax) p.hp *= this.stats.maxHp / prevMax;
      if (prevMana) p.mana *= this.stats.maxMana / prevMana;
      p.hp = Math.min(p.hp, this.stats.maxHp); p.mana = Math.min(p.mana, this.stats.maxMana);
    }
    const rh = (it) => RARITIES[rarityIndex(it.rarity)].hex;
    setHeroGear(p.mesh, this.hero.equipped.weapon, this.hero.equipped.offhand, rh);
    if (this.stats.powers.has('orbitblades')) { if (!this.orbits.some((o) => o.id === 'orbitblades')) this.addOrbit({ id: 'orbitblades', count: 3, radius: 2.4, duration: Infinity, hitOpts: { mult: 0.45, elem: 'phys', proc: true }, color: 0xc0d0ff }); }
    else this.removeOrbit('orbitblades');
  }

  get floorLevel() { return this.hero.floor; }

  // ---------- floor management ----------
  clearFloor() {
    for (const e of this.enemies) this.scene.remove(e.mesh);
    for (const pr of this.projectiles) this.scene.remove(pr.mesh), this.projPool.push(pr);
    for (const h of this.hazards) this.fx.kill(h.vis);
    for (const m of this.minions) this.scene.remove(m.mesh);
    for (const d of this.drops) this.scene.remove(d.mesh);
    this.tags.clear();
    for (const pr of this.props) this.scene.remove(pr.mesh);
    if (this.merchant) { this.scene.remove(this.merchant.mesh); this.merchant = null; this.nearMerchant = false; }
    for (const o of this.orbits) for (const m of o.meshes) this.scene.remove(m);
    for (const d of this.dying || []) this.scene.remove(d.mesh);
    this.dying = [];
    this.enemies = []; this.activeEnemies = []; this.projectiles = []; this.hazards = []; this.minions = [];
    this.drops = []; this.props = []; this.timers = [];
    this.orbits = [];
    this.fx.clear();
    if (this.world) this.world.dispose();
    this.boss = null; this.areas = []; this._roomFlow = null;
  }

  loadFloor(floor) {
    // a theme's models arrive the first time you visit it; hold the door until they have
    const hero = this.hero, want = this.fate.prepare(floor).theme;
    if (!getKit(want) || !coreReady()) {
      this.running = false; this.ui.loading('Unpacking the scenery…');
      Promise.all([loadCore(), loadKit(want)]).then(() => { if (this.hero !== hero) return; this.ui.loading(null); this.running = true; this.loadFloor(floor); },
        () => this.ui.loading('The scenery got lost on the way. Tap to try again.', () => this.loadFloor(floor)));
      return;
    }
    this.ui.loading(null);
    this.clearFloor();
    hero.floor = floor;
    hero.maxFloor = Math.max(hero.maxFloor || 1, floor);
    const plan = this.fate.run.now;
    this.theme = floorTheme(plan.theme, floor);
    do this.dungeon = generateDungeon(floor, this.theme, plan.layout); while (!this.dungeon.connected);
    this.world = buildWorld(this.scene, this.dungeon, this.theme, this.lights);
    applyTheme(this.scene, this.lights, this.theme);
    const d = this.dungeon;
    const [sx, sz] = d.tileCenter(d.start.cx, d.start.cy);
    const p = this.player;
    p.pos.set(sx, 0, sz); p.dash = null; p.dead = false; p.buffs = p.buffs.filter((b) => b.shrine);
    p.cds.fill(0); this.nearStairs = false;
    hero.potions = this.maxPotions();
    this.flow = new Int32Array(d.W * d.H); p.lastTile = -1;
    this.populate();
    this.merchant = null; this.nearMerchant = false;
    if (isShopFloor(floor)) {
      // the merchant sets up in the safe starting room, so you can gear up before the boss
      const r = d.start;
      let mx = sx, mz = sz - 2 * TS;
      for (const [ox, oz] of [[0, -2], [2, 0], [-2, 0], [0, 2], [0, -1], [1, 0]]) {
        const tx = r.cx + ox, tz = r.cy + oz;
        if (d.isFloor(tx, tz) && d.isFloor(tx, tz - 1) && d.isFloor(tx - 1, tz) && d.isFloor(tx + 1, tz)) { [mx, mz] = d.tileCenter(tx, tz); break; }
      }
      const mesh = buildMerchant();
      mesh.position.set(mx, 0, mz + 1.2);
      this.scene.add(mesh);
      this.merchant = { x: mx, z: mz, mesh };
      ensureShop(hero, floor);
      setTimeout(() => this.ui.toast('🛒 A travelling merchant has set up shop nearby', 'epic'), 1500);
    }
    this.recompute();
    p.hp = this.stats.maxHp; p.mana = this.stats.maxMana;
    this.camera.position.set(sx, 16, sz + 10);
    this.ui.onFloorLoaded(floor, this.theme, d.isBoss);
    saveHero(hero);
    this.fate.onFloor();
    this.fetchKits();
  }

  // Quietly fetch the other themes, one at a time, so doors open without a wait.
  async fetchKits() {
    if (this._fetching) return; this._fetching = true;
    for (const id of ['crypt', 'caves', 'nest', 'frozen', 'hell', 'storm', 'swamp', 'abyss']) if (!getKit(id)) { await new Promise((r) => setTimeout(r, 1500)); try { await loadKit(id); } catch {} }
    this._fetching = false;
  }

  maxPotions() { return Math.max(1, 4 + Math.floor((this.hero.level || 1) / 15) + this.fate.extraPotions()); }
  makeItem(o) { return generateItem({ floor: this.hero.floor, mf: this.stats.mf, ...o }); }

  // Monster density multiplier from Options (High by default).
  densityMult() { return Math.min(2.6, ({ normal: 1, high: 1.6, swarm: 2.4 }[this.hero.settings.density || 'high'] || 1.6) * this.fate.density()); }

  // One pack of monsters (normal, champion or rare-elite) belonging to an area, so it can respawn later.
  spawnPack(cx, cz, area, { small = false, roam = false, noElite = false } = {}) {
    const floor = this.hero.floor, archs = Object.keys(ARCHETYPES);
    const F = this.fate, odds = F.eliteOdds(), r = Math.random() / odds;
    F.faction = randi(0, 1);
    const elite = noElite && odds < 9 ? 0 : r < (0.06 + Math.min(0.08, floor * 0.002)) / (odds > 9 ? 100 : 1) ? 2 : r < 0.18 ? 1 : 0;
    const arch = F.pickArch(weighted(archs, (a) => ARCHETYPES[a].weight));
    const def = ARCHETYPES[arch];
    let n = def.group ? randi(def.group[0], def.group[1]) : randi(2, 4);
    if (small) n = Math.max(2, n - 1);
    const out = [];
    if (elite === 1) { const mods = rollEliteMods(1); for (let i = 0; i < Math.min(n, 3); i++) out.push(this.spawnAt(arch, cx, cz, 1.6, { elite: 1, mods })); }
    else if (elite === 2) {
      out.push(this.spawnAt(arch, cx, cz, 0.5, { elite: 2, mods: rollEliteMods(randi(2, Math.min(4, 2 + Math.floor(floor / 15)))) }));
      for (let i = 0; i < randi(2, 4); i++) out.push(this.spawnAt(weighted(archs, (a) => ARCHETYPES[a].weight), cx, cz, 2));
    } else for (let i = 0; i < n; i++) out.push(this.spawnAt(arch, cx, cz, 1.8));
    for (const e of out) { e.area = area; if (roam) { e.roam = true; e.roamRoom = -1; } }
    if (area) area.spawned += out.length;
    return out;
  }

  populate() {
    const d = this.dungeon, floor = this.hero.floor, dm = this.densityMult();
    this.areas = []; this.hunterT = rand(15, 25); this.areaT = 0;
    const [sx, sz] = d.tileCenter(d.start.cx, d.start.cy);
    d.rooms.forEach((room, ri) => {
      if (room === d.start) return;
      if (d.isBoss && room === d.end) return;
      const [ax, az] = d.tileCenter(room.cx, room.cy);
      const packs = clamp(Math.round((room.w * room.h / 45 + rand(-0.5, 1) + floor * 0.02) * dm), 1, 7);
      const area = { x: ax, z: az, room, packs, spawned: 0, lastSeen: -1e9, respawnAt: 0 };
      this.areas.push(area);
      for (let k = 0; k < packs; k++) this.spawnPack(...d.randomPointInRoom(room, 2), area);
      if (chance(0.35)) this.addProp('chest', ...d.randomPointInRoom(room, 1));
      for (let i = 0; i < randi(0, 3); i++) this.addProp('pot', ...d.randomPointInRoom(room, 0));
    });
    // corridor packs, spaced out and kept away from the entrance
    const corr = [];
    for (let y = 1; y < d.H - 1; y++) for (let x = 1; x < d.W - 1; x++) if (d.isFloor(x, y) && d.roomOf[y * d.W + x] < 0 && d.isFloor(x + 1, y) && d.isFloor(x, y + 1)) corr.push([x, y]);
    shuffle(corr);
    const want = Math.round((corr.length / 45) * dm), placed = [];
    for (const [x, y] of corr) {
      if (placed.length >= want) break;
      const [wx, wz] = d.tileCenter(x, y);
      if (dist2(wx, wz, sx, sz) < 24 * 24 || placed.some(([px, pz]) => dist2(px, pz, wx, wz) < 16 * 16)) continue;
      placed.push([wx, wz]);
      const area = { x: wx, z: wz, tile: [x, y], packs: 1, spawned: 0, lastSeen: -1e9, respawnAt: 0 };
      this.areas.push(area);
      this.spawnPack(wx, wz, area, { small: true });
    }
    // packs that wander from room to room
    if (!d.isBoss) {
      const rooms = d.rooms.filter((r) => r !== d.start);
      for (let i = 0; i < Math.min(8, Math.round((2 + floor / 20) * dm)); i++) this.spawnPack(...d.randomPointInRoom(pick(rooms), 2), null, { roam: true, noElite: true });
    }
    if (!d.isBoss && chance(0.65)) {
      const room = pick(d.rooms.filter((r) => r !== d.start));
      if (room) this.addProp('shrine', ...d.randomPointInRoom(room, 2));
    }
    if (d.isBoss) {
      const [bx, bz] = d.tileCenter(d.end.cx, d.end.cy);
      this.boss = createEnemy(this, 'brute', bx, bz, { boss: true, ...this.fate.bossOf() });
    }
  }

  // Areas you have left behind refill; hunting packs keep arriving from out of sight.
  updateSpawns(dt) {
    const p = this.player, d = this.dungeon, now = this.hero.playTime;
    if (p.dead || !this.areas) return;
    this.areaT -= dt;
    if (this.areaT <= 0) {
      this.areaT = 1.5;
      const alive = new Map();
      for (const e of this.enemies) if (!e.dead && e.area) alive.set(e.area, (alive.get(e.area) || 0) + 1);
      for (const a of this.areas) {
        if (dist2(a.x, a.z, p.pos.x, p.pos.z) < 36 * 36) { a.lastSeen = now; continue; }
        if (now - a.lastSeen < 20 || now - a.respawnAt < 40 || (alive.get(a) || 0) >= a.spawned * 0.4) continue;
        a.respawnAt = now; a.spawned = alive.get(a) || 0;
        for (let k = 0; k < a.packs; k++) this.spawnPack(...(a.room ? d.randomPointInRoom(a.room, 2) : d.tileCenter(...a.tile)), a, { small: !a.room });
      }
    }
    if (d.isBoss) return;
    this.hunterT -= dt;
    if (this.hunterT <= 0) {
      this.hunterT = rand(16, 28) / this.densityMult() * this.fate.spawnRate();
      if (this.enemies.length > 260) return;
      for (let t = 0; t < 30; t++) {
        const a = rand(0, Math.PI * 2), r = rand(22, 30);
        const x = p.pos.x + Math.sin(a) * r, z = p.pos.z + Math.cos(a) * r;
        if (!this.fits(x, z, 0.6) || hasLOS(d, p.pos.x, p.pos.z, x, z)) continue;
        for (const e of this.spawnPack(x, z, null, { small: true, noElite: true })) { e.aggro = true; e.hunter = true; }
        break;
      }
    }
  }

  // Lazily built distance map toward a room centre, used by roaming packs to path between rooms.
  roomFlow(ri) {
    this._roomFlow = this._roomFlow || new Map();
    if (this._roomFlow.has(ri)) return this._roomFlow.get(ri);
    const d = this.dungeon, r = d.rooms[ri], f = new Int16Array(d.W * d.H).fill(-1);
    const q = [r.cy * d.W + r.cx]; f[q[0]] = 0;
    for (let i = 0; i < q.length; i++) {
      const c = q[i], x = c % d.W, y = (c / d.W) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = (y + dy) * d.W + x + dx; if (d.grid[n] === FLOOR && f[n] < 0) { f[n] = f[c] + 1; q.push(n); } }
    }
    this._roomFlow.set(ri, f);
    return f;
  }

  spawnAt(arch, cx, cz, spread, opts) {
    for (let t = 0; t < 8; t++) {
      const x = cx + rand(-spread, spread), z = cz + rand(-spread, spread);
      if (this.dungeon.walkable(x, z)) return createEnemy(this, arch, x, z, opts);
    }
    return createEnemy(this, arch, cx, cz, opts);
  }

  addProp(kind, x, z) {
    let mesh, data = { kind, x, z, used: false };
    if (kind === 'chest') { mesh = buildChest(); mesh.rotation.y = rand(-0.6, 0.6); }
    else if (kind === 'pot') mesh = buildPot();
    else { data.shrine = pick(SHRINES); mesh = buildShrine(data.shrine.color); }
    mesh.position.set(x, 0, z);
    data.mesh = mesh;
    this.scene.add(mesh);
    this.props.push(data);
  }

  descend() {
    if (this.player.dead || !this.nearStairs) return;
    this.fate.leave();
  }

  // ---------- flow field toward the player ----------
  updateFlow() {
    const d = this.dungeon, p = this.player;
    const tx = Math.floor(p.pos.x / TS), ty = Math.floor(p.pos.z / TS);
    const t = ty * d.W + tx;
    if (t === p.lastTile || !d.isFloor(tx, ty)) return;
    p.lastTile = t;
    const f = this.flow; f.fill(-1);
    const q = new Int32Array(d.W * d.H); let qh = 0, qt = 0;
    q[qt++] = t; f[t] = 0;
    while (qh < qt) {
      const c = q[qh++], x = c % d.W, y = (c / d.W) | 0;
      if (f[c] > 40) continue;
      for (let k = 0; k < 4; k++) {
        const nx = x + (k === 0 ? 1 : k === 1 ? -1 : 0), ny = y + (k === 2 ? 1 : k === 3 ? -1 : 0);
        const n = ny * d.W + nx;
        if (nx < 0 || ny < 0 || nx >= d.W || ny >= d.H || d.grid[n] !== FLOOR || f[n] >= 0) continue;
        f[n] = f[c] + 1; q[qt++] = n;
      }
    }
  }
  flowDir(x, z) {
    const d = this.dungeon, tx = Math.floor(x / TS), ty = Math.floor(z / TS);
    const c = this.flow[ty * d.W + tx];
    let best = null, bv = c < 0 ? 1e9 : c;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      if (!dx && !dy) continue;
      const nx = tx + dx, ny = ty + dy;
      if (!d.isFloor(nx, ny)) continue;
      if (dx && dy && (!d.isFloor(tx + dx, ty) || !d.isFloor(tx, ty + dy))) continue;
      const v = this.flow[ny * d.W + nx];
      if (v >= 0 && v < bv) { bv = v; best = [nx, ny]; }
    }
    if (!best) return [0, 0];
    const [cx, cz] = d.tileCenter(best[0], best[1]);
    const ddx = cx - x, ddz = cz - z, l = Math.hypot(ddx, ddz) || 1;
    return [ddx / l, ddz / l];
  }

  // ---------- helpers used by skills/combat ----------
  schedule(delay, fn) { this.timers.push({ t: delay, fn }); }
  shake(a) { if (this.hero.settings.shake !== false) this.camShake = Math.max(this.camShake, a); }

  findTarget(range, from = this.player.pos) {
    let best = null, bd = range * range;
    for (const e of this.activeEnemies) {
      if (e.dead || e.peaceful) continue;
      const d = dist2(e.pos.x, e.pos.z, from.x, from.z) - (e.radius * e.radius);
      if (d < bd && hasLOS(this.dungeon, from.x, from.z, e.pos.x, e.pos.z)) { bd = d; best = e; }
    }
    return best;
  }

  aoePlayer(x, z, r, opts) {
    for (const e of this.activeEnemies) {
      if (e.dead) continue;
      const rr = r + e.radius;
      if (dist2(e.pos.x, e.pos.z, x, z) <= rr * rr) playerHit(this, e, opts);
    }
  }
  aoeRaw(x, z, r, amount, elem) {
    for (const e of this.activeEnemies) {
      if (e.dead) continue;
      if (dist2(e.pos.x, e.pos.z, x, z) <= (r + e.radius) ** 2) {
        e.hp -= amount; this.fx.text(e.pos.x, 1.5, e.pos.z, fmt(amount), 'fire');
        if (e.hp <= 0) killEnemy(this, e);
      }
    }
  }
  // Telegraphed enemy area attack.
  enemyAoe(x, z, r, dmg, elem, delay, src = null) {
    const col = ELEM_COLORS[elem] || 0xff3020;
    if (delay > 0.05) this.fx.telegraph(x, z, r, delay, elem === 'phys' ? 0xff3020 : col);
    const go = () => {
      if (src && src.dead && src.def.ai !== 'bomber') return;
      this.fx.flash(x, z, r, col, 0.3, 0.6);
      this.fx.burst(x, 0.4, z, col, 14, 5, 0.4);
      const p = this.player;
      if (!p.dead && dist2(p.pos.x, p.pos.z, x, z) <= (r + p.radius) ** 2) hurtPlayer(this, dmg, elem, src, src ? src.level : this.floorLevel);
      for (const m of [...this.minions]) if (dist2(m.pos.x, m.pos.z, x, z) <= (r + 0.4) ** 2) this.hurtMinion(m, dmg);
      this.fate.crossfire(x, z, r, dmg, src);
    };
    if (delay > 0) this.schedule(delay, go); else go();
  }

  spawnProjectile(o) {
    let pr = this.projPool.pop();
    if (!pr) {
      const mesh = new THREE.Mesh(GEO.sphere(), basic(0xffffff));
      pr = { mesh };
    }
    pr.mesh.material = basic(o.color ?? 0xffffff);
    const sz = o.size || 0.25;
    pr.mesh.scale.set(sz, sz, sz);
    if (o.elem === 'phys' && o.owner === 'player' && sz < 0.4) pr.mesh.scale.set(sz * 0.5, sz * 0.5, sz * 2.4);
    Object.assign(pr, { owner: o.owner, x: o.x, z: o.z, ang: o.ang, speed: o.speed, life: (o.range || 14) / o.speed, size: sz,
      elem: o.elem, pierce: o.pierce || 0, explode: o.explode || 0, homing: !!o.homing, wobble: !!o.wobble, hitOpts: o.hitOpts,
      split: o.split, exploded: false, dmg: o.dmg, src: o.src, color: o.color, hit: new Set(), t: 0, noSplit: !!o.noSplit, bounce: o.owner === 'player' ? this.fate.n('rubber') * 2 : 0 });
    pr.mesh.position.set(o.x, 1, o.z);
    pr.mesh.rotation.y = o.ang;
    this.scene.add(pr.mesh);
    this.projectiles.push(pr);
    return pr;
  }

  addHazard(h) {
    h.t = h.duration; h.tickT = 0;
    h.vis = this.fx.zone(h.x, h.z, h.radius, h.color, 0.14);
    this.hazards.push(h);
  }

  spawnMeteorVisual(x, z, delay) {
    const m = new THREE.Mesh(GEO.sphere(), basic(0xff6020));
    m.scale.setScalar(0.8);
    this.scene.add(m);
    const start = performance.now();
    const step = () => {
      const t = (performance.now() - start) / 1000 / delay;
      if (t >= 1 || !this.running) { this.scene.remove(m); return; }
      m.position.set(x - 6 * (1 - t), 14 * (1 - t) + 0.5, z - 3 * (1 - t));
      this.fx.burst(m.position.x, m.position.y, m.position.z, 0xff8030, 2, 1, 0.3, 0);
      requestAnimationFrame(step);
    };
    step();
  }

  addBuff(b) {
    const p = this.player;
    const ex = p.buffs.find((x) => x.id === b.id);
    if (ex) Object.assign(ex, b, { t: b.duration });
    else p.buffs.push({ ...b, t: b.duration });
    this.recompute();
  }

  addOrbit(o) {
    this.removeOrbit(o.id);
    const meshes = [];
    for (let i = 0; i < o.count; i++) {
      const m = new THREE.Mesh(o.id === 'orbitblades' ? GEO.box() : GEO.oct(), basic(o.color));
      m.scale.set(0.35, 0.12, o.id === 'orbitblades' ? 0.7 : 0.35);
      if (o.id !== 'orbitblades') m.scale.set(0.35, 0.45, 0.35);
      this.scene.add(m); meshes.push(m);
    }
    this.orbits.push({ ...o, t: o.duration, ang: 0, meshes, hitCd: new Map() });
  }
  removeOrbit(id) {
    const i = this.orbits.findIndex((o) => o.id === id);
    if (i >= 0) { for (const m of this.orbits[i].meshes) this.scene.remove(m); this.orbits.splice(i, 1); }
  }

  spawnMinion(kind, sk, rank, flags = {}) {
    const p = this.player, s = this.stats;
    const mine = this.minions.filter((m) => m.kind === kind);
    if (mine.length >= sk.max) { const old = mine[0]; this.removeMinion(old, true); }
    const mesh = flags.mesh || buildMinion(kind);
    const a = rand(0, Math.PI * 2);
    let x = p.pos.x + Math.sin(a) * 1.5, z = p.pos.z + Math.cos(a) * 1.5;
    if (flags.at) [x, z] = flags.at;
    if (!this.dungeon.walkable(x, z)) { x = p.pos.x; z = p.pos.z; }
    mesh.position.set(x, 0, z);
    // green ally ring, like the coloured rings under elites
    const ring = new THREE.Mesh(GEO.ring(), basic(0x40ff80, 0.75, true));
    ring.scale.setScalar(0.75); ring.position.y = 0.05;
    mesh.add(ring);
    this.scene.add(mesh);
    const maxHp = s.maxHp * 0.45 * sk.hpMult * (1 + s.minionHp / 100) * (1 + 0.1 * (rank - 1));
    this.minions.push({ kind, mesh, pos: mesh.position, hp: maxHp, maxHp, radius: 0.4, atkT: 0, target: null,
      ranged: kind === 'imp', speed: kind === 'wolf' ? 7.5 : 5.5, dmgMult: sk.dmgMult * (1 + s.minionDmg / 100) * (1 + 0.15 * (rank - 1)),
      elem: kind === 'imp' ? 'fire' : 'phys', facing: 0, retarget: 0, martyr: !!flags.martyr, frenzied: !!flags.frenzied });
    this.fx.burst(x, 0.5, z, 0x80ff80, 12, 4, 0.5);
    if (!flags.at) this.fx.emote(x, 1.7, z, '❤', '');
    return this.minions[this.minions.length - 1];
  }
  hurtMinion(m, dmg) {
    m.hp -= dmg * 0.6;
    if (m.hp <= 0) this.removeMinion(m);
  }
  removeMinion(m, replaced = false) {
    m.dead = true;
    if (m.martyr && !replaced) {
      // Martyrs augment: a fallen minion goes out with a bang
      this.fx.flash(m.pos.x, m.pos.z, 3, 0xff8040, 0.35, 0.7); this.fx.burst(m.pos.x, 0.6, m.pos.z, 0xff8040, 18, 6, 0.5);
      this.aoePlayer(m.pos.x, m.pos.z, 3, { mult: 1.5 * m.dmgMult, elem: 'fire', proc: true });
    }
    this.fx.burst(m.pos.x, 0.6, m.pos.z, 0xd0d0d0, 10, 3, 0.4);
    this.scene.remove(m.mesh);
    const i = this.minions.indexOf(m);
    if (i >= 0) this.minions.splice(i, 1);
  }

  dashPlayer(fx, fz, dist, time, pathOpts, onDone, leap = false) {
    const p = this.player;
    if (time <= 0.02) {
      // blink: step along until blocked
      const steps = Math.ceil(dist / 0.3);
      for (let i = 0; i < steps; i++) {
        const nx = p.pos.x + fx * 0.3, nz = p.pos.z + fz * 0.3;
        if (!this.fits(nx, nz, p.radius)) break;
        p.pos.x = nx; p.pos.z = nz;
      }
      p.invuln = Math.max(p.invuln, 0.2);
      onDone && onDone();
      return;
    }
    p.dash = { vx: (fx * dist) / time, vz: (fz * dist) / time, t: time, total: time, pathOpts, hit: new Set(), onDone, leap };
    p.invuln = Math.max(p.invuln, time + 0.1);
  }

  fits(x, z, r) { const d = this.dungeon; return d.walkable(x - r, z - r) && d.walkable(x + r, z - r) && d.walkable(x - r, z + r) && d.walkable(x + r, z + r); }

  spawnGold(x, z, lvl, mult = 1) {
    const amt = Math.max(1, Math.round(power(lvl) * rand(3, 8) * mult * (1 + this.stats.gf / 100)));
    const mesh = buildGold(mult), a = rand(0, 6.283), r = rand(0.3, 1.3); let gx = x + Math.sin(a) * r, gz = z + Math.cos(a) * r;
    if (!this.dungeon.walkable(gx, gz)) { gx = x; gz = z; }
    mesh.position.set(x, 0, z); this.scene.add(mesh);
    this.drops.push({ gold: amt, mesh, pos: mesh.position, t: 0, fly: 0, from: [x, z], to: [gx, gz] });
  }

  spawnItem(x, z, opts) {
    const s = this.stats;
    const item = generateItem({ ilvl: opts.ilvl ?? this.floorLevel, floor: this.hero.floor, mf: s.mf, minRarity: opts.minRarity || 0, rarity: opts.rarity });
    const rar = RARITIES[rarityIndex(item.rarity)];
    const mesh = buildDrop(item, rar);
    const a = rand(0, Math.PI * 2), r = rand(0.9, 2.1);
    let px = x + Math.sin(a) * r, pz = z + Math.cos(a) * r;
    if (!this.dungeon.walkable(px, pz)) { px = x; pz = z; }
    mesh.position.set(x, 0, z);
    this.scene.add(mesh);
    const d = { item, mesh, pos: mesh.position, t: rand(0, 6), delay: 0.75, fly: 0, from: [x, z], to: [px, pz] };
    this.drops.push(d); this.tags.tag(d);
    if (rarityIndex(item.rarity) >= 4) {
      sfx('epic');
      this.ui.toast(`${rar.name} drop: ${item.name}!`, item.rarity);
      this.fx.burst(px, 1, pz, rar.hex, 30, 6, 0.9);
    }
  }

  // A monster notices you: "!" and sometimes a one-liner; bosses always deliver their line.
  onAggro(e, loud) {
    if (e.aggro) return;
    e.aggro = true;
    const y = (e.arch === 'brute' || e.boss ? 2.4 : 1.9) * e.scale;
    if (e.boss) { const line = BOSS_LINES[this.theme.id]; this.fx.emote(e.pos.x, y + 0.6, e.pos.z, line, 'line'); this.ui.toast(`${e.name}: "${line}"`, 'boss'); return; }
    if (e.rival) { this.fate.greet(e); return; }
    if (!loud && Math.random() < 0.6) return;
    this.fx.emote(e.pos.x, y, e.pos.z, '!', '');
    if (loud && Math.random() < 0.3) this.schedule(0.35, () => { if (!e.dead) this.fx.emote(e.pos.x, y + 0.2, e.pos.z, pick(BARKS[this.theme.id] || BARKS.crypt), 'line'); });
  }
  // Death "poof": pop, spin and shrink before vanishing.
  updateDying(dt) {
    if (!this.dying) return;
    for (let i = this.dying.length - 1; i >= 0; i--) {
      const d = this.dying[i];
      d.t += dt;
      const k = d.t / 0.32;
      if (k >= 1) { this.scene.remove(d.mesh); this.dying.splice(i, 1); continue; }
      const sc = d.s * (k < 0.25 ? 1 + k * 1.2 : 1.3 * (1 - (k - 0.25) / 0.75));
      d.mesh.scale.setScalar(Math.max(0.01, sc));
      d.mesh.rotation.y += dt * 18;
      d.mesh.position.y = Math.sin(k * Math.PI) * 0.5;
    }
  }

  onEnemyKilled(e, over = 0) {
    const hero = this.hero, s = this.stats;
    if (e.suicide) { this.scene.remove(e.mesh); return; }
    hero.kills = (hero.kills || 0) + 1;
    // confetti + poof
    const cy = 0.8 * e.scale;
    this.fx.burst(e.pos.x, cy, e.pos.z, this.theme.color, 10, 5, 0.6);
    for (const c of [0xffe040, 0xff60a0, 0x60d0ff, 0x80ff60]) this.fx.burst(e.pos.x, cy, e.pos.z, c, e.boss ? 20 : 4, 6, 0.8, 7);
    this.fx.ring(e.pos.x, e.pos.z, 1.2 * e.scale, 0xffffff, 0.3);
    e.bar.visible = false;
    this.fate.onKill(e, over);
    if (e.fowl) { this.scene.remove(e.mesh); return; }
    (this.dying || (this.dying = [])).push({ mesh: e.mesh, t: 0, s: e.mesh.scale.x });
    this.addXp(16.5 * power(e.level) * e.xp * s.xpMult);
    const ilvl = e.level + (e.elite ? 1 : 0) + (e.boss ? 2 : 0);
    // loot
    let items = 0, minR = 0;
    if (e.boss) { items = 5 + randi(0, 2); minR = 2; }
    else if (e.elite === 2) { items = randi(2, 3); minR = 1; }
    else if (e.elite === 1) items = chance(0.6) ? 1 : 0;
    else if (chance(e.minionOf ? 0.02 : e.hunter ? 0.04 : 0.06 * this.fate.lootMult())) items = 1;
    if (e.elite && this.fate.twist === 'giants') items *= 2;
    if (e.elite && s.powers.has('treasure')) items++;
    for (let i = 0; i < items; i++) this.spawnItem(e.pos.x, e.pos.z, { ilvl, minRarity: minR });
    if (e.boss) {
      this.spawnItem(e.pos.x, e.pos.z, { ilvl: ilvl + 1, minRarity: 4 });
      hero.bossKills = (hero.bossKills || 0) + 1;
      this.world.stairs.visible = true;
      this.ui.toast(`${e.name} has been slain!`, 'legendary');
      this.ui.bossBar(null);
      this.shake(0.5);
      for (let i = 0; i < 8; i++) this.spawnGold(e.pos.x, e.pos.z, e.level, 3);
    }
    if (chance(e.boss ? 1 : e.elite ? 0.8 : 0.3 * this.fate.lootMult())) this.spawnGold(e.pos.x, e.pos.z, e.level, (e.elite ? 3 : 1) * this.fate.lootMult());
    if (hero.potions < this.maxPotions() && chance(e.elite ? 0.35 : 0.035)) { hero.potions++; this.fx.text(this.player.pos.x, 2.6, this.player.pos.z, '+1 Potion', 'heal'); }
    if (e.minionOf) e.minionOf.summoned = Math.max(0, (e.minionOf.summoned || 1) - 1);
  }

  addXp(amt) {
    const hero = this.hero;
    hero.xp += amt;
    let need = xpToNext(hero.level);
    let leveled = false;
    while (hero.xp >= need) {
      hero.xp -= need; hero.level++; hero.statPoints += 3; hero.skillPoints += 1; leveled = true;
      if (hero.level === 11) this.ui.toast('⚡ Combo Chain unlocked: alternate skills for bonus damage!', 'epic');
      if (hero.level === 25 || hero.level === 50) this.ui.toast(`⚡ Combo cap raised to ×${hero.level === 25 ? 6 : 8}`, 'epic');
      for (const k in AUG_LEVELS) AUG_LEVELS[k].forEach((lv, t) => { if (hero.level === lv) this.ui.toast(`✨ New augment for ${this.cls.skills[k].name} (Tier ${t ? 'II' : 'I'}): choose it in Skills`, 'epic'); });
      UNLOCK_LEVELS.forEach((lv, i) => {
        if (hero.level >= lv && !hero.skillRanks[i]) { hero.skillRanks[i] = 1; this.ui.toast(`New skill unlocked: ${this.cls.skills[i].name}!`, 'epic'); this.ui.buildSkillButtons(); }
      });
      need = xpToNext(hero.level);
    }
    if (leveled) {
      this.recompute();
      const p = this.player;
      p.hp = this.stats.maxHp; p.mana = this.stats.maxMana;
      this.fx.ring(p.pos.x, p.pos.z, 4, 0xffe080, 0.8);
      this.fx.burst(p.pos.x, 1, p.pos.z, 0xffe080, 40, 7, 1, -1);
      this.ui.toast(`Level up! You are now level ${hero.level}`, 'levelup');
      this.player.hop = 0.6; this.fx.emote(this.player.pos.x, 2.4, this.player.pos.z, '✨', 'big');
      sfx('levelup'); this.vibrate([40, 60, 40]);
      this.ui.markAlerts();
    }
  }

  playerDied() {
    const p = this.player;
    if (p.dead || this.fate.cheatDeath()) return;
    p.dead = true; p.hp = 0; this.nearStairs = false;
    sfx('death');
    const lost = Math.floor(this.hero.gold * 0.05);
    this.hero.gold -= lost;
    this.hero.deaths = (this.hero.deaths || 0) + 1;
    this.fx.burst(p.pos.x, 1, p.pos.z, 0xff2020, 40, 6, 1);
    // the delve ends with you: boons are gone, everything else you own stays
    const run = this.fate.end();
    this.fate.begin(this.hero.floor);
    saveHero(this.hero);
    setTimeout(() => { if (this.player.dead) this.ui.showDeath(lost, run); }, 900);
  }

  respawn(floor) {
    this.player.dead = false;
    this.player.buffs = [];
    this.loadFloor(floor);
  }

  usePotion() {
    const p = this.player, hero = this.hero;
    if (p.dead || p.potionCd > 0 || hero.potions <= 0 || p.hp >= this.stats.maxHp) return;
    hero.potions--; p.potionCd = 1.2;
    sfx('potion');
    this.fate.onPotion();
    healPlayer(this, this.stats.maxHp * 0.45 * this.stats.potionMult);
    p.mana = Math.min(this.stats.maxMana, p.mana + this.stats.maxMana * 0.3);
    p.poisonT = p.burnT = 0;
    this.fx.burst(p.pos.x, 1, p.pos.z, 0xff4060, 16, 3, 0.6, -2);
  }

  // ---------- inventory ----------
  pickup(item) {
    const hero = this.hero;
    const auto = hero.settings.autoSalvage || 0;
    if (rarityIndex(item.rarity) < auto) {
      const v = salvageValue(item);
      hero.essence += v.essence; hero.gold += v.gold;
      this.ui.lootFeed(`♻ ${item.name} → ${v.essence} essence`, item.rarity, true);
      return true;
    }
    if (hero.inventory.length >= INV_SIZE) return false;
    hero.inventory.push(item);
    sfx('loot');
    this.ui.lootFeed(item.name, item.rarity);
    this.ui.markAlerts();
    return true;
  }

  // ---------- main loop ----------
  frame() {
    const raw = Math.min(this.clock.getDelta(), 0.05);
    let dt = raw;
    if (this.hitStopT > 0) { this.hitStopT -= raw; dt *= 0.12; }
    if (this.running && !this.paused) { this.update(dt); this.adaptResolution(raw); }
    // the title screen shows the living grottesca instead of the dungeon
    if (!this.running && !document.getElementById('screen-title').hidden) { this.titleScene.update(raw); this.renderer.render(this.titleScene.scene, this.titleScene.camera); }
    else this.renderer.render(this.scene, this.camera);
  }

  update(dt) {
    const p = this.player, s = this.stats, hero = this.hero;
    this.input.update();
    hero.playTime = (hero.playTime || 0) + dt;

    // timers
    for (let i = this.timers.length - 1; i >= 0; i--) {
      const t = this.timers[i];
      t.t -= dt;
      if (t.t <= 0) { this.timers.splice(i, 1); t.fn(); }
    }

    this.updatePlayer(dt);
    this.updateFlow();
    this.updateSpawns(dt);

    // active enemies
    this.activeEnemies.length = 0;
    for (let i = this.enemies.length - 1; i >= 0; i--) {
      const e = this.enemies[i];
      if (e.dead) { this.enemies.splice(i, 1); continue; }
      const d2 = dist2(e.pos.x, e.pos.z, p.pos.x, p.pos.z);
      e.mesh.visible = d2 < ACTIVE_R2 * 1.2;
      if (d2 < ACTIVE_R2 || e.boss || e.fled) this.activeEnemies.push(e);
    }
    const et = this.fate.enemyTime();
    for (const e of this.activeEnemies) if (!e.dead) { updateEnemy(this, e, dt * et); if (!e.dead) { animateEnemy(this, e, dt); this.fate.dress(e); } }
    this.updateDying(dt);
    this.separate();
    this.updateMinions(dt);
    this.updateProjectiles(dt);
    this.updateHazards(dt);
    this.updateOrbits(dt);
    this.updateDrops(dt);
    this.updateProps(dt);
    this.fx.update(dt);

    // world anim
    const now = performance.now() / 1000;
    this.world.update(dt, now, p.pos, this.zoom);
    this.fate.update(dt);
    this.updateBlobs();

    // camera
    const z = this.zoom * (innerWidth < innerHeight ? 1.4 : 0.88);
    const tx = p.pos.x, tz = p.pos.z + 9.5 * z;
    this.camera.position.x += (tx - this.camera.position.x) * Math.min(1, dt * 8);
    this.camera.position.z += (tz - this.camera.position.z) * Math.min(1, dt * 8);
    this.camera.position.y = 15.5 * z;
    if (this.camShake > 0) {
      this.camShake = Math.max(0, this.camShake - dt);
      this.camera.position.x += rand(-1, 1) * this.camShake * 0.6;
      this.camera.position.z += rand(-1, 1) * this.camShake * 0.6;
    }
    this.camera.lookAt(this.camera.position.x, 0, this.camera.position.z - 9.5 * z);
    this.camera.updateMatrixWorld(); this.tags.update(this.drops, this.camera, p.pos);
    const camDist = 18.2 * z;
    this.scene.fog.near = camDist + 2; this.scene.fog.far = camDist + 26;
    this.lights.player.position.set(p.pos.x, 4.5, p.pos.z + 1);

    // HUD
    this.mapT -= dt;
    if (this.mapT <= 0) { this.mapT = 0.2; this.ui.updateMinimap(this); }
    this.ui.updateHud(this);
    this.saveT += dt;
    if (this.saveT > 20) { this.saveT = 0; saveHero(hero); }
  }

  updatePlayer(dt) {
    const p = this.player, s = this.stats, input = this.input, hero = this.hero;
    if (p.dead) { p.mesh.rotation.z = Math.min(Math.PI / 2, p.mesh.rotation.z + dt * 4); return; }
    p.mesh.rotation.z = 0;

    // regen and timers
    p.hp = Math.min(s.maxHp, p.hp + s.hpRegen * s.healMult * dt);
    p.mana = Math.min(s.maxMana, p.mana + s.manaRegen * dt);
    for (let i = 0; i < 5; i++) if (p.cds[i] > 0) p.cds[i] -= dt;
    p.atkT -= dt; p.castLock -= dt; p.invuln -= dt; p.potionCd -= dt; p.swing -= dt;
    p.phoenixCd -= dt; p.secondWindCd -= dt; p.hurtFlash -= dt;
    if (p.chillT > 0) p.chillT -= dt;
    if (p.burnT > 0) { p.burnT -= dt; p.hp -= p.burnDps * dt * (1 - s.res.fire / 100); }
    if (p.poisonT > 0) { p.poisonT -= dt; p.hp -= p.poisonDps * dt * (1 - s.res.poison / 100); }
    if (p.hp <= 0 && !p.dead) {
      if (s.powers.has('phoenix') && p.phoenixCd <= 0) { p.phoenixCd = 90; p.hp = s.maxHp * 0.5; p.invuln = 2; p.burnT = p.poisonT = 0; this.ui.toast('🔥 Phoenix Heart revives you!', 'legendary'); }
      else { this.playerDied(); return; }
    }
    if (p.soulT > 0) { p.soulT -= dt; if (p.soulT <= 0) p.souls = 0; }

    // buffs
    let changed = false;
    for (let i = p.buffs.length - 1; i >= 0; i--) {
      const b = p.buffs[i];
      b.t -= dt;
      if (b.pulse) {
        b.pulse.t -= dt;
        if (b.pulse.t <= 0) {
          b.pulse.t = b.pulse.interval;
          const r = b.pulse.radius * (1 + s.aoe / 100), col = ELEM_COLORS[b.pulse.elem];
          if (b.id === 'whirlwind') this.fx.arc(p.pos.x, p.pos.z, 0, r, 360, col, 0.2);
          else { this.fx.ring(p.pos.x, p.pos.z, r, col, 0.3); }
          if (b.pulse.elem === 'light') {
            for (const e of this.activeEnemies) if (!e.dead && dist2(e.pos.x, e.pos.z, p.pos.x, p.pos.z) < r * r && chance(0.5)) this.fx.bolt([[p.pos.x, 1.2, p.pos.z], [e.pos.x, 1, e.pos.z]], col, 0.12);
          }
          if (b.pulse.pull) pullIn(this, p.pos, r, b.pulse.pull * 0.4);
          this.aoePlayer(p.pos.x, p.pos.z, r, { mult: b.pulse.mult, elem: b.pulse.elem, skill: b.id, rank: b.pulse.rank });
        }
      }
      if (b.t <= 0) { p.buffs.splice(i, 1); changed = true; }
    }
    if (changed) this.recompute();

    // power ticks
    if (s.powers.has('inferno')) {
      p.trailT -= dt;
      if (p.trailT <= 0 && input.moveLen > 0.2) { p.trailT = 0.35; this.addHazard({ owner: 'player', x: p.pos.x, z: p.pos.z, radius: 1.3, duration: 2.5, tick: 0.5, hitOpts: { mult: 0.25, elem: 'fire', status: 'burn', statusChance: 0.5, proc: true, noText: false }, color: 0xff5010 }); }
    }
    if (s.powers.has('staticfield')) {
      p.staticT -= dt;
      if (p.staticT <= 0) {
        p.staticT = 1;
        let n = 0;
        for (const e of this.activeEnemies) {
          if (e.dead || n >= 3 || dist2(e.pos.x, e.pos.z, p.pos.x, p.pos.z) > 49) continue;
          n++;
          this.fx.bolt([[p.pos.x, 1.3, p.pos.z], [e.pos.x, 1, e.pos.z]], 0x80d0ff, 0.15);
          playerHit(this, e, { mult: 0.6, elem: 'light', status: 'shock', statusChance: 0.3, proc: true });
        }
      }
    }
    if (s.powers.has('meteoric')) {
      p.meteorT -= dt;
      if (p.meteorT <= 0) {
        const t = this.findTarget(12);
        if (t) {
          p.meteorT = 4;
          const x = t.pos.x, z = t.pos.z;
          this.fx.telegraph(x, z, 3, 0.8, 0xff6020);
          this.spawnMeteorVisual(x, z, 0.8);
          this.schedule(0.8, () => { this.fx.flash(x, z, 3, 0xff6020, 0.4, 0.8); this.fx.burst(x, 0.5, z, 0xff6020, 24, 8, 0.6); this.aoePlayer(x, z, 3, { mult: 3, elem: 'fire', status: 'burn', statusChance: 1, proc: true }); });
        }
      }
    }

    // dash movement
    if (p.dash) {
      const d = p.dash;
      d.t -= dt;
      moveWithCollision(this.dungeon, p.pos, d.vx * dt, d.vz * dt, p.radius);
      if (d.leap) p.mesh.position.y = Math.sin((1 - d.t / d.total) * Math.PI) * 2.2;
      if (d.pathOpts) for (const e of this.activeEnemies) {
        if (e.dead || d.hit.has(e)) continue;
        if (dist2(e.pos.x, e.pos.z, p.pos.x, p.pos.z) < (1.4 + e.radius) ** 2) { d.hit.add(e); playerHit(this, e, d.pathOpts); }
      }
      this.fx.burst(p.pos.x, 0.8, p.pos.z, 0xffffff, 1, 1, 0.3, 0);
      if (d.t <= 0) { p.dash = null; p.mesh.position.y = 0; d.onDone && d.onDone(); }
      return;
    }

    // movement
    const spd = s.moveSpeed * (p.chillT > 0 ? 0.65 : 1);
    let moving = false;
    const ice = this.fate.twist === 'ice';
    if (ice) this.fate.slide(p.castLock <= 0 ? input.mx * input.moveLen : 0, p.castLock <= 0 ? input.mz * input.moveLen : 0, spd, dt);
    if (input.moveLen > 0.12 && p.castLock <= 0) {
      if (!ice) moveWithCollision(this.dungeon, p.pos, input.mx * spd * dt * input.moveLen, input.mz * spd * dt * input.moveLen, p.radius);
      if (p.swing <= 0) p.facing = Math.atan2(input.mx, input.mz);
      moving = true;
    }

    // attacks and skills
    const skills = this.cls.skills;
    const nowMs = performance.now();
    for (let i = 1; i < 5; i++) {
      const aimed = input.fire[i];
      if (aimed && nowMs - aimed.t > 600) { input.fire[i] = null; continue; }
      if (!(aimed || input.wants(i)) || !hero.skillRanks[i] || p.cds[i] > 0 || p.castLock > 0) continue;
      const sk = effectiveSkill(this, i);
      const cost = skillCost(this, sk);
      if (s.powers.has('bloodpact')) {
        const hpCost = cost * s.maxHp * 0.004;
        if (p.hp <= hpCost + 1) continue;
        p.hp -= hpCost;
      } else {
        if (p.mana < cost) { this.ui.flashMana(); input.fire[i] = null; input.consume(i); continue; }
        p.mana -= cost;
      }
      const target = aimed ? this.aimTarget(sk, aimed) : this.findTarget(skillRange(sk) + 2);
      castSkill(this, i, target);
      input.fire[i] = null; input.consume(i);
      p.cds[i] = (sk.cd || 0) * (1 - s.cdr / 100);
      this.fate.onCast(i, target, cost);
      p.castLock = 0.12; p.atkT = Math.max(p.atkT, 0.15);
    }
    // Basic attack. Tap = strike the nearest enemy (walking to it if needed); hold = keep attacking.
    const sk0 = effectiveSkill(this, 0), melee = sk0.type === 'melee', range = skillRange(sk0);
    const rate = () => 1 / (s.attacksPerSec * (melee ? sk0.speed || 1 : 1));
    const pressed = input.wants(0);
    if (moving) p.chase = null;
    if (p.chase && (p.chase.dead || (p.chaseT -= dt) <= 0)) p.chase = null;
    const auto = hero.settings.autoAttack && !moving && !p.chase ? this.findTarget(range + (melee ? 1.5 : 1)) : null;
    if ((pressed || p.chase || auto) && p.castLock <= 0) {
      let t = p.chase || auto || this.findTarget(melee ? (moving ? range + 1 : 8) : range + 1);
      const reach = t ? Math.sqrt(dist2(t.pos.x, t.pos.z, p.pos.x, p.pos.z)) - t.radius : Infinity;
      if (melee && t && reach > range * 0.85) {
        if (!moving) {
          // close the distance; keep chasing briefly after a tap so one tap is enough
          if (p.chase !== t) { p.chase = t; p.chaseT = 2; }
          const dx = t.pos.x - p.pos.x, dz = t.pos.z - p.pos.z, l = Math.hypot(dx, dz) || 1;
          let mx = dx / l, mz = dz / l;
          if (!hasLOS(this.dungeon, p.pos.x, p.pos.z, t.pos.x, t.pos.z, true)) { p.chase = null; }
          moveWithCollision(this.dungeon, p.pos, mx * spd * dt, mz * spd * dt, p.radius);
          if (p.swing <= 0) p.facing = Math.atan2(dx, dz);
          moving = true;
        } else if (pressed && p.atkT <= 0) { castSkill(this, 0, null); p.atkT = rate(); input.consume(0); }
      } else if (p.atkT <= 0) {
        castSkill(this, 0, t);
        p.atkT = rate();
        input.consume(0);
        if (!input.isHeld(0)) p.chase = null;
      }
    }
    if (input.potion || input.kbPotion) { this.usePotion(); input.potion = false; }

    this.updateAim();

    // model anim
    p.mesh.rotation.y = p.facing;
    const u = p.mesh.userData, body = u.body;
    const now = performance.now() / 1000;
    const step = Math.sin(now * 12);
    // bouncy walk, idle breathing, a happy hop on level up, a squish when hurt
    if (p.hop > 0) p.hop -= dt;
    const hop = p.hop > 0 ? Math.sin((1 - p.hop / 0.6) * Math.PI) * 0.9 : 0;
    body.position.y = (moving ? Math.abs(step) * 0.09 : 0) + hop;
    const squish = p.hurtFlash > 0 ? 0.85 : moving ? 1 + Math.abs(step) * 0.04 : 1 + Math.sin(now * 2.2) * 0.02;
    body.scale.set(2 - squish, squish, 2 - squish);
    body.rotation.z = moving ? step * 0.06 : 0;
    u.legs[0].rotation.x = moving ? step * 0.75 : 0; u.legs[1].rotation.x = moving ? -step * 0.75 : 0;
    u.leftArm.rotation.x = moving ? -step * 0.6 : Math.sin(now * 2.2) * 0.05;
    if (p.swing > 0) u.rightArm.rotation.x = -2.7 + (1 - p.swing / 0.25) * 2.3;
    else u.rightArm.rotation.x = moving ? step * 0.6 : -0.15;
    if (hop) { u.leftArm.rotation.x = -2.6; u.rightArm.rotation.x = -2.6; }
    if (u.cape) u.cape.rotation.x = moving ? 0.45 + Math.sin(now * 14) * 0.12 : 0.08 + Math.sin(now * 1.6) * 0.04;
    u.floaty.position.y = u.floatyY + Math.sin(now * 2.4) * 0.06; u.floaty.rotation.y += dt * 1.2;
    tickBlink(p.mesh, dt);
    p.mesh.visible = !(p.invuln > 0 && p.invuln < 1.5 && !p.dash && Math.floor(now * 20) % 2 === 0 && s.powers.has('phoenix') && p.phoenixCd > 85);

    // reveal map
    const d = this.dungeon, ptx = Math.floor(p.pos.x / TS), pty = Math.floor(p.pos.z / TS);
    for (let y = pty - 7; y <= pty + 7; y++) for (let x = ptx - 7; x <= ptx + 7; x++) if (x >= 0 && y >= 0 && x < d.W && y < d.H) d.explored[y * d.W + x] = 1;

    // stairs
    const st = this.world.stairsPos;
    this.nearStairs = this.world.stairs.visible && dist2(st.x, st.z, p.pos.x, p.pos.z) < 2.6 * 2.6;
    this.nearMerchant = !!this.merchant && dist2(this.merchant.x, this.merchant.z, p.pos.x, p.pos.z) < 3.2 * 3.2;
    if (this.merchant) this.merchant.mesh.userData.lantern.scale.setScalar(0.45 * (0.9 + Math.sin(now * 7) * 0.1));
  }

  // Turn a drag-aim vector from a skill button into a target for castSkill.
  aimTarget(sk, a) {
    const p = this.player;
    const reach = sk.type === 'ground' ? 12 : sk.type === 'dash' ? sk.dist || 8 : sk.type === 'nova' ? 0 : 10;
    const d = Math.max(1.5, a.len * reach);
    const x = p.pos.x + a.x * d, z = p.pos.z + a.z * d;
    if (sk.type === 'chain') return this.findTargetNoLos(x, z, 6, new Set()) || null;
    return { pos: { x, z }, radius: 0, fake: true };
  }
  updateAim() {
    const input = this.input, p = this.player;
    const i = input.aim.findIndex((a) => a);
    if (i < 0) { this.aimLine.visible = this.aimRing.visible = false; return; }
    const sk = this.cls.skills[i], t = this.aimTarget(sk, input.aim[i]);
    if (!t) { this.aimLine.visible = this.aimRing.visible = false; return; }
    const dx = t.pos.x - p.pos.x, dz = t.pos.z - p.pos.z, l = Math.hypot(dx, dz);
    this.aimLine.visible = true;
    this.aimLine.position.set(p.pos.x, 0.12, p.pos.z);
    this.aimLine.rotation.y = Math.atan2(dx, dz);
    this.aimLine.scale.set(1, 1, Math.max(1, l));
    const r = sk.type === 'ground' ? sk.radius * (1 + this.stats.aoe / 100) : sk.type === 'dash' && sk.radius ? sk.radius : 0;
    this.aimRing.visible = r > 0;
    if (r) { this.aimRing.position.set(t.pos.x, 0.13, t.pos.z); this.aimRing.scale.set(r, 1, r); }
  }
  updateBlobs() {
    const big = this.fate.sizeMul, m = this._bm || (this._bm = new THREE.Matrix4());
    let n = 0;
    const put = (x, z, r, y = 0) => { if (n >= 160) return; m.makeScale(r * 2.4, 1, r * 2.4).setPosition(x, 0.03 + y * 0, z); this.blobs.setMatrixAt(n++, m); };
    const p = this.player;
    if (!p.dead) put(p.pos.x, p.pos.z, 0.42 * this.race.scale * big);
    for (const e of this.activeEnemies) if (!e.dead && e.mesh.visible) put(e.pos.x, e.pos.z, e.radius * 1.05);
    for (const mm of this.minions) put(mm.pos.x, mm.pos.z, 0.38);
    this.blobs.count = n;
    this.blobs.instanceMatrix.needsUpdate = true;
  }
  hitStop(t) { this.hitStopT = Math.max(this.hitStopT || 0, t); }
  vibrate(ms) { if (this.hero.settings.vibrate !== false && navigator.vibrate) try { navigator.vibrate(ms); } catch {} }
  async keepAwake() {
    try { if ('wakeLock' in navigator && !document.hidden) this.wakeLock = await navigator.wakeLock.request('screen'); } catch {}
  }

  separate() {
    const list = this.activeEnemies;
    for (let i = 0; i < list.length; i++) {
      const a = list[i];
      if (a.dead) continue;
      for (let j = i + 1; j < list.length; j++) {
        const b = list[j];
        if (b.dead) continue;
        const dx = b.pos.x - a.pos.x, dz = b.pos.z - a.pos.z;
        const r = (a.radius + b.radius) * 0.9;
        const d2 = dx * dx + dz * dz;
        if (d2 < r * r && d2 > 0.0001) {
          const d = Math.sqrt(d2), push = (r - d) * 0.5;
          const nx = dx / d, nz = dz / d;
          const wa = a.boss ? 0 : 1, wb = b.boss ? 0 : 1;
          moveWithCollision(this.dungeon, a.pos, -nx * push * wa, -nz * push * wa, a.radius * 0.8);
          moveWithCollision(this.dungeon, b.pos, nx * push * wb, nz * push * wb, b.radius * 0.8);
        }
      }
      // keep off the player
      const p = this.player;
      const dx = a.pos.x - p.pos.x, dz = a.pos.z - p.pos.z, r = a.radius + p.radius;
      const d2 = dx * dx + dz * dz;
      if (d2 < r * r && d2 > 0.0001 && !a.boss) { const d = Math.sqrt(d2); moveWithCollision(this.dungeon, a.pos, (dx / d) * (r - d), (dz / d) * (r - d), a.radius * 0.8); }
    }
  }

  updateMinions(dt) {
    const p = this.player, hop = { walkable: this.dungeon.open }; // your friends hop over pools and pews
    for (const m of [...this.minions]) {
      m.atkT -= dt; m.retarget -= dt;
      if (m.retarget <= 0 || !m.target || m.target.dead) { m.retarget = 0.4; m.target = this.findTarget(m.ranged ? 11 : 9, m.pos); }
      const t = m.target;
      let mx = 0, mz = 0;
      const dp = Math.sqrt(dist2(m.pos.x, m.pos.z, p.pos.x, p.pos.z));
      if (dp > 14) { const nx = p.pos.x + rand(-1, 1), nz = p.pos.z + rand(-1, 1); if (this.fits(nx, nz, 0.3)) { m.pos.x = nx; m.pos.z = nz; } else { m.pos.x = p.pos.x; m.pos.z = p.pos.z; } }
      if (t && dp < 12) {
        const dx = t.pos.x - m.pos.x, dz = t.pos.z - m.pos.z, d = Math.hypot(dx, dz);
        const range = m.ranged ? 8 : 1.3 + t.radius;
        if (d > range) { mx = dx / d; mz = dz / d; }
        m.facing = Math.atan2(dx, dz);
        if (d <= range + 0.2 && m.atkT <= 0) {
          m.atkT = (m.ranged ? 1.1 : 0.85) * (m.frenzied ? 0.6 : 1);
          if (m.ranged) this.spawnProjectile({ owner: 'player', x: m.pos.x, z: m.pos.z, ang: m.facing, speed: 16, range: 12, size: 0.25, elem: 'fire', color: 0xff6020, hitOpts: { mult: 1, elem: 'fire', minion: m.dmgMult, proc: true } });
          else { playerHit(this, t, { mult: 1, elem: m.elem, minion: m.dmgMult, proc: true }); this.fx.arc(m.pos.x, m.pos.z, m.facing, 1.5, 90, 0xffffff, 0.12); }
        }
      } else if (dp > 2.5) {
        const dx = p.pos.x - m.pos.x, dz = p.pos.z - m.pos.z, d = Math.hypot(dx, dz);
        mx = dx / d; mz = dz / d; m.facing = Math.atan2(dx, dz);
      }
      if (mx || mz) {
        moveWithCollision(hop, m.pos, mx * m.speed * dt, mz * m.speed * dt, 0.3);
        const b = Math.abs(Math.sin(performance.now() / 80));
        setWalk(m.mesh, Math.sin(performance.now() / 80) * 0.75); m.mesh.userData.body.position.y = b * 0.14; m.mesh.userData.body.rotation.z = Math.sin(performance.now() / 80) * 0.1;
      }
      if (m.kind === 'imp') m.mesh.userData.body.position.y = 0.3 + Math.sin(performance.now() / 200) * 0.15;
      m.mesh.rotation.y = m.facing;
      tickBlink(m.mesh, dt);
    }
  }

  updateProjectiles(dt) {
    const p = this.player;
    for (let i = this.projectiles.length - 1; i >= 0; i--) {
      const pr = this.projectiles[i];
      const slow = pr.owner === 'enemy' && this.fate.slowT > 0 ? 0.15 : 1;
      pr.life -= dt * slow; pr.t += dt;
      let dead = pr.life <= 0;
      if (pr.homing && pr.owner === 'player') {
        const t = this.findTargetNoLos(pr.x, pr.z, 7, pr.hit);
        if (t) {
          const want = Math.atan2(t.pos.x - pr.x, t.pos.z - pr.z);
          let da = want - pr.ang; while (da > Math.PI) da -= Math.PI * 2; while (da < -Math.PI) da += Math.PI * 2;
          pr.ang += clamp(da, -6 * dt, 6 * dt);
        }
      }
      const wob = pr.wobble ? Math.sin(pr.t * 9) * 0.9 : 0;
      const ang = pr.ang + wob;
      const ox = pr.x, oz = pr.z;
      pr.x += Math.sin(ang) * pr.speed * dt * slow; pr.z += Math.cos(ang) * pr.speed * dt * slow;
      if (pr.bounce > 0 && !this.dungeon.open(pr.x, pr.z) && this.dungeon.open(ox, oz)) {
        const hx = !this.dungeon.open(pr.x, oz), hz = !this.dungeon.open(ox, pr.z);
        if (hx || !hz) pr.ang = -pr.ang;
        if (hz || !hx) pr.ang = Math.PI - pr.ang;
        pr.x = ox; pr.z = oz; pr.bounce--; pr.hit.clear(); pr.life = Math.max(pr.life, 7 / pr.speed);
        pr.hitOpts = { ...pr.hitOpts, mult: (pr.hitOpts.mult ?? 1) * 1.25 };
      }
      pr.mesh.position.set(pr.x, pr.wobble ? 0.8 : 1, pr.z);
      pr.mesh.rotation.y = ang;
      if (pr.wobble) pr.mesh.rotation.x += dt * 12;
      if (!this.dungeon.open(pr.x, pr.z)) dead = true;
      if (!dead) {
        if (pr.owner === 'player') {
          for (const e of this.activeEnemies) {
            if (e.dead || pr.hit.has(e)) continue;
            const rr = e.radius + pr.size + 0.15;
            if (dist2(e.pos.x, e.pos.z, pr.x, pr.z) > rr * rr) continue;
            pr.hit.add(e);
            if (pr.explode) {
              this.fx.flash(pr.x, pr.z, pr.explode, pr.color, 0.35, 0.7);
              this.fx.burst(pr.x, 1, pr.z, pr.color, 20, 7, 0.5);
              this.aoePlayer(pr.x, pr.z, pr.explode, pr.hitOpts);
              this.shake(0.12);
              dead = true; pr.exploded = true;
            } else {
              playerHit(this, e, pr.hitOpts);
              this.fx.burst(pr.x, 1, pr.z, pr.color, 5, 3, 0.25);
            }
            if (pr.split && !pr.noSplit) {
              for (const off of [-0.6, 0.6, Math.PI]) {
                const np = this.spawnProjectile({ owner: 'player', x: pr.x, z: pr.z, ang: pr.ang + off, speed: pr.speed, range: 7, size: pr.size * 0.7, elem: pr.elem, color: pr.color, hitOpts: { ...pr.hitOpts, mult: (pr.hitOpts.mult || 1) * 0.5, proc: true }, noSplit: true });
                np.hit.add(e);
              }
            }
            if (!dead) { if (pr.pierce > 0) pr.pierce--; else dead = true; }
            if (dead) break;
          }
        } else {
          const rr = p.radius + pr.size;
          if (!p.dead && dist2(p.pos.x, p.pos.z, pr.x, pr.z) < rr * rr) {
            hurtPlayer(this, pr.dmg, pr.elem, pr.src, pr.src ? pr.src.level : this.floorLevel);
            this.fx.burst(pr.x, 1, pr.z, pr.color, 6, 3, 0.25);
            dead = true;
          } else if (this.fate.strayShot(pr)) dead = true;
          else for (const m of this.minions) {
            if (dist2(m.pos.x, m.pos.z, pr.x, pr.z) < 0.5) { this.hurtMinion(m, pr.dmg); dead = true; break; }
          }
        }
      }
      if (dead) {
        if (pr.explode && pr.owner === 'player' && !pr.exploded && (pr.life <= 0 || !this.dungeon.open(pr.x, pr.z))) { this.fx.flash(pr.x, pr.z, pr.explode, pr.color, 0.35, 0.7); this.aoePlayer(pr.x, pr.z, pr.explode, pr.hitOpts); }
        this.scene.remove(pr.mesh);
        this.projectiles.splice(i, 1);
        this.projPool.push(pr);
      }
    }
  }
  findTargetNoLos(x, z, r, exclude) {
    let best = null, bd = r * r;
    for (const e of this.activeEnemies) {
      if (e.dead || e.peaceful || exclude.has(e)) continue;
      const d = dist2(e.pos.x, e.pos.z, x, z);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }

  updateHazards(dt) {
    for (let i = this.hazards.length - 1; i >= 0; i--) {
      const h = this.hazards[i];
      h.t -= dt; h.tickT -= dt;
      if (h.tickT <= 0) {
        h.tickT = h.tick;
        if (h.owner === 'player') this.aoePlayer(h.x, h.z, h.radius, h.hitOpts);
        this.fx.scatter(h.x, h.z, h.radius, h.color, 6, 0.5);
      }
      if (h.t <= 0) { this.fx.kill(h.vis); this.hazards.splice(i, 1); }
    }
  }

  updateOrbits(dt) {
    const p = this.player;
    for (let i = this.orbits.length - 1; i >= 0; i--) {
      const o = this.orbits[i];
      o.t -= dt; o.ang += dt * 3.2;
      if (o.t <= 0) { for (const m of o.meshes) this.scene.remove(m); this.orbits.splice(i, 1); continue; }
      for (const [e, t] of o.hitCd) if (t - dt <= 0) o.hitCd.delete(e); else o.hitCd.set(e, t - dt);
      o.meshes.forEach((m, k) => {
        const a = o.ang + (k / o.count) * Math.PI * 2;
        const x = p.pos.x + Math.sin(a) * o.radius, z = p.pos.z + Math.cos(a) * o.radius;
        m.position.set(x, 1, z);
        m.rotation.y = a + Math.PI / 2;
        for (const e of this.activeEnemies) {
          if (e.dead || o.hitCd.has(e)) continue;
          if (dist2(e.pos.x, e.pos.z, x, z) < (e.radius + 0.6) ** 2) { o.hitCd.set(e, o.hitInterval || 0.45); playerHit(this, e, o.hitOpts); this.fx.burst(x, 1, z, o.color, 4, 3, 0.25); }
        }
      });
    }
  }

  removeDrop(d) { this.scene.remove(d.mesh); this.tags.drop(d); const i = this.drops.indexOf(d); if (i >= 0) this.drops.splice(i, 1); }

  updateDrops(dt) {
    const p = this.player, s = this.stats;
    if (p.dead) return;
    for (let i = this.drops.length - 1; i >= 0; i--) {
      const d = this.drops[i];
      d.t += dt;
      if (d.delay > 0) { d.delay -= dt; }
      if (d.fly < 1) { // tossed in an arc from wherever it came, then a small bounce
        d.fly = Math.min(1, d.fly + dt / 0.62); const k = d.fly, q = Math.min(1, k / 0.75);
        d.pos.x = d.from[0] + (d.to[0] - d.from[0]) * q; d.pos.z = d.from[1] + (d.to[1] - d.from[1]) * q;
        d.pos.y = k < 0.75 ? Math.sin(q * Math.PI) * 2.3 : Math.sin(((k - 0.75) / 0.25) * Math.PI) * 0.35;
        if (d.item && k >= 0.75 && !d.landed) { d.landed = true; const hex = RARITIES[d.ri].hex; this.fx.ring(d.pos.x, d.pos.z, 1 + d.ri * 0.45, hex, 0.45); this.fx.burst(d.pos.x, 0.4, d.pos.z, hex, 6 + d.ri * 7, 3 + d.ri, 0.6); sfx(d.ri >= 3 ? 'epic' : d.ri >= 1 ? 'clink' : 'gold'); }
        if (k >= 1) d.pos.y = 0;
      }
      animateDrop(d.mesh, d.t, dt);
      if (d.item && d.ri >= 2 && Math.random() < dt * (2 + d.ri * 2)) this.fx.burst(d.pos.x + rand(-0.5, 0.5), rand(0.2, 1), d.pos.z + rand(-0.5, 0.5), RARITIES[d.ri].hex, 1, 0.4, 0.9, -2);
      const d2 = dist2(d.pos.x, d.pos.z, p.pos.x, p.pos.z);
      if (d.gold) {
        if (d2 < (s.pickup * 1.8) ** 2) {
          const dd = Math.sqrt(d2) || 1;
          d.pos.x += ((p.pos.x - d.pos.x) / dd) * 12 * dt; d.pos.z += ((p.pos.z - d.pos.z) / dd) * 12 * dt;
        }
        if (d2 < 0.6) {
          this.hero.gold += d.gold;
          this.fate.onGold();
          sfx('gold');
          this.fx.text(p.pos.x, 2.2, p.pos.z, '+' + fmt(d.gold) + 'g', 'gold');
          this.removeDrop(d);
        }
        continue;
      }
      if (d.delay <= 0 && d2 < s.pickup * s.pickup) {
        if (this.pickup(d.item)) { this.fx.burst(d.pos.x, 0.9, d.pos.z, RARITIES[d.ri].hex, 10 + d.ri * 5, 4, 0.5); this.removeDrop(d); }
        else if (!this.fullWarnT || performance.now() - this.fullWarnT > 4000) { this.fullWarnT = performance.now(); this.ui.toast('Inventory full! Salvage some items.', 'warn'); }
      }
    }
  }

  updateProps(dt) {
    const p = this.player;
    for (const pr of [...this.props]) {
      if (pr.kind === 'event') {
        if (pr.tick) pr.tick(pr, dt);
        if (pr.used || p.dead || this.paused) continue;
        const near = dist2(pr.x, pr.z, p.pos.x, p.pos.z) < pr.r * pr.r;
        if (!near) pr.wait = false; else if (!pr.wait) pr.use(pr);
        continue;
      }
      if (pr.used) {
        if (pr.kind === 'chest' && pr.mesh.userData.lid.rotation.x > -1.2) pr.mesh.userData.lid.rotation.x -= dt * 5;
        continue;
      }
      const d2 = dist2(pr.x, pr.z, p.pos.x, p.pos.z);
      if (pr.kind === 'shrine') pr.mesh.userData.crystal.rotation.y += dt * 1.5;
      const r = pr.kind === 'pot' ? 1.1 : pr.kind === 'chest' ? 1.7 : 1.9;
      if (d2 > r * r || p.dead) continue;
      pr.used = true;
      if (pr.kind === 'chest') {
        const n = randi(2, 3) + (chance(0.1) ? 2 : 0) + this.fate.n('finders');
        for (let i = 0; i < n; i++) this.schedule(i * 0.15, () => this.spawnItem(pr.x, pr.z, { ilvl: this.floorLevel + 1, minRarity: 1 }));
        for (let i = 0; i < 3; i++) this.spawnGold(pr.x, pr.z, this.floorLevel, 1.5);
        this.fx.burst(pr.x, 0.8, pr.z, 0xffd040, 25, 5, 0.7);
        this.ui.toast('Treasure chest opened!');
      } else if (pr.kind === 'pot') {
        this.fx.burst(pr.x, 0.5, pr.z, 0x9a6a40, 14, 4, 0.5);
        this.scene.remove(pr.mesh);
        if (chance(0.45)) this.spawnGold(pr.x, pr.z, this.floorLevel);
        if (chance(0.06)) this.spawnItem(pr.x, pr.z, {});
        if (chance(0.05) && this.hero.potions < this.maxPotions()) { this.hero.potions++; this.fx.text(pr.x, 1.5, pr.z, '+1 Potion', 'heal'); }
      } else {
        const sh = pr.shrine;
        pr.mesh.userData.crystal.visible = false;
        this.addBuff({ id: 'shrine_' + sh.id, name: sh.name, icon: sh.icon, duration: 45, mods: sh.mods, shrine: true });
        this.fx.ring(pr.x, pr.z, 5, sh.color, 0.8);
        this.fx.burst(pr.x, 2, pr.z, sh.color, 40, 6, 1);
        this.ui.toast(`${sh.name}: ${sh.desc}`, 'epic');
        sfx('shrine');
      }
    }
  }
}
