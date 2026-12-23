// The delve director: everything that makes one run unlike the last. Owns the run's boons, the doors
// between floors, floor twists, and the surprises waiting in the rooms.
import * as THREE from 'three';
import { BOONS, DUOS, boonById, BOON_RARITY, TWISTS, twistById, BOUNTIES, bountyById, LAYOUTS, BOSS_TRAITS, RIVAL_TITLES, RIVAL_LINES, ALLY_LINES, CURSES, curseById, delveName } from './data/fates.js';
import { THEMES, themeById, ARCHETYPES } from './data/enemies.js';
import { RACES, raceById } from './data/races.js';
import { CLASSES, classById } from './data/classes.js';
import { GEO, basic, lambert, part, buildChest, buildShrine } from './models.js';
import { buildChicken, buildMonster, buildHero, buildMinion, regular, setWalk } from './characters.js';
import { getKit } from './kits.js';
import { createEnemy, rollEliteMods } from './ai.js';
import { playerHit, applyStatus, hurtPlayer, healPlayer, killEnemy } from './combat.js';
import { castSkill, pullIn } from './skills.js';
import { moveWithCollision, hasLOS, TS } from './dungeon.js';
import { rand, randi, pick, chance, dist2, clamp, weighted, shuffle, power, fmt } from './util.js';
import { ELEM_COLORS } from './stats.js';
import { saveHero } from './save.js';
import { sfx } from './sfx.js';

const ATTACK_TYPES = new Set(['proj', 'nova', 'ground', 'melee', 'chain']);
const EVENTS = ['mimic', 'cursed', 'rival', 'ally', 'wheel', 'contract', 'mushroom', 'coop', 'well', 'dance'];
const BIG = (e) => e.boss || e.elite === 2;

export class Fate {
  constructor(G) { this.G = G; this.reset(); }
  reset() {
    this.t = {}; this.snow = 0; this.kills = 0; this.hits = 0; this.slowT = 0; this.still = 0; this.walked = 0;
    this.trial = null; this.stalker = null; this.surpriseT = 1e9; this.dragon = null; this.sizeMul = 1;
    this.slideX = this.slideZ = 0; this.faction = 0; this.iceOn = false;
  }

  // ---------------- run state (saved with the hero) ----------------
  get run() { return this.G.hero.delve; }
  get twist() { return this.run && this.run.now ? this.run.now.twist : 'calm'; }
  n(id) { return (this.run && this.run.boons[id]) || 0; }
  ranks() { let n = 0; if (this.run) for (const k in this.run.boons) n += this.run.boons[k]; return n; }
  cursed(id) { return !!this.run && this.run.curses.includes(id); }

  // A fresh delve: new name, no boons, a new pool of rooms and surprises.
  begin(floor) {
    const hero = this.G.hero, first = !hero.delves;
    hero.delves = (hero.delves || 0) + 1;
    hero.delve = {
      name: delveName(), from: floor, boons: {}, curses: [], rerolls: 1, potions: 0, seen: [], twists: [], kills0: hero.kills || 0, time0: hero.playTime || 0,
      pending: 1 + (floor >= 10 ? 1 : 0) + (floor >= 25 ? 1 : 0),
      now: this.door(floor, { twist: first ? 'calm' : pick(TWISTS.filter((t) => t.danger <= 1 && (floor % 5 || t.boss))).id }),
    };
  }
  // Make sure the delve matches the floor being loaded (old saves and waypoints start a new one).
  prepare(floor) {
    const d = this.run;
    if (!d || !d.now || d.now.floor !== floor) this.begin(floor);
    this.reset();
    return this.run.now;
  }
  door(floor, { twist, theme, danger } = {}) {
    const boss = floor % 5 === 0, prev = this.run && this.run.now, recent = (this.run && this.run.twists) || [];
    const pool = TWISTS.filter((t) => (!boss || t.boss) && !recent.includes(t.id) && (danger == null || t.danger === danger));
    const tw = twist ? twistById(twist) : pick(pool.length ? pool : TWISTS.filter((t) => !boss || t.boss));
    const th = theme || pick(THEMES.filter((t) => !prev || t.id !== prev.theme)).id;
    const bounty = weighted(BOUNTIES.filter((b) => b.min <= tw.danger && b.min >= tw.danger - 1));
    return { floor, theme: th, layout: pick(LAYOUTS), twist: tw.id, bounty: bounty.id };
  }
  makeDoors(floor) {
    const doors = [], used = () => new Set(doors.map((d) => d.twist)), themes = () => new Set(doors.map((d) => d.theme));
    for (const span of [[0, 1], [1, 3], [0, 3]]) for (let t = 0; t < 40; t++) {
      const d = this.door(floor), k = twistById(d.twist).danger;
      if (t < 30 && (k < span[0] || k > span[1] || used().has(d.twist) || themes().has(d.theme))) continue;
      doors.push(d); break;
    }
    // sometimes one door won't say what's behind it, and pays better for the nerve
    if (chance(0.35)) { const d = pick(doors); d.mystery = true; d.bounty = pick(['boon', 'legend', 'skill']); }
    return shuffle(doors);
  }

  // ---------------- leaving a floor: bounty, boon, then a choice of doors ----------------
  leave() {
    const G = this.G, now = this.run.now;
    if (!now.claimed) { now.claimed = true; this.run.pending++; this.claim(now.bounty); saveHero(G.hero); }
    this.sweep();
    this.drafts(() => {
      const next = G.hero.floor + 1;
      if (!now.doors) now.doors = this.makeDoors(next);
      const boss = next % 5 === 0;
      G.ui.choose({
        title: 'Choose a door', sub: `Floor ${next}${boss ? ' · something large lives here' : ''}`,
        cards: now.doors.map((d) => {
          const tw = twistById(d.twist), th = themeById(d.theme), b = bountyById(d.bounty);
          if (d.mystery) return { icon: '❓', name: 'An unmarked door', desc: 'It is humming. You feel this is probably fine.', color: '#c060ff', foot: `Reward: ${b.icon} ${b.name}`, tag: 'Mystery' };
          return { icon: tw.icon, name: tw.name, desc: tw.desc, color: ['#8fd08f', '#e8c860', '#ff9a40', '#ff5050'][tw.danger], tag: boss ? th.boss : th.name, foot: `Reward: ${b.icon} ${b.name}`, pips: tw.danger };
        }),
        onPick: (i) => {
          const d = now.doors[i];
          this.run.twists = [...this.run.twists, d.twist].slice(-6);
          this.run.now = { ...d, doors: null };
          sfx('stairs');
          G.loadFloor(next);
        },
        extra: [['Not yet', () => {}]],
      });
    });
  }
  // Nothing good is left behind: Rare and better items, and all gold, come with you.
  sweep() {
    const G = this.G; let n = 0;
    for (const d of [...G.drops]) { if (d.gold) G.hero.gold += d.gold; else if (d.ri < 2 || !G.pickup(d.item)) continue; else n++; G.removeDrop(d); }
    if (n) G.ui.toast(`🧹 You gathered ${n} item${n > 1 ? 's' : ''} on the way out`, 'epic');
  }
  claim(id) {
    const G = this.G, hero = G.hero, L = hero.floor, b = bountyById(id) || BOUNTIES[0], run = this.run;
    let msg = b.name;
    const give = (o) => { const it = G.makeItem(o); if (hero.inventory.length < 48) { hero.inventory.push(it); G.ui.lootFeed(it.name, it.rarity); } else { const v = Math.round(power(L) * 60); hero.gold += v; } return it; };
    if (id === 'gold') { const v = Math.round(power(L) * 260); hero.gold += v; msg = `${fmt(v)} gold`; }
    else if (id === 'essence') { const v = 25 + L * 3; hero.essence += v; msg = `${fmt(v)} essence`; }
    else if (id === 'reroll') run.rerolls += 2;
    else if (id === 'potion') run.potions++;
    else if (id === 'items') for (let i = 0; i < 3; i++) give({ ilvl: L + 1, minRarity: 2 });
    else if (id === 'legend') msg = give({ ilvl: L + 1, rarity: 'legendary' }).name;
    else if (id === 'skill') hero.skillPoints++;
    else if (id === 'boon') run.pending++;
    else if (id === 'forge') {
      const worn = Object.values(hero.equipped).filter(Boolean);
      if (worn.length) { const it = worn.sort((a, c) => (a.upg || 0) - (c.upg || 0))[0]; it.upg = (it.upg || 0) + 2; msg = `${it.name} is now +${it.upg}`; }
    }
    G.ui.toast(`${b.icon} Door reward: ${msg}`, 'legendary'); sfx('epic');
    G.recompute(); G.ui.markAlerts();
  }

  // ---------------- boon drafts ----------------
  offer(count = 3, epic = false) {
    const G = this.G, run = this.run, proj = G.cls.skills.some((s) => s.type === 'proj');
    const open = BOONS.filter((b) => this.n(b.id) < b.max && (b.req !== 'proj' || proj));
    const duos = DUOS.filter((d) => !this.n(d.id) && d.needs.every((k) => this.n(k)));
    const out = [];
    if (duos.length && chance(0.6)) out.push(pick(duos));
    // now and then nudge toward the missing half of a duo
    const halves = DUOS.filter((d) => !this.n(d.id) && d.needs.some((k) => this.n(k))).flatMap((d) => d.needs.filter((k) => !this.n(k)));
    while (out.length < count) {
      const pool = open.filter((b) => !out.includes(b) && (!epic || b.rar >= 1));
      if (!pool.length) break;
      out.push(weighted(pool, (b) => (epic && b.rar === 2 ? 90 : BOON_RARITY[b.rar].weight) * (halves.includes(b.id) ? 2.2 : 1) * (run.last && run.last.includes(b.id) ? 0.3 : 1)));
    }
    run.last = out.map((b) => b.id);
    return shuffle(out);
  }
  gain(id) { const run = this.run; run.boons[id] = (run.boons[id] || 0) + 1; const b = boonById(id); this.G.recompute(); this.G.ui.toast(`${b.icon} ${b.name}${run.boons[id] > 1 ? ` ×${run.boons[id]}` : ''}`, b.duo ? 'legendary' : 'epic'); sfx(b.rar >= 2 ? 'epic' : 'shrine'); }
  // Work through every owed boon pick, then call done. Owed picks are saved, so closing the app never eats one.
  drafts(done = () => {}) {
    const run = this.run, G = this.G;
    if (!run.pending) { done(); return; }
    const cards = this.offer();
    if (!cards.length) { run.pending = 0; done(); return; }
    const show = (list) => G.ui.choose({
      title: 'Choose a boon', sub: `${run.name}${run.pending > 1 ? ` · ${run.pending} picks left` : ''} · lasts until you fall`,
      cards: list.map((b) => {
        const have = this.n(b.id);
        return { icon: b.icon, name: b.name, desc: b.desc(have + 1), color: BOON_RARITY[b.rar].color, tag: have ? `Upgrade · level ${have + 1}` : b.duo ? `Duo · ${b.needs.map((k) => boonById(k).name).join(' + ')}` : BOON_RARITY[b.rar].name };
      }),
      onPick: (i) => { run.pending--; this.gain(list[i].id); saveHero(G.hero); this.drafts(done); },
      extra: run.rerolls > 0 ? [[`🎲 Reroll (${run.rerolls} left)`, () => { run.rerolls--; const l = this.offer(); show(l.length ? l : list); return true; }]] : [],
    });
    show(cards);
  }

  // ---------------- floor setup ----------------
  onFloor() {
    const G = this.G, L = G.lights, tw = this.twist, dark = tw === 'dark';
    if (dark) { L.hemi.intensity = 0.12; L.dir.intensity = 0.04; G.world.pools.opacity = 0.12; if (G.world.liquid) G.world.liquid.uniforms.lum.value = 0.35; }
    if (dark) { L.player.intensity = 34; L.player.distance = 11; }
    if (tw === 'bloodmoon') { L.hemi.color.set(0xff6050); L.player.color.set(0xff9080); }
    if (!G.dungeon.isBoss) { this.placeEvents(); this.surpriseT = chance(0.8) ? rand(22, 60) : 1e9; }
    if (tw === 'gold') for (let i = 0; i < 3; i++) this.place((x, z) => this.goblin(x, z));
    if (tw === 'haunted') this.summonStalker();
    if (this.run.pending) this.drafts();
  }
  // Somewhere to put things: a random spot in a room that isn't the first or last.
  place(fn, big = false) {
    const d = this.G.dungeon, rooms = d.rooms.filter((r) => r !== d.start && r !== d.end && (!big || r.w * r.h >= 42) && !(this.usedRooms || []).includes(r));
    const room = pick(rooms.length ? rooms : d.rooms.filter((r) => r !== d.start));
    if (!room) return;
    (this.usedRooms = this.usedRooms || []).push(room);
    fn(...d.randomPointInRoom(room, 2), room);
  }
  placeEvents() {
    const run = this.run;
    this.usedRooms = [];
    // deal from a shuffled deck so a delve shows you everything before repeating
    const count = randi(2, 4);
    for (let i = 0; i < count; i++) {
      if (!run.seen.length) run.seen = shuffle([...EVENTS]);
      const ev = run.seen.pop();
      this.place((x, z, room) => this['ev_' + ev](x, z, room), ev === 'dance' || ev === 'coop');
    }
    if (chance(0.22)) this.place((x, z) => this.goblin(x, z));
  }

  // ---------------- interactive room events ----------------
  addProp(mesh, x, z, r, color, use, tick) {
    mesh.position.set(x, 0, z); this.G.scene.add(mesh);
    const pr = { kind: 'event', x, z, mesh, used: false, r, color, use, tick };
    this.G.props.push(pr); return pr;
  }
  ev_mimic(x, z) {
    // an ordinary chest. Entirely ordinary.
    const m = buildChest(); let t = rand(0, 3);
    this.addProp(m, x, z, 1.7, '#d0a040', (pr) => {
      pr.used = true; this.G.scene.remove(m);
      const g = buildChest(), body = new THREE.Group();
      for (const c of [...g.children]) body.add(c);
      for (let i = 0; i < 6; i++) { const T = part(GEO.cone(), basic(0xffffff), 0.07, 0.2, 0.07, -0.4 + i * 0.16, 0.5, 0.36); T.rotation.x = Math.PI; body.add(T); }
      for (const s of [-1, 1]) body.add(part(GEO.sphere(), basic(0xffffff), 0.14, 0.16, 0.1, s * 0.25, 0.85, 0.3), part(GEO.sphere(), basic(0x200000), 0.06, 0.08, 0.05, s * 0.25, 0.85, 0.4));
      body.add(part(GEO.box(), basic(0xe04060), 0.3, 0.05, 0.6, 0, 0.42, 0.55));
      g.add(body); g.userData = { body };
      const e = createEnemy(this.G, 'runner', x, z, { elite: 2, mods: ['huge', ...rollEliteMods(1)], mesh: g, name: 'Mimic' });
      e.aggro = true; e.hoard = 3; e.hp = e.maxHp = e.maxHp * 1.5;
      this.G.fx.emote(x, 2.6, z, 'SURPRISE!', 'line'); this.G.ui.toast('🧰 The chest has teeth!', 'boss'); this.G.shake(0.3); sfx('boom');
    }, (pr, dt) => { t += dt; m.userData.lid.rotation.x = Math.sin(t * 0.9) > 0.985 ? -0.22 : 0; }); // it breathes, if you watch
  }
  ev_cursed(x, z) {
    const m = buildChest(); m.scale.setScalar(1.35);
    m.add(part(GEO.disc(), basic(0xa020ff, 0.35, true), 1.7, 1, 1.7, 0, 0.05, 0), part(GEO.cyl(), basic(0xa020ff, 0.13, true), 0.5, 5, 0.5, 0, 2.5, 0));
    this.addProp(m, x, z, 1.8, '#a020ff', (pr) => {
      if (this.trial) return;
      pr.used = true; this.trial = { x, z, mesh: m, wave: 0, t: 0, foes: [] };
      this.G.ui.toast('💀 Cursed chest! Survive three waves', 'boss'); sfx('death');
    });
  }
  tickTrial(dt) {
    const T = this.trial, G = this.G;
    if (!T) return;
    T.t -= dt;
    T.foes = T.foes.filter((e) => !e.dead);
    if (T.wave < 3 && (T.t <= 0 || (T.wave && !T.foes.length))) {
      T.wave++; T.t = 11;
      G.ui.toast(`Wave ${T.wave} of 3`, 'boss');
      const arch = weighted(Object.keys(ARCHETYPES), (a) => ARCHETYPES[a].weight), n = 5 + T.wave;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, r = 5;
        let px = T.x + Math.sin(a) * r, pz = T.z + Math.cos(a) * r;
        if (!G.fits(px, pz, 0.6)) { px = T.x + rand(-1, 1); pz = T.z + rand(-1, 1); }
        const e = createEnemy(G, T.wave === 3 && i === 0 ? 'brute' : arch, px, pz, T.wave === 3 && i === 0 ? { elite: 2, mods: rollEliteMods(2) } : {});
        e.aggro = true; T.foes.push(e); G.fx.burst(px, 0.8, pz, 0xa020ff, 10, 4, 0.5);
      }
    }
    if (T.wave >= 3 && !T.foes.length) {
      this.trial = null;
      T.mesh.userData.lid.rotation.x = -1.2;
      for (let i = 0; i < 6; i++) G.schedule(i * 0.14, () => G.spawnItem(T.x, T.z, { ilvl: G.floorLevel + 2, minRarity: i ? 2 : 3 }));
      for (let i = 0; i < 8; i++) G.spawnGold(T.x, T.z, G.floorLevel, 2);
      G.fx.burst(T.x, 1, T.z, 0xffd040, 50, 8, 1); G.ui.toast('The curse lifts. The chest is yours!', 'legendary'); sfx('epic');
    }
  }

  // A rival adventurer who remembers you between delves.
  rivalOf() {
    const h = this.G.hero;
    if (!h.rival) { const r = pick(RACES), c = pick(CLASSES); h.rival = { name: pick(['Bertram', 'Odalys', 'Grix', 'Philippa', 'Mungo', 'Seraphine', 'Dunstan', 'Vesper', 'Tibalt', 'Hroswitha']), title: pick(RIVAL_TITLES), race: r.id, cls: c.id, wins: 0, losses: 0 }; }
    return h.rival;
  }
  ev_rival(x, z) { this.spawnRival(x, z); }
  spawnRival(x, z) {
    const G = this.G, R = this.rivalOf(), cls = classById(R.cls), type = cls.skills[0].type;
    const arch = type === 'melee' ? 'charger' : type === 'proj' ? 'archer' : 'caster';
    const bold = clamp(R.wins + R.losses, 0, 6);
    const e = createEnemy(G, arch, x, z, { elite: 2, mods: rollEliteMods(Math.min(3, 1 + Math.floor(bold / 2))), mesh: buildHero(raceById(R.race), cls), name: `${R.name} ${R.title}`, size: 1.15 });
    e.rival = true; e.hoard = 3; e.hp = e.maxHp = e.maxHp * (1.6 + bold * 0.15);
    return e;
  }

  ev_ally(x, z) {
    const race = pick(RACES), cls = pick(CLASSES), hero = buildHero(race, cls), g = new THREE.Group();
    hero.position.set(0, 0, 0); g.add(hero);
    const iron = lambert(0x50505c), bars = new THREE.Group();
    for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; bars.add(part(GEO.cyl(), iron, 0.05, 2.1, 0.05, Math.sin(a) * 0.95, 1.05, Math.cos(a) * 0.95)); }
    bars.add(part(GEO.cyl(), iron, 1.05, 0.12, 1.05, 0, 2.15, 0)); g.add(bars);
    let t = 0;
    this.addProp(g, x, z, 2, '#60ff90', (pr) => {
      const G = this.G; pr.used = true; g.remove(hero); G.scene.remove(g);
      const m = G.spawnMinion('ally', { max: 1, hpMult: 3.5, dmgMult: 1.3 }, 1, { mesh: hero, at: [x, z] });
      m.speed = 6.5;
      G.fx.burst(x, 1, z, 0x80ff80, 30, 6, 0.7); G.fx.emote(x, 2.4, z, pick(ALLY_LINES), 'line');
      G.ui.toast(`🗝️ You freed a ${race.name} ${cls.name}! They'll fight beside you on this floor`, 'epic'); sfx('levelup');
    }, (pr, dt) => { t += dt; hero.rotation.y = Math.sin(t) * 0.7; if (Math.floor(t / 5) !== Math.floor((t - dt) / 5) && this.near(x, z, 11)) this.G.fx.emote(x, 2.7, z, pick(['Psst!', 'Over here!', 'A little help?', 'I\'m not with them!']), 'line'); });
  }

  ev_wheel(x, z) {
    const G = this.G, g = new THREE.Group(), wheel = new THREE.Group(), cols = [0xff4040, 0xffd040, 0x40c060, 0x4080ff, 0xc060ff, 0xff8020, 0xf0f0f0, 0x303040];
    for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, s = part(GEO.box(), lambert(cols[i]), 0.62, 0.62, 0.1, Math.sin(a) * 0.62, Math.cos(a) * 0.62, 0); s.rotation.z = -a; wheel.add(s); }
    wheel.add(part(GEO.sphere(), lambert(0xffd040, 0x604000), 0.2, 0.2, 0.2, 0, 0, 0.08)); wheel.position.y = 1.6;
    g.add(wheel, part(GEO.box(), lambert(0x6a4a28), 0.16, 1.6, 0.16, 0, 0.8, -0.15), part(GEO.cone(), basic(0xff3050), 0.12, 0.3, 0.12, 0, 2.75, 0.1), part(GEO.disc(), basic(0xffd040, 0.25, true), 1.8, 1, 1.8, 0, 0.04, 0));
    let spin = 0, left = 0;
    const OUT = [
      ['JACKPOT!', 'legendary', () => { for (let i = 0; i < 14; i++) G.spawnGold(x, z, G.floorLevel, 3); }],
      ['A Legendary item!', 'legendary', () => G.spawnItem(x, z, { ilvl: G.floorLevel + 1, rarity: 'legendary' })],
      ['A free boon!', 'epic', () => { this.run.pending++; this.drafts(); }],
      ['Presents!', 'epic', () => { for (let i = 0; i < 4; i++) G.spawnItem(x, z, { ilvl: G.floorLevel + 1, minRarity: 2 }); }],
      ['...chickens?', 'epic', () => this.flock(x, z, 7)],
      ['Bankrupt!', 'boss', () => { const v = Math.floor(G.hero.gold * 0.2); G.hero.gold -= v; G.fx.text(G.player.pos.x, 2.4, G.player.pos.z, `-${fmt(v)}g`, 'hurt'); }],
      ['Ambush!', 'boss', () => this.ambush(x, z)],
      ['You feel ENORMOUS', 'epic', () => this.mushroom('big')],
    ];
    this.addProp(g, x, z, 2, '#ffd040', (pr) => { pr.used = true; spin = 2.6; G.ui.toast('🎡 Round and round she goes...'); sfx('cast'); }, (pr, dt) => {
      if (spin > 0) { spin -= dt; wheel.rotation.z += dt * (2 + spin * 7); left -= dt; if (left < 0) { left = 0.08 + (2.6 - spin) * 0.08; sfx('swing'); } if (spin <= 0) { const o = pick(OUT); G.ui.toast(`🎡 ${o[0]}`, o[1]); G.fx.burst(x, 1.6, z, 0xffd040, 30, 6, 0.8); sfx(o[1] === 'boss' ? 'death' : 'epic'); o[2](); } }
      else if (!pr.used) wheel.rotation.z += dt * 0.3;
    });
  }

  ev_contract(x, z) {
    const G = this.G, imp = buildMinion('imp'), g = new THREE.Group();
    g.add(imp, part(GEO.disc(), basic(0xff4020, 0.3, true), 1.8, 1, 1.8, 0, 0.04, 0)); imp.position.set(0, 0, -0.4);
    let t = 0;
    this.addProp(g, x, z, 1.9, '#ff5030', (pr) => {
      const run = this.run, open = shuffle(CURSES.filter((c) => !run.curses.includes(c.id))).slice(0, 3);
      const prizes = shuffle([['🃏🃏', 'Two boons', () => { run.pending += 2; }], ['✨', 'A skill point, forever', () => { G.hero.skillPoints++; }], ['🌟', 'A Legendary item', () => G.spawnItem(x, z, { ilvl: G.floorLevel + 1, rarity: 'legendary' })], ['🎲', 'A boon and 3 rerolls', () => { run.pending++; run.rerolls += 3; }]]);
      if (!open.length) { pr.used = true; return; }
      G.ui.choose({
        title: 'A fiendish contract', sub: '"Standard terms. Nobody reads them." Curses last until you fall.',
        cards: open.map((c, i) => ({ icon: prizes[i][0], name: prizes[i][1], desc: `In exchange: ${c.icon} ${c.name}. ${c.desc}.`, color: '#ff6a40', tag: 'Deal' })),
        onPick: (i) => {
          pr.used = true; run.curses.push(open[i].id); prizes[i][2](); G.recompute(); G.hero.potions = Math.min(G.hero.potions, G.maxPotions());
          G.fx.burst(x, 1, z, 0xff4020, 40, 7, 0.8); G.scene.remove(g); G.fx.emote(x, 2.3, z, 'Pleasure doing business!', 'line'); G.ui.markAlerts(); saveHero(G.hero); this.drafts();
        },
        extra: [['Walk away', () => { pr.wait = true; }]],
      });
    }, (pr, dt) => { t += dt; imp.position.y = Math.abs(Math.sin(t * 3)) * 0.12; });
  }

  ev_mushroom(x, z) {
    const g = new THREE.Group();
    for (const [dx, dz, s, c] of [[0, 0, 1, 0xff3050], [0.7, 0.3, 0.55, 0xa050ff], [-0.6, 0.35, 0.65, 0x40b0ff]]) {
      g.add(part(GEO.cyl(), lambert(0xf0e8d8), 0.18 * s, 0.8 * s, 0.18 * s, dx, 0.4 * s, dz), part(GEO.sphere(), lambert(c, 0x200810), 0.55 * s, 0.36 * s, 0.55 * s, dx, 0.85 * s, dz));
      for (let i = 0; i < 4; i++) g.add(part(GEO.sphere(), basic(0xffffff), 0.08 * s, 0.05 * s, 0.08 * s, dx + Math.sin(i * 1.7) * 0.32 * s, 1.08 * s, dz + Math.cos(i * 1.7) * 0.32 * s));
    }
    this.addProp(g, x, z, 1.5, '#ff70a0', (pr) => { pr.used = true; this.G.scene.remove(g); this.mushroom(); });
  }
  mushroom(kind = pick(['big', 'small', 'rainbow', 'burp', 'gold', 'ghost'])) {
    const G = this.G, B = {
      big: ['You feel ENORMOUS', '🍄', { dmgPct: 60, hpPct: 40, moveSpd: -10, aoe: 30 }],
      small: ['You feel very, very small', '🐭', { moveSpd: 45, critChance: 20, atkSpd: 25 }],
      rainbow: ['You can taste colours', '🌈', { resAll: 30, cdr: 30, manaRegenPct: 300 }],
      burp: ['Oh no. *hic*', '🔥', { dmgPct: 15 }],
      gold: ['Everything looks shiny', '✨', { mf: 200, gf: 300 }],
      ghost: ['You feel slightly less real', '👻', { dr: 40, moveSpd: 15 }],
    }[kind];
    G.addBuff({ id: 'shroom_' + kind, name: B[0], icon: B[1], duration: 40, mods: B[2], shrine: true });
    G.ui.toast(`${B[1]} ${B[0]}`, 'epic'); G.fx.burst(G.player.pos.x, 1, G.player.pos.z, 0xff70c0, 40, 6, 0.8); sfx('potion');
  }

  ev_coop(x, z) { this.flock(x, z, 8); }
  flock(x, z, n) {
    const G = this.G;
    this.coopKills = 0;
    for (let i = 0; i < n; i++) {
      let px = x + rand(-3, 3), pz = z + rand(-3, 3);
      if (!G.fits(px, pz, 0.4)) { px = x; pz = z; }
      const e = createEnemy(G, 'swarmer', px, pz, { mesh: buildChicken(), name: 'Chicken' });
      e.fowl = true; e.peaceful = true; e.xp = 0.1;
    }
  }
  rooster(x, z) {
    const G = this.G, e = createEnemy(G, 'brute', x, z, { elite: 2, mods: ['fast', 'mighty'], mesh: buildChicken(true), name: 'Sir Reginald Cluckington', size: 2.1 });
    e.aggro = true; e.hoard = 4; e.hp = e.maxHp = e.maxHp * 1.4;
    G.fx.emote(x, 3.4, z, 'BUK-KAAAWK!', 'line'); G.ui.toast('🐓 You have angered Sir Reginald Cluckington', 'boss'); G.shake(0.5); sfx('boom');
    for (const o of G.enemies) if (o.fowl && !o.dead) { o.fowl = false; o.peaceful = false; o.aggro = true; }
  }

  ev_well(x, z) {
    const G = this.G, g = new THREE.Group(), stone = lambert(0x8a8a94);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, b = part(GEO.box(), stone, 0.5, 0.7, 0.3, Math.sin(a) * 0.95, 0.35, Math.cos(a) * 0.95); b.rotation.y = a; g.add(b); }
    g.add(part(GEO.disc(), basic(0x50d0ff, 0.9), 0.85, 1, 0.85, 0, 0.55, 0), part(GEO.cyl(), basic(0x50d0ff, 0.12, true), 0.7, 4, 0.7, 0, 2.4, 0));
    this.addProp(g, x, z, 2.1, '#50d0ff', (pr) => {
      const price = Math.max(Math.round(power(G.floorLevel) * 60), Math.floor(G.hero.gold * 0.25));
      if (G.hero.gold < price) { pr.wait = true; G.ui.toast(`The wishing well wants ${fmt(price)} gold`, 'warn'); return; }
      G.ui.choose({ title: 'A wishing well', sub: 'It gargles expectantly.', cards: [{ icon: '🪙', name: `Toss in ${fmt(price)} gold`, desc: 'Make a wish: choose a boon.', color: '#50d0ff', tag: 'Wish' }], onPick: () => { pr.used = true; G.hero.gold -= price; this.run.pending++; g.children[g.children.length - 1].visible = false; this.drafts(); }, extra: [['Keep your money', () => { pr.wait = true; }]] });
    });
  }

  ev_dance(x, z) {
    const G = this.G, g = new THREE.Group(), ball = part(GEO.sphere(), basic(0xffffff), 0.4, 0.4, 0.4, 0, 3.4, 0), cols = [0xff40a0, 0x40d0ff, 0xffe040, 0x80ff60], spots = [];
    g.add(ball);
    for (let i = 0; i < 4; i++) { const s = part(GEO.disc(), basic(cols[i], 0.3, true), 1.2, 1, 1.2, 0, 0.05, 0); spots.push(s); g.add(s); }
    const crew = [];
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2, px = x + Math.sin(a) * 2.6, pz = z + Math.cos(a) * 2.6; if (!G.fits(px, pz, 0.5)) continue; const e = createEnemy(G, 'grunt', px, pz, {}); e.dancing = true; e.peaceful = true; crew.push(e); }
    let t = 0, groove = 0;
    this.addProp(g, x, z, 0, '#ff40a0', () => {}, (pr, dt) => {
      t += dt;
      spots.forEach((s, i) => s.position.set(Math.sin(t * 1.3 + i * 1.6) * 2.4, 0.05, Math.cos(t * 1.7 + i * 1.6) * 2.4));
      if (pr.used) return;
      if (crew.some((e) => e.aggro || e.dead)) { for (const e of crew) { e.dancing = false; e.peaceful = false; e.aggro = true; } pr.used = true; g.visible = false; G.fx.emote(x, 2.6, z, 'You ruined the party!', 'line'); return; }
      if (this.near(x, z, 9) && Math.floor(t / 4) !== Math.floor((t - dt) / 4)) G.fx.emote(x, 3, z, pick(['♪ untz untz ♪', 'Come and dance!', '♪ rattle rattle ♪']), 'line');
      if (this.near(x, z, 2.2)) {
        groove += dt; if (Math.random() < dt * 5) G.fx.emote(G.player.pos.x + rand(-0.6, 0.6), 2.2, G.player.pos.z, pick(['🎵', '🎶', '🕺']), '');
        G.player.mesh.rotation.y += dt * 9;
        if (groove > 3.5) {
          pr.used = true; G.addBuff({ id: 'groove', name: 'In the Groove', icon: '🕺', duration: 60, mods: { atkSpd: 30, moveSpd: 15, critChance: 15 }, shrine: true });
          G.ui.toast('🕺 In the Groove! The dancers tip you and leave', 'legendary'); sfx('levelup');
          for (const e of crew) { G.spawnGold(e.pos.x, e.pos.z, G.floorLevel, 3); this.vanish(e); }
          G.spawnItem(x, z, { ilvl: G.floorLevel + 1, minRarity: 2 }); g.visible = false;
        }
      } else groove = 0;
    });
  }
  near(x, z, r) { const p = this.G.player.pos; return dist2(x, z, p.x, p.z) < r * r; }
  vanish(e) { e.dead = true; this.G.fx.burst(e.pos.x, 1, e.pos.z, 0xc0c0ff, 16, 4, 0.5); this.G.scene.remove(e.mesh); }

  // ---------------- things that happen to you ----------------
  goblin(x, z) {
    const G = this.G, m = regular('lootgoblin');
    const e = createEnemy(G, 'runner', x, z, { mesh: m, name: 'Loot Goblin', size: 1.25 });
    e.goblin = true; e.speed = 6.1; e.hp = e.maxHp = e.maxHp * 7; e.escapeT = 15; e.paid = 1;
    return e;
  }
  openSpot(rMin, rMax) {
    const G = this.G, p = G.player.pos;
    for (let t = 0; t < 40; t++) { const a = rand(0, 6.283), r = rand(rMin, rMax), x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r; if (G.fits(x, z, 0.8) && hasLOS(G.dungeon, p.x, p.z, x, z)) return [x, z]; }
    return null;
  }
  ambush(x, z, theme = this.G.theme) {
    const G = this.G, arch = pick(['grunt', 'runner', 'archer', 'charger']);
    for (let i = 0; i < 7; i++) { const e = G.spawnAt(i ? arch : 'brute', x, z, 2.5, i ? { theme } : { theme, elite: 1, mods: rollEliteMods(1) }); e.aggro = true; }
    G.fx.ring(x, z, 5, 0xc060ff, 0.8);
  }
  surprise() {
    const G = this.G, spot = this.openSpot(4, 9), p = G.player.pos;
    if (!spot) { this.surpriseT = 4; return; }
    const [x, z] = spot;
    ({
      invasion: () => { const th = pick(THEMES.filter((t) => t.id !== G.theme.id)); G.ui.toast(`🌀 Wrong dungeon! A portal from ${th.name} opens`, 'boss'); G.fx.zone(x, z, 2, 0xc060ff, 0.4).life = 3; G.schedule(1, () => this.ambush(x, z, th)); sfx('stairs'); },
      goblin: () => { this.goblin(x, z); G.ui.toast('💰 A loot goblin! Catch it before it escapes', 'legendary'); sfx('gold'); },
      rain: () => { G.ui.toast('🪙 It is raining money. Do not question it', 'legendary'); for (let i = 0; i < 16; i++) G.schedule(i * 0.3, () => { const s = this.openSpot(1, 5); if (s) G.spawnGold(s[0], s[1], G.floorLevel, 1.4); }); },
      meteors: () => { G.ui.toast('☄️ Look up!', 'boss'); for (let i = 0; i < 14; i++) G.schedule(i * 0.6, () => this.skyfall()); },
      rival: () => { const e = this.spawnRival(x, z); G.onAggro(e, true); },
      nap: () => { G.ui.toast('💤 Everyone nearby has dozed off', 'epic'); for (const e of G.activeEnemies) { e.st.stun = 6; G.fx.emote(e.pos.x, 1.8 * e.scale, e.pos.z, '💤', ''); } },
      chickens: () => { G.ui.toast('🐔 Incoming poultry', 'epic'); this.flock(p.x, p.z, 7); },
      shroud: () => { G.ui.toast('🍄 You breathed in something', 'epic'); this.mushroom(); },
    })[weighted(['invasion', 'invasion', 'goblin', 'goblin', 'rain', 'meteors', 'rival', 'nap', 'chickens', 'shroud'], () => 1)]();
  }
  skyfall() {
    const G = this.G, p = G.player.pos, a = rand(0, 6.283), r = rand(0, 8), x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r;
    if (!G.dungeon.walkable(x, z)) return;
    G.enemyAoe(x, z, 2.4, G.stats.maxHp * 0.13, 'fire', 1.3); G.spawnMeteorVisual(x, z, 1.3);
    G.schedule(1.3, () => { for (const e of G.activeEnemies) if (!e.dead && !e.peaceful && dist2(e.pos.x, e.pos.z, x, z) < (2.4 + e.radius) ** 2) this.raw(e, e.maxHp * (e.boss ? 0.02 : 0.45), 'fire'); });
  }
  summonStalker() {
    const G = this.G, m = regular('phantom'), g = new THREE.Group();
    g.add(m, part(GEO.disc(), basic(0x8020ff, 0.4, true), 1.5, 1, 1.5, 0, 0.05, 0));
    const s = G.dungeon.tileCenter(G.dungeon.end.cx, G.dungeon.end.cy); g.position.set(s[0], 0, s[1]); G.scene.add(g);
    this.stalker = { mesh: g, sp: 2.4 };
    G.props.push({ kind: 'event', x: 0, z: 0, mesh: g, used: true, hidden: true }); // cleared with the floor
  }

  // ---------------- hooks: monsters ----------------
  // Per-spawn tuning from the floor twist, plus the dungeon's answer to a growing pile of boons.
  tune(e) {
    const tw = this.twist, k = this.ranks(), o = { hp: 1 + 0.05 * k, dmg: 1 + 0.03 * k, scale: 1, speed: 1 };
    if (tw === 'glasshouse') o.dmg *= 3;
    if (e.boss) return o;
    if (tw === 'giants') { o.hp *= 2.4; o.dmg *= 1.25; o.scale = 1.5; o.speed = 0.9; }
    if (tw === 'tiny') { o.hp *= 0.55; o.dmg *= 0.7; o.scale = 0.6; o.speed = 1.25; }
    if (tw === 'pinata') o.hp *= 1.5;
    return o;
  }
  density() { return { giants: 0.45, tiny: 1.45, bloodmoon: 1.15, civilwar: 1.15 }[this.twist] || 1; }
  spawnRate() { return (this.twist === 'bloodmoon' ? 0.4 : 1) * (this.cursed('loud') ? 0.5 : 1); }
  eliteOdds() { return this.twist === 'elites' ? 99 : this.cursed('marked') ? 2 : 1; }
  pickArch(a) { return this.twist === 'bombs' && chance(0.5) ? 'bomber' : a; }
  themeFor() { return this.twist === 'menagerie' ? pick(THEMES.filter((t) => getKit(t.id))) : this.G.theme; }
  bossOf() { const t = pick(BOSS_TRAITS); return { mods: [t.mod], name: `${this.G.theme.boss}, ${t.title}`, body: pick(['boss', 'boss', 'boss', 'charger', 'caster']) }; }
  lootMult() { return { giants: 2, pinata: 2.5 }[this.twist] || 1; }
  enemyTime() { return (this.slowT > 0 ? 0.15 : 1) * (this.twist === 'hyper' ? 1.3 : 1); }

  joined(e) {
    if (this.twist !== 'civilwar' || e.boss) return;
    e.faction = this.faction; e.xp *= 0.7;
    const r = new THREE.Mesh(GEO.ring(), basic(e.faction ? 0xff5040 : 0x40a0ff, 0.8, true)); r.scale.setScalar(0.8); r.position.y = 0.06; e.mesh.add(r);
  }
  foeOf(e) {
    if (e.faction == null) return null;
    let best = null, bd = 100;
    for (const o of this.G.activeEnemies) if (!o.dead && o.faction != null && o.faction !== e.faction) { const d = dist2(o.pos.x, o.pos.z, e.pos.x, e.pos.z); if (d < bd) { bd = d; best = o; } }
    return best;
  }
  raw(e, amt, elem = 'fire', quiet = false) {
    if (e.dead) return;
    e.hp -= amt; e.hitFlash = 0.12;
    if (!quiet) this.G.fx.text(e.pos.x, 1.5 * e.scale, e.pos.z, fmt(amt), elem === 'phys' ? '' : elem);
    if (e.hp <= 0) killEnemy(this.G, e);
  }
  // Monsters caught in each other's attacks: always in a civil war, bombs only on a bomb floor.
  crossfire(x, z, r, dmg, src) {
    const war = this.twist === 'civilwar' && src && src.faction != null, bomb = this.twist === 'bombs' && src && src.arch === 'bomber';
    if (!war && !bomb) return;
    for (const o of [...this.G.activeEnemies]) if (o !== src && !o.dead && !o.boss && !(war && o.faction === src.faction) && dist2(o.pos.x, o.pos.z, x, z) < (r + o.radius) ** 2) this.raw(o, bomb ? o.maxHp * 0.6 : dmg * 2, 'fire');
  }
  strayShot(pr) {
    if (this.twist !== 'civilwar' || !pr.src || pr.src.faction == null) return false;
    for (const o of this.G.activeEnemies) if (!o.dead && o.faction != null && o.faction !== pr.src.faction && dist2(o.pos.x, o.pos.z, pr.x, pr.z) < (o.radius + pr.size) ** 2) { this.raw(o, pr.dmg * 2, pr.elem); return true; }
    return false;
  }

  polymorph(e, t) {
    if (BIG(e) || e.fowl || e.goblin || e.dead) return;
    if (!e.chick) { e.chick = buildChicken(); e.chick.scale.setScalar(1 / e.scale); e.mesh.add(e.chick); }
    e.chick.visible = true; e.mesh.userData.body.visible = false; e.chickT = t; e.state = 'idle';
    this.G.fx.burst(e.pos.x, 0.8, e.pos.z, 0xffffff, 16, 4, 0.5); this.G.fx.emote(e.pos.x, 1.6, e.pos.z, pick(['Buk?', 'BAWK!', 'Cluck.']), 'line');
  }
  // Behaviour that replaces the normal monster brain. Returns true when it has handled the monster this frame.
  special(e, dt) {
    const G = this.G, p = G.player.pos;
    if (e.kx || e.kz) {
      const ox = e.pos.x, oz = e.pos.z;
      moveWithCollision(G.dungeon, e.pos, e.kx * dt, e.kz * dt, e.radius * 0.8);
      const want = Math.hypot(e.kx, e.kz) * dt, got = Math.hypot(e.pos.x - ox, e.pos.z - oz);
      if (want > 0.12 && got < want * 0.6) { e.kx = e.kz = 0; G.fx.burst(e.pos.x, 0.8, e.pos.z, 0xffffff, 10, 5, 0.4); this.raw(e, e.maxHp * (BIG(e) ? 0.04 : 0.22), 'phys'); if (e.dead) return true; }
      e.kx *= 1 - Math.min(1, dt * 4); e.kz *= 1 - Math.min(1, dt * 4);
      if (Math.abs(e.kx) + Math.abs(e.kz) < 0.6) e.kx = e.kz = 0;
    }
    if (e.dancing) { if (e.aggro) return false; const t = performance.now() / 1000; e.mesh.rotation.y = Math.atan2(p.x - e.pos.x, p.z - e.pos.z) + Math.sin(t * 6) * 0.9; e.mesh.position.y = Math.abs(Math.sin(t * 6)) * 0.35; return true; }
    if (e.mesh.position.y) e.mesh.position.y = 0;
    if (e.chickT > 0 || e.fowl) {
      if (!e.fowl) { e.chickT -= dt; if (e.chickT <= 0) { e.chick.visible = false; e.mesh.userData.body.visible = true; return false; } }
      e.fleeT = (e.fleeT || 0) - dt;
      if (e.fleeT <= 0) { e.fleeT = rand(0.3, 1.1); const scared = !e.fowl || e.hp < e.maxHp || e.aggro; const away = Math.atan2(e.pos.x - p.x, e.pos.z - p.z); e.fleeA = scared ? away + rand(-1.3, 1.3) : rand(0, 6.283); e.fleeV = scared ? 5 : chance(0.5) ? 1.3 : 0; }
      moveWithCollision(G.dungeon, e.pos, Math.sin(e.fleeA) * e.fleeV * dt, Math.cos(e.fleeA) * e.fleeV * dt, e.radius * 0.8);
      e.mesh.rotation.y = e.facing = e.fleeA;
      if (e.chick) setWalk(e.chick, e.fleeV ? Math.sin(performance.now() / 45) : 0);
      if (e.chick) e.chick.position.y = e.fleeV ? Math.abs(Math.sin(performance.now() / 60)) * 0.15 : 0;
      return true;
    }
    if (e.goblin) {
      const near = dist2(e.pos.x, e.pos.z, p.x, p.z) < 100;
      if (!e.fled && (near || e.hp < e.maxHp)) { e.fled = true; e.aggro = true; G.fx.emote(e.pos.x, 2, e.pos.z, pick(['Eek!', 'Mine! Mine!', 'Hee hee hee!']), 'line'); }
      while (e.hp / e.maxHp < e.paid - 0.12 && e.paid > 0) { e.paid -= 0.12; G.spawnGold(e.pos.x, e.pos.z, e.level, 1.6); }
      if (e.fled) {
        e.escapeT -= dt;
        if (e.escapeT <= 0) { G.fx.ring(e.pos.x, e.pos.z, 3, 0xc060ff, 0.6); G.ui.toast('The loot goblin got away!', 'warn'); this.vanish(e); return true; }
        if (e.st.freeze > 0 || e.st.stun > 0) return true;
        e.fleeT = (e.fleeT || 0) - dt;
        if (e.fleeT <= 0) {
          // head for whichever direction ends up farthest from the hero
          e.fleeT = 0.28; let best = -1;
          for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283 + rand(-0.2, 0.2); let d = 0; while (d < 5 && G.fits(e.pos.x + Math.sin(a) * (d + 0.6), e.pos.z + Math.cos(a) * (d + 0.6), 0.35)) d += 0.6; const s = Math.sqrt(dist2(e.pos.x + Math.sin(a) * d, e.pos.z + Math.cos(a) * d, p.x, p.z)) + d * 0.8 + rand(0, 1); if (s > best) { best = s; e.fleeA = a; } }
        }
        const v = e.speed * (e.st.chill > 0 ? 0.55 : 1) * dt;
        moveWithCollision(G.dungeon, e.pos, Math.sin(e.fleeA) * v, Math.cos(e.fleeA) * v, 0.35);
        e.mesh.rotation.y = e.facing = e.fleeA;
        if (Math.random() < dt * 6) G.fx.burst(e.pos.x, 0.5, e.pos.z, 0xffd040, 2, 2, 0.4);
      }
      return true;
    }
    return false;
  }
  // Rivals have their own things to say.
  greet(e) {
    const R = this.rivalOf(), met = R.wins + R.losses, G = this.G;
    const line = R.wins > R.losses ? 'Back for another beating?' : met && chance(0.5) ? 'You again?!' : pick(RIVAL_LINES);
    G.fx.emote(e.pos.x, 2.6, e.pos.z, line, 'line'); G.ui.toast(`⚔️ ${e.name}: "${line}"`, 'boss');
  }
  // After animation: ghosts show only their eyes until close.
  dress(e) {
    if (this.twist !== 'ghosts' || e.boss || e.chickT > 0) return;
    const p = this.G.player.pos, near = dist2(e.pos.x, e.pos.z, p.x, p.z) < 30 || e.hitFlash > 0;
    if (e.shown === near) return;
    e.shown = near;
    const u = e.mesh.userData;
    for (const c of u.body.children) if (c !== u.eyes) c.visible = near;
  }

  // ---------------- hooks: combat ----------------
  damageMult(e, opts) {
    const p = this.G.player, moving = this.G.input.moveLen > 0.2;
    let k = 1, n;
    if ((n = this.n('gambler'))) k *= rand(0.2, 1.5 + 0.7 * n);
    if (this.snow) k *= 1 + 0.02 * this.snow;
    if (moving && (n = this.n('zoomies'))) k *= 1 + 0.25 * n;
    if (this.still > 1 && (n = this.n('zen'))) k *= 1 + 0.5 * n;
    if (this.twist === 'glasshouse') k *= 2.2;
    if (!opts.proc && this.n('jackpot') && chance(0.05)) { k *= 10; this.G.spawnGold(e.pos.x, e.pos.z, e.level, 2); this.G.fx.emote(e.pos.x, 2.2 * e.scale, e.pos.z, 'JACKPOT!', 'line'); sfx('gold'); }
    return k;
  }
  onHit(e, opts, dmg) {
    const G = this.G; let n;
    if (!e.dead && e.hp > 0 && !e.boss && (n = this.n('guillotine')) && e.hp < e.maxHp * (0.08 + 0.07 * n)) { G.fx.emote(e.pos.x, 1.8 * e.scale, e.pos.z, '🪓', 'big'); e.hp = 0; }
    if (opts.proc || opts.minion) return;
    if (this.twist === 'pinball' && !e.boss && e.hp > 0) { const p = G.player.pos, dx = e.pos.x - p.x, dz = e.pos.z - p.z, l = Math.hypot(dx, dz) || 1, f = BIG(e) ? 7 : 17; e.kx = (dx / l) * f; e.kz = (dz / l) * f; }
    if ((n = this.n('chicken')) && e.hp > 0 && chance((0.02 + 0.02 * n) * (this.n('poultry') ? 2 : 1))) this.polymorph(e, 6);
    if ((n = this.n('cling')) && chance(0.08 + 0.07 * n)) {
      let from = e; const hit = new Set([e]), freeze = this.n('superconductor');
      for (let i = 0; i < 3; i++) { const t = G.findTargetNoLos(from.pos.x, from.pos.z, 6, hit); if (!t) break; hit.add(t); G.fx.bolt([[from.pos.x, 1, from.pos.z], [t.pos.x, 1, t.pos.z]], 0xa0d8ff, 0.18); playerHit(G, t, { mult: 0.7, elem: 'light', status: freeze ? 'freeze' : 'shock', statusChance: freeze ? 1 : 0.4, proc: true }); from = t; }
    }
    if ((n = this.n('meteor')) && chance(0.02 + 0.02 * n)) this.meteor(e.pos.x, e.pos.z, 2.5);
    if ((n = this.n('fireworks')) && ++this.hits % (14 - 3 * n) === 0) for (let i = 0; i < 10; i++) this.shot(e.pos.x, e.pos.z, (i / 10) * 6.283, { mult: 0.45, elem: pick(['fire', 'cold', 'light']), range: 6, speed: 13, size: 0.18, skip: e });
  }
  shot(x, z, ang, o) {
    const pr = this.G.spawnProjectile({ owner: 'player', x, z, ang, speed: o.speed || 14, range: o.range || 10, size: o.size || 0.2, elem: o.elem, color: o.color || ELEM_COLORS[o.elem], homing: o.homing, wobble: o.wobble, explode: o.explode, noSplit: true, hitOpts: { mult: o.mult, elem: o.elem, status: o.status, statusChance: 0.5, proc: true } });
    if (o.skip) pr.hit.add(o.skip);
    return pr;
  }
  meteor(x, z, mult) {
    const G = this.G; G.spawnMeteorVisual(x, z, 0.7);
    G.schedule(0.7, () => { G.fx.flash(x, z, 2.8, 0xff6020, 0.4, 0.8); G.fx.burst(x, 0.5, z, 0xff6020, 20, 8, 0.6); sfx('boom'); G.aoePlayer(x, z, 2.8, { mult, elem: 'fire', status: 'burn', statusChance: 1, proc: true }); });
  }
  onKill(e, over) {
    const G = this.G; let n;
    if (e.fowl) { if (++this.coopKills === 4) this.rooster(e.pos.x, e.pos.z); return; }
    const x = e.pos.x, z = e.pos.z, bird = e.chickT > 0 && this.n('poultry');
    if ((n = this.n('popcorn')) && (bird || chance(0.15 + 0.15 * n))) {
      const amt = Math.min(e.maxHp, this.normalHp(e) * 3) * 0.3 * (bird ? 3 : 1), r = bird ? 4.2 : 3;
      G.schedule(0.12, () => { G.fx.flash(x, z, r, 0xffe080, 0.35, 0.7); G.fx.burst(x, 0.8, z, 0xfff0c0, 16, 7, 0.5); sfx('boom'); for (const o of [...G.activeEnemies]) if (!o.dead && !o.peaceful && dist2(o.pos.x, o.pos.z, x, z) < (r + o.radius) ** 2) this.raw(o, amt, 'fire'); });
    }
    if (over > 0 && (n = this.n('overkill'))) { const hit = new Set([e]); for (let i = 0; i < n + 1; i++) { const t = G.findTargetNoLos(x, z, 8, hit); if (!t) break; hit.add(t); G.fx.bolt([[x, 1, z], [t.pos.x, 1, t.pos.z]], 0xff4060, 0.2); G.schedule(0.08, () => this.raw(t, over, 'phys')); } }
    if ((n = this.n('snowball'))) this.snow = Math.min(20 * n, this.snow + 1);
    if ((n = this.n('clock')) && ++this.kills % (30 - 5 * n) === 0) { this.slowT = 3; G.ui.toast('⏳ Time slows...', 'epic'); G.fx.ring(G.player.pos.x, G.player.pos.z, 12, 0x80c0ff, 0.9); }
    if ((n = this.n('party')) && !e.boss && chance(0.04 + 0.06 * n) && G.minions.filter((m) => m.kind === 'risen').length < 6) {
      const choir = this.n('choir'), m = G.spawnMinion('risen', { max: 6, hpMult: 1, dmgMult: choir ? 1.2 : 0.6 }, 1, { mesh: buildMonster(e.arch, G.theme), at: [x, z], martyr: choir });
      m.fadeT = 15; G.fx.emote(x, 2, z, pick(['♪', 'Party!', 'I got better!']), 'line');
    }
    if (e.hoard) for (let i = 0; i < e.hoard; i++) G.spawnItem(x, z, { ilvl: e.level + 1, minRarity: i ? 2 : 3 });
    if (e.goblin) { for (let i = 0; i < 10; i++) G.spawnGold(x, z, e.level, 2.2); for (let i = 0; i < 3; i++) G.spawnItem(x, z, { ilvl: e.level + 1, minRarity: 2 }); G.ui.toast('💰 The loot goblin bursts!', 'legendary'); sfx('epic'); }
    if (e.rival) { const R = this.rivalOf(); R.losses++; G.ui.toast(`${R.name} limps away, swearing revenge`, 'legendary'); G.fx.emote(x, 2.4, z, 'This isn\'t over!', 'line'); saveHero(G.hero); }
    if (e.boss) this.run.pending++;
  }
  normalHp(e) { return e.maxHp / (e.boss ? 34 : e.elite === 2 ? 5 : e.elite === 1 ? 3 : 1); }

  // Player is about to be hit. Returns true if the blow never lands.
  block() {
    if (!this.n('bubble') || this.t.bubble > 0) return false;
    this.t.bubble = 14 - 3 * this.n('bubble');
    const p = this.G.player; this.G.fx.ring(p.pos.x, p.pos.z, 1.8, 0xa0f0ff, 0.4); this.G.fx.text(p.pos.x, 2.4, p.pos.z, 'Pop!', 'dodge'); p.invuln = Math.max(p.invuln, 0.25);
    return true;
  }
  onHurt(src) {
    const G = this.G, p = G.player; let n;
    if (this.snow) this.snow = Math.floor(this.snow * 0.8);
    if ((n = this.n('frostheart')) && !(this.t.frost > 0)) { this.t.frost = 6 - n; G.fx.ring(p.pos.x, p.pos.z, 4.5, 0x80e0ff, 0.5); G.fx.burst(p.pos.x, 1, p.pos.z, 0xc0f0ff, 24, 7, 0.5); for (const e of G.activeEnemies) if (!e.dead && dist2(e.pos.x, e.pos.z, p.pos.x, p.pos.z) < 20) applyStatus(G, e, 'freeze', 1); }
    if (src && src.rival) this.lastRival = G.hero.playTime;
  }
  cheatDeath() {
    const now = this.run.now, G = this.G, p = G.player;
    if ((now.cheats || 0) >= this.n('cheat')) return false;
    now.cheats = (now.cheats || 0) + 1; p.hp = G.stats.maxHp * 0.5; p.invuln = 2; p.burnT = p.poisonT = 0;
    G.fx.ring(p.pos.x, p.pos.z, 6, 0xffffff, 0.8); G.fx.emote(p.pos.x, 2.6, p.pos.z, '🃏', 'big'); G.ui.toast('🃏 Death blinked first', 'legendary'); sfx('epic');
    return true;
  }
  // The run is over: sum it up for the death screen.
  end() {
    const G = this.G, h = G.hero, d = this.run, floors = h.floor - d.from + 1;
    if (this.lastRival && h.playTime - this.lastRival < 4) { const R = this.rivalOf(); R.wins++; d.slainBy = `${R.name} ${R.title}`; }
    const best = h.bestDelve || 0; h.bestDelve = Math.max(best, floors);
    return { name: d.name, floors, record: floors > best && best > 0, kills: (h.kills || 0) - d.kills0, mins: Math.round(((h.playTime || 0) - d.time0) / 60), boons: { ...d.boons }, by: d.slainBy };
  }
  onCast(idx, target, cost) {
    const G = this.G, p = G.player, sk = G.cls.skills[idx]; let n;
    if ((n = this.n('twin')) && ATTACK_TYPES.has(sk.type)) {
      const tgt = target ? { pos: { x: target.pos.x, z: target.pos.z }, radius: target.radius || 0, fake: !target.st } : null;
      for (let k = 1; k <= (this.n('duet') ? 2 : 1); k++) G.schedule(0.4 * k, () => {
        if (p.dead) return;
        G.fx.burst(p.pos.x, 1, p.pos.z, 0x8040ff, 18, 4, 0.5); G.echo = 0.15 + 0.2 * n;
        const live = target && target.st && !target.dead ? target : sk.type === 'chain' ? null : tgt;
        if (live || sk.type !== 'chain') castSkill(G, idx, live);
        G.echo = 0;
      });
    }
    if ((n = this.n('encore')) && chance(0.12 * n)) { p.cds[idx] = 0; p.mana = Math.min(G.stats.maxMana, p.mana + cost); G.fx.emote(p.pos.x, 2.3, p.pos.z, 'Encore!', 'line'); }
    if ((n = this.n('wild')) && chance(0.08 + 0.06 * n)) this.wild();
  }
  wild() {
    const G = this.G, p = G.player.pos, t = G.findTargetNoLos(p.x, p.z, 12, new Set());
    const w = pick(['chick', 'meteors', 'freeze', 'coins', 'bees', 'heal', 'nova', 'shroom']);
    G.fx.emote(p.x, 2.4, p.z, pick(['Whoops!', 'Ta-daa!', 'Was that me?']), 'line');
    if (w === 'chick') { let k = 0; for (const e of G.activeEnemies) if (!e.dead && k < 4 && dist2(e.pos.x, e.pos.z, p.x, p.z) < 100) { this.polymorph(e, 6); k++; } }
    else if (w === 'meteors') for (let i = 0; i < 4; i++) this.meteor((t ? t.pos.x : p.x) + rand(-3, 3), (t ? t.pos.z : p.z) + rand(-3, 3), 2);
    else if (w === 'freeze') { G.fx.ring(p.x, p.z, 7, 0x80e0ff, 0.6); for (const e of G.activeEnemies) if (!e.dead && dist2(e.pos.x, e.pos.z, p.x, p.z) < 49) applyStatus(G, e, 'freeze', 1); }
    else if (w === 'coins') this.coins(8);
    else if (w === 'bees') this.bees(8);
    else if (w === 'heal') healPlayer(G, G.stats.maxHp * 0.3);
    else if (w === 'nova') for (let i = 0; i < 16; i++) this.shot(p.x, p.z, (i / 16) * 6.283, { mult: 0.9, elem: pick(['fire', 'cold', 'light', 'poison', 'shadow']), size: 0.28 });
    else this.mushroom();
  }
  bees(n) { const p = this.G.player.pos, hot = this.n('firebees'); for (let i = 0; i < n * (hot ? 2 : 1); i++) this.shot(p.x, p.z, rand(0, 6.283), { mult: 0.35, elem: hot ? 'fire' : 'poison', status: hot ? 'burn' : 'poison', color: hot ? 0xff7020 : 0xffd020, homing: true, wobble: true, size: 0.14, speed: 9, range: 14 }); }
  coins(n) { const p = this.G.player.pos; for (let i = 0; i < n; i++) this.shot(p.x, p.z, rand(0, 6.283), { mult: 0.6, elem: 'phys', color: 0xffd040, homing: true, size: 0.4, speed: 15, range: 13 }); }
  onGold() { const n = this.n('coins'); if (n) this.coins(1 + n); }
  onPotion() { const n = this.n('volatile'), G = this.G, p = G.player.pos; if (!n) return; G.fx.flash(p.x, p.z, 5, 0xff40c0, 0.5, 0.8); G.fx.burst(p.x, 1, p.z, 0xff60c0, 40, 9, 0.7); G.shake(0.3); sfx('boom'); G.aoePlayer(p.x, p.z, 5, { mult: 3 + 2 * n, elem: 'fire', status: 'burn', proc: true }); }
  extraPotions() { const d = this.run; return d ? this.n('volatile') + (d.potions || 0) + (this.cursed('butter') ? -2 : 0) : 0; }

  // ---------------- every frame ----------------
  update(dt) {
    const G = this.G, p = G.player, pos = p.pos, T = this.t; let n;
    for (const k in T) if (T[k] > 0) T[k] -= dt;
    if (this.slowT > 0) { this.slowT -= dt; if (this.n('doomsday') && !(T.doom > 0)) { T.doom = 0.22; const t = pick(G.activeEnemies); if (t && !t.dead && !t.peaceful) this.meteor(t.pos.x, t.pos.z, 1.6); } }
    if (this.twist === 'dark') for (const L of G.lights.torches) L.intensity = 0;
    for (const m of [...G.minions]) if (m.fadeT) { m.fadeT -= dt; m.mesh.userData.body.rotation.y += dt * 6; if (m.fadeT <= 0) G.removeMinion(m); }

    // how big are you right now?
    const has = (id) => p.buffs.some((b) => b.id === id);
    const want = (1 + 0.08 * this.n('bigbones')) * (1 + 0.012 * this.snow) * (has('shroom_big') ? 1.6 : 1) * (has('shroom_small') ? 0.55 : 1);
    this.sizeMul += (want - this.sizeMul) * Math.min(1, dt * 5);
    const base = p.mesh.userData.size0 || (p.mesh.userData.size0 = p.mesh.scale.x);
    p.mesh.scale.setScalar(base * this.sizeMul);
    if (p.dead) return;

    this.tickTrial(dt);
    if ((this.surpriseT -= dt) <= 0) { this.surpriseT = chance(0.5) ? rand(50, 100) : 1e9; this.surprise(); }
    if (this.twist === 'meteors' && !(T.sky > 0)) { T.sky = rand(0.7, 1.3); this.skyfall(); }
    if (this.stalker) {
      const S = this.stalker, m = S.mesh.position, dx = pos.x - m.x, dz = pos.z - m.z, d = Math.hypot(dx, dz) || 1;
      S.sp = Math.min(4.2, S.sp + dt * 0.012);
      m.x += (dx / d) * S.sp * dt; m.z += (dz / d) * S.sp * dt; m.y = Math.sin(performance.now() / 400) * 0.2; S.mesh.rotation.y = Math.atan2(dx, dz);
      if (d < 9 && !(T.boo > 0)) { T.boo = 7; G.fx.emote(m.x, 3, m.z, pick(['Heeere...', 'Slow down, dear', 'I only want a hug']), 'line'); }
      if (d < 1.3) { hurtPlayer(G, G.stats.maxHp * 0.3, 'shadow', null); G.shake(0.4); const a = rand(0, 6.283); m.x = pos.x + Math.sin(a) * 26; m.z = pos.z + Math.cos(a) * 26; if (p.dead) return; }
    }
    if (has('shroom_burp') && !(T.burp > 0)) { T.burp = 1.6; G.fx.emote(pos.x, 2.3, pos.z, '*hic*', 'line'); for (let i = -2; i <= 2; i++) this.shot(pos.x, pos.z, p.facing + i * 0.22, { mult: 1.1, elem: 'fire', status: 'burn', size: 0.35, range: 8 }); }

    // ---- boons that act on their own
    const foe = G.activeEnemies.length > 0, moving = G.input.moveLen > 0.2 || !!p.dash;
    this.still = moving ? 0 : this.still + dt;
    if ((n = this.n('zen')) && this.still > 1) p.hp = Math.min(G.stats.maxHp, p.hp + G.stats.maxHp * 0.02 * n * dt);
    if (this.px != null) this.step(Math.hypot(pos.x - this.px, pos.z - this.pz)); this.px = pos.x; this.pz = pos.z;
    if ((n = this.n('bees')) && foe && !(T.bees > 0) && G.findTargetNoLos(pos.x, pos.z, 9, new Set())) { T.bees = 1.2; this.bees(n + 1); }
    if ((n = this.n('garlic')) && foe && !(T.garlic > 0)) { T.garlic = 0.7; const r = 2.6 * (1 + G.stats.aoe / 100); G.fx.ring(pos.x, pos.z, r, 0xc0e080, 0.5); G.aoePlayer(pos.x, pos.z, r, { mult: 0.25 + 0.15 * n, elem: 'poison', proc: true, noText: true }); }
    if ((n = this.n('hotfoot')) && moving && !(T.foot > 0)) { T.foot = 0.4; G.addHazard({ owner: 'player', x: pos.x, z: pos.z, radius: 1.1, duration: 2.2, tick: 0.5, hitOpts: { mult: 0.2 + 0.15 * n, elem: 'fire', status: 'burn', statusChance: 0.4, proc: true }, color: 0xff6010 }); }
    if ((n = this.n('hole')) && foe && !(T.hole > 0) && G.findTargetNoLos(pos.x, pos.z, 7, new Set())) { T.hole = 8 - n; G.fx.ring(pos.x, pos.z, 7, 0xa060ff, 0.5); for (let i = 0; i < 5; i++) G.schedule(i * 0.08, () => pullIn(G, pos, 7, 1.2)); G.schedule(0.5, () => { G.fx.flash(pos.x, pos.z, 3.5, 0xa060ff, 0.4, 0.8); sfx('boom'); G.aoePlayer(pos.x, pos.z, 3.5, { mult: 1 + 0.6 * n, elem: 'shadow', proc: true }); }); }
    n = this.n('saws');
    if (n && !G.orbits.some((o) => o.id === 'saws')) G.addOrbit({ id: 'saws', count: n + 1, radius: 3, duration: 600, hitOpts: { mult: 0.5, elem: 'phys', status: 'bleed', statusChance: 0.3, proc: true }, color: 0xd0d8e0 });
    else if (n) { const o = G.orbits.find((q) => q.id === 'saws'); if (o.count !== n + 1) G.removeOrbit('saws'); }
    if (this.n('avalanche') && this.snow >= 20 * this.n('snowball') && this.snow && moving && !(T.squash > 0)) { T.squash = 0.25; for (const e of G.activeEnemies) if (!e.dead && dist2(e.pos.x, e.pos.z, pos.x, pos.z) < (1.6 + e.radius) ** 2) playerHit(G, e, { mult: 1.6, elem: 'cold', proc: true }); }
    if ((n = this.n('dragon'))) {
      if (!this.dragon) { const d = regular('dragon'); d.scale.setScalar(0.62); G.scene.add(d); this.dragon = d; G.props.push({ kind: 'event', x: 0, z: 0, mesh: d, used: true, hidden: true }); d.position.copy(pos); }
      const D = this.dragon, now = performance.now() / 1000, tx = pos.x + Math.sin(now * 1.4) * 1.5, tz = pos.z + Math.cos(now * 1.4) * 1.5;
      D.position.x += (tx - D.position.x) * Math.min(1, dt * 5); D.position.z += (tz - D.position.z) * Math.min(1, dt * 5); D.position.y = 1.5 + Math.sin(now * 5) * 0.15;
      const t = !(T.dragon > 0) && G.findTarget(10);
      if (t) { T.dragon = 1.5; const a = Math.atan2(t.pos.x - D.position.x, t.pos.z - D.position.z); D.rotation.y = a; this.shot(D.position.x, D.position.z, a, { mult: 0.6 + 0.5 * n, elem: 'fire', status: 'burn', explode: 1.9, size: 0.35 }); }
    }
  }
  step(d) {
    const n = this.n('boots'), G = this.G, p = G.player.pos;
    if (!n || d > 3) return;
    this.walked += d;
    if (this.walked < 14 || !G.findTargetNoLos(p.x, p.z, 5, new Set())) return;
    this.walked = 0; G.fx.ring(p.x, p.z, 4, 0x80d0ff, 0.4); sfx('boom');
    for (const e of G.activeEnemies) if (!e.dead && dist2(e.pos.x, e.pos.z, p.x, p.z) < 16) { G.fx.bolt([[p.x, 0.4, p.z], [e.pos.x, 1, e.pos.z]], 0x80d0ff, 0.18); playerHit(G, e, { mult: 0.8 + 0.6 * n, elem: 'light', status: 'shock', statusChance: 0.5, proc: true }); }
  }
  // Skating rink: momentum instead of direct control.
  slide(mx, mz, spd, dt) {
    const k = Math.min(1, dt * 1.7);
    this.slideX += (mx * spd * 1.25 - this.slideX) * k; this.slideZ += (mz * spd * 1.25 - this.slideZ) * k;
    const p = this.G.player, ox = p.pos.x, oz = p.pos.z;
    moveWithCollision(this.G.dungeon, p.pos, this.slideX * dt, this.slideZ * dt, p.radius);
    if (Math.abs(p.pos.x - ox) < Math.abs(this.slideX * dt) * 0.5) this.slideX *= -0.4;
    if (Math.abs(p.pos.z - oz) < Math.abs(this.slideZ * dt) * 0.5) this.slideZ *= -0.4;
  }
}
export { boonById, twistById, curseById, bountyById };
