// Turns empty rooms into places: lays out furniture, pools, channels and bridges from data/rooms.js.
// Every change is checked: if a layout would cut any floor off from the rest, that room is put back as it was.
import { ROOMS, SOLID, FOOT } from './data/rooms.js';
import { rand, randi, pick, chance, shuffle, weighted } from './util.js';

const PI = Math.PI;
export function furnish(d, themeId) {
  const { W, H, grid, rooms, roomOf } = d, cfg = ROOMS[themeId] || ROOMS.crypt;
  d.objects = []; d.bridges = new Map(); d.liquid = cfg.liquid;
  const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? 0 : grid[y * W + x]);
  const total = () => { let n = 0; for (const v of grid) if (v === 1) n++; return n; };
  const reach = () => { const seen = new Uint8Array(W * H), q = [d.start.cy * W + d.start.cx]; seen[q[0]] = 1; for (let i = 0; i < q.length; i++) for (const o of [1, -1, W, -W]) { const n = q[i] + o; if (grid[n] === 1 && !seen[n]) { seen[n] = 1; q.push(n); } } return q.length; };
  const whole = () => reach() === total();
  // try a layout; roll it back if it breaks the map
  const attempt = (fn, tries = 1) => {
    for (let t = 0; t < tries; t++) {
      const g = grid.slice(), n = d.objects.length, b = new Map(d.bridges);
      if (fn() !== false && whole()) return true;
      grid.set(g); d.objects.length = n; d.bridges = b;
    }
    return false;
  };
  const keepOut = (r, x, y) => { const k = r === d.start || r === d.end ? (d.isBoss && r === d.end ? 3 : 2) : 0; return Math.abs(x - r.cx) <= k && Math.abs(y - r.cy) <= k; };
  const free = (r, x, y) => at(x, y) === 1 && !d.bridges.has(y * W + x) && !keepOut(r, x, y) && rooms[roomOf[y * W + x]] === r;
  // tx, ty: top-left tile of the footprint
  const put = (r, name, tx, ty, { rot = 0, s = 1, jitter = 0 } = {}) => {
    const [w, h] = FOOT[name] || [1, 1], solid = SOLID[name] || 0;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (!free(r, tx + i, ty + j)) return false;
    if (solid) for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) grid[(ty + j) * W + tx + i] = solid;
    d.objects.push({ n: name, x: (tx + w / 2) * 2 + rand(-jitter, jitter), z: (ty + h / 2) * 2 + rand(-jitter, jitter), r: rot, s }); return true;
  };
  const decal = (r, name, s = 1) => name && d.objects.push({ n: name, x: (r.cx + 0.5) * 2, z: (r.cy + 0.5) * 2, r: name === 'carpet' && r.w > r.h ? PI / 2 : 0, s });
  const face = (dx, dy) => Math.atan2(dx, dy); // front (+z) pointing along (dx, dy)
  const wet = (r, x, y) => { if (at(x, y) === 1 && rooms[roomOf[y * W + x]] === r && !keepOut(r, x, y) && !d.bridges.has(y * W + x)) { grid[y * W + x] = 2; return true; } return false; };
  const span = (x, y, alongX) => d.bridges.set(y * W + x, alongX);

  const R = {
    // pews (or boilers, or anvils) facing something important
    rows(r, o) {
      const x0 = r.x + 1, x1 = r.x + r.w - 2, y1 = r.y + r.h - 2, [w] = FOOT[o.item] || [1, 1], fw = (FOOT[o.focal] || [1])[0];
      put(r, o.focal, r.cx - (fw > 1 ? 1 : 0), r.y + 1, { s: 1.1 });
      for (const q of [-3, 3]) put(r, o.side, r.cx + q, r.y + 1);
      for (let y = r.y + 4; y <= y1; y += 2) for (const sx of [-1, 1]) for (let k = 0; k < 2; k++) { const x = sx < 0 ? r.cx - 1 - w - k * (w + 1) : r.cx + 2 + k * (w + 1); if (x >= x0 && x + w - 1 <= x1) put(r, o.item, x, y, { rot: w > 1 ? PI : 0, s: w > 1 ? 1.3 : 1 }); }
    },
    grid(r, o) {
      if (o.center) decal(r, o.center);
      for (let y = r.y + 1; y < r.y + r.h - 1; y += o.step) for (let x = r.x + 1; x < r.x + r.w - 1; x += o.step) if ((Math.abs(x - r.cx) > 1 || (!o.center && Math.abs(y - r.cy) > 1)) && chance(0.85)) put(r, o.item, x, y, { jitter: o.jitter || 0.1, rot: rand(-0.12, 0.12), s: rand(0.92, 1.1) });
    },
    ring(r, o) {
      if (o.center) decal(r, o.center); if (o.focal) put(r, o.focal, r.cx, r.cy, { s: 1.2 });
      const q = Math.min(r.w, r.h) >= 9 ? 3.2 : 2.3, a0 = rand(0, 6.28);
      for (let i = 0; i < o.n; i++) { const a = (i / o.n) * PI * 2 + a0, x = Math.round(r.cx + Math.cos(a) * q), y = Math.round(r.cy + Math.sin(a) * q); put(r, o.item, x, y, { rot: face(-Math.cos(a), Math.max(0.15, -Math.sin(a))) }); }
    },
    camp(r, o) {
      put(r, o.focal, r.cx, r.cy, { s: 1.15 });
      const spots = shuffle([[-3, -2], [3, -2], [-3, 1], [3, 1], [0, -3], [-2, 3], [2, 3]]);
      spots.forEach(([dx, dy], i) => put(r, i < 3 ? o.item : pick(o.extra), r.cx + dx, r.cy + dy, { rot: face(-dx, Math.max(0.5, -dy)), jitter: 0.2 }));
    },
    grove(r, o) {
      const n = Math.round(r.w * r.h * o.density);
      for (let i = 0; i < n; i++) { const x = randi(r.x + 1, r.x + r.w - 2), y = randi(r.y + 1, r.y + r.h - 2); if (Math.abs(x - r.cx) + Math.abs(y - r.cy) > 1) attempt(() => put(r, pick(o.items), x, y, { rot: rand(-0.8, 0.8), s: rand(0.85, 1.3), jitter: 0.25 })); }
    },
    line(r, o) {
      const x = r.cx + pick([-2, 2]); for (let y = r.y + 1; y < r.y + r.h - 1; y += 2) if (Math.abs(y - r.cy) > 0) put(r, o.item, x, y);
      for (let i = 0; i < 4; i++) put(r, pick(o.extra), randi(r.x + 1, r.x + r.w - 2), randi(r.y + 1, r.y + r.h - 2), { rot: rand(-0.5, 0.5), jitter: 0.2 });
    },
    // an island in the middle, reached over bridges
    moat(r, o) {
      if (r.w < 8 || r.h < 8) return false;
      for (let y = r.cy - 2; y <= r.cy + 2; y++) for (let x = r.cx - 2; x <= r.cx + 2; x++) if (Math.max(Math.abs(x - r.cx), Math.abs(y - r.cy)) === 2) { if (x === r.cx || y === r.cy) span(x, y, y === r.cy); else wet(r, x, y); }
      for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) put(r, o.corner, r.cx + sx * 3, r.cy + sy * 3);
      return true;
    },
    // a river across the room with two crossings
    channel(r, o) {
      const vert = r.w >= r.h, len = vert ? r.h : r.w, mid = vert ? r.cx : r.cy, off = mid + pick([-3, 2]), b1 = randi(1, (len >> 1) - 1), b2 = randi((len >> 1) + 1, len - 2);
      for (let k = -1; k <= len; k++) for (let t = 0; t < 2; t++) {
        const x = vert ? off + t : r.x + k, y = vert ? r.y + k : off + t;
        if (k === b1 || k === b2) { if (at(x, y) === 1) span(x, y, vert); } else wet(r, x, y);
      }
      for (const b of [b1, b2]) for (const side of [-1, 2]) for (const e of [-1, 1]) if (chance(0.5)) put(r, o.item, vert ? off + side : r.x + b + e, vert ? r.y + b + e : off + side);
    },
    pools(r, o) {
      const n = o.big ? 3 : randi(1, 2);
      for (let i = 0; i < n; i++) attempt(() => {
        const px = randi(r.x + 2, r.x + r.w - 3), py = randi(r.y + 2, r.y + r.h - 3), q = rand(1.2, o.big ? 2.6 : 2.2), sx = rand(0.7, 1.3);
        if (Math.abs(px - r.cx) + Math.abs(py - r.cy) < 3) return false;
        for (let y = py - 3; y <= py + 3; y++) for (let x = px - 3; x <= px + 3; x++) if (Math.hypot((x - px) * sx, y - py) < q && Math.max(Math.abs(x - r.cx), Math.abs(y - r.cy)) > 1) wet(r, x, y);
        for (let k = 0; k < 6; k++) { const a = rand(0, 6.28); put(r, o.edge, Math.round(px + Math.cos(a) * (q + 1)), Math.round(py + Math.sin(a) * (q + 1)), { jitter: 0.4, rot: a }); }
        return true;
      }, 4);
    },
    // the room's rim has fallen away
    island(r) {
      if (r.w < 7 || r.h < 7) return false;
      for (let y = r.y - 1; y <= r.y + r.h; y++) for (let x = r.x - 1; x <= r.x + r.w; x++) {
        if (at(x, y) !== 1) continue;
        const rim = Math.min(x - r.x, y - r.y, r.x + r.w - 1 - x, r.y + r.h - 1 - y);
        if (rim > 0 || (rim === 0 && chance(0.12))) continue;
        let mouth = false; for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) if (at(x + dx, y + dy) === 1 && roomOf[(y + dy) * W + x + dx] < 0) mouth = true;
        if (!mouth) wet(r, x, y);
      }
      return true;
    },
  };

  if (!d.isBoss) grid[d.end.cy * W + d.end.cx] = 3; // the stairwell is a real hole
  for (const r of rooms) {
    if (r === d.start) continue;
    if (r === d.end) {
      if (d.isBoss) {
        // the arena: a monument on the back wall, pillars, and trouble in the corners
        const cx = r.x + (r.w >> 1); attempt(() => { for (let j = 0; j < 2; j++) for (let i = -1; i <= 1; i++) if (at(cx + i, r.y + j) === 1) grid[(r.y + j) * W + cx + i] = 4; d.objects.push({ n: 'boss', x: (cx + 0.5) * 2, z: (r.y + 1) * 2, r: 0, s: 1.15 }); });
        decal(r, cfg.center, 1.5);
        attempt(() => { for (const [sx, sy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) for (let j = 0; j < 3; j++) for (let i = 0; i < 3 - j; i++) wet(r, sx ? r.x + r.w - 2 - i : r.x + 1 + i, sy ? r.y + r.h - 2 - j : r.y + 1 + j); });
        for (const q of [-5, 5]) for (let y = r.y + 4; y < r.y + r.h - 3; y += 4) attempt(() => put(r, 'col', r.cx + q, y));
      }
      continue;
    }
    if (r.w * r.h < 30) continue;
    for (let t = 0; t < 4; t++) {
      const pickd = weighted(cfg.recipes, (c) => c[1] * (d._last === c[0] ? 0.25 : 1));
      if (attempt(() => R[pickd[0]](r, pickd[2]), 3)) { d._last = pickd[0]; r.recipe = pickd[0]; break; }
    }
    // pillars in the big halls
    if (cfg.columns && r.w >= 9 && r.h >= 9 && !['pools', 'grove', 'island'].includes(r.recipe) && chance(0.6)) attempt(() => { for (const x of [r.x + 1, r.x + r.w - 2]) for (let y = r.y + 1; y <= r.y + r.h - 2; y += 3) put(r, 'col', x, y); });
  }
  // furniture along the walls, small things underfoot
  const edge = [], open = [];
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
    if (at(x, y) !== 1 || d.bridges.has(y * W + x)) continue;
    const ri = roomOf[y * W + x], wall = [[0, -1], [-1, 0], [1, 0], [0, 1]].find(([dx, dy]) => at(x + dx, y + dy) === 0);
    if (ri >= 0 && wall && !keepOut(rooms[ri], x, y)) edge.push([x, y, wall, rooms[ri]]); else if (!wall) open.push([x, y]);
  }
  shuffle(edge); shuffle(open);
  let i = 0;
  for (const [name, p] of cfg.wall) for (let k = Math.round(edge.length * p); k > 0 && i < edge.length; k--) {
    const [x, y, [dx, dy], r] = edge[i++];
    attempt(() => { const ok = put(r, name, x, y, { rot: SOLID[name] === undefined ? rand(0, 6.28) : dy > 0 ? rand(-0.4, 0.4) : face(-dx, -dy), s: rand(0.85, 1.12) }); if (ok) { const o = d.objects[d.objects.length - 1]; o.x += dx * 0.35; o.z += dy * 0.35; } return ok; });
  }
  i = 0;
  for (const [name, p] of cfg.floor) for (let k = Math.round(open.length * p); k > 0 && i < open.length; k--) { const [x, y] = open[i++]; if (at(x, y) === 1) d.objects.push({ n: name, x: (x + rand(0.2, 0.8)) * 2, z: (y + rand(0.2, 0.8)) * 2, r: rand(0, 6.28), s: rand(0.7, 1.15) }); }
  // what arrows, eyes and lightning can cross: floor, liquid and low furniture
  d.open = (x, z) => { const v = at(Math.floor(x / 2), Math.floor(z / 2)); return v > 0 && v < 4; };
}
