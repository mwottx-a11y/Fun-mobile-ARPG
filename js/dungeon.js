// Procedural dungeon layout: rooms + wide corridors on a tile grid.
import { furnish } from './furnish.js';
import { randi, rand, pick, shuffle, chance } from './util.js';

// Themes whose rooms are eroded into natural caverns instead of built masonry.
export const ORGANIC = new Set(['caves', 'nest', 'frozen', 'swamp']);

export const TS = 2; // world units per tile
export const WALL = 0, FLOOR = 1;

// Scatter non-overlapping rooms of the given size range.
function scatter(W, H, target, min, max, gap) {
  const rooms = [];
  for (let tries = 0; rooms.length < target && tries < 900; tries++) {
    const w = randi(min, max), h = randi(min, max);
    const x = randi(2, W - w - 3), y = randi(2, H - h - 3);
    if (rooms.some((r) => x < r.x + r.w + gap && x + w + gap > r.x && y < r.y + r.h + gap && y + h + gap > r.y)) continue;
    rooms.push(room(x, y, w, h));
  }
  return rooms;
}
const room = (x, y, w, h) => ({ x, y, w, h, cx: Math.floor(x + w / 2), cy: Math.floor(y + h / 2) });
const gap2 = (a, b) => (a.cx - b.cx) ** 2 + (a.cy - b.cy) ** 2;
// Shortest set of corridors joining every room, plus a few extra links so there are loops.
function joinNearest(rooms, extra) {
  const inTree = [rooms[0]], rest = rooms.slice(1), edges = [];
  while (rest.length) {
    let best = null, bd = Infinity;
    for (const a of inTree) for (const b of rest) { const d = gap2(a, b); if (d < bd) { bd = d; best = [a, b]; } }
    edges.push(best); inTree.push(best[1]); rest.splice(rest.indexOf(best[1]), 1);
  }
  for (let i = 0; i < extra; i++) { const a = pick(rooms), near = rooms.filter((r) => r !== a).sort((p, q) => gap2(a, p) - gap2(a, q)); edges.push([a, near[randi(0, Math.min(2, near.length - 1))]]); }
  return edges;
}

// Overall floor plans, so floors differ in shape as well as in dressing.
function planRooms(layout, W, H) {
  if (layout === 'warren') { const rooms = scatter(W, H, 22, 4, 6, 2); return { rooms, edges: joinNearest(rooms, 6) }; }          // a rabbit hole of tiny dens
  if (layout === 'expanse') { const rooms = scatter(W, H, 6, 14, 18, 2); return { rooms, edges: joinNearest(rooms, 2) }; }         // a few vast halls
  if (layout === 'citadel') {                                                                                                  // a grid of chambers
    const cols = 4, rows = 4, cw = Math.floor((W - 4) / cols), ch = Math.floor((H - 4) / rows), grid = [], edges = [];
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const w = randi(7, cw - 3), h = randi(7, ch - 3); grid.push(room(2 + i * cw + randi(0, cw - w - 2), 2 + j * ch + randi(0, ch - h - 2), w, h)); }
    const rooms = grid.filter((r, k) => k === 0 || chance(0.88));
    for (const e of joinNearest(rooms, 7)) edges.push(e);
    return { rooms, edges };
  }
  if (layout === 'ring') {                                                                                                     // a loop around a central hub
    const n = 9, rooms = [], edges = [], R = W * 0.36;
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, w = randi(7, 9), h = randi(7, 9); rooms.push(room(Math.round(W / 2 + Math.cos(a) * R - w / 2), Math.round(H / 2 + Math.sin(a) * R - h / 2), w, h)); }
    const hub = room(Math.floor(W / 2) - 6, Math.floor(H / 2) - 6, 12, 12);
    for (let i = 0; i < n; i++) edges.push([rooms[i], rooms[(i + 1) % n]]);
    for (const i of shuffle([...rooms]).slice(0, 3)) edges.push([hub, i]);
    rooms.push(hub);
    return { rooms, edges };
  }
  if (layout === 'spine') {                                                                                                    // one long boulevard with doors off it
    const y = Math.floor(H / 2) - 3, seg = Math.floor((W - 6) / 4), hall = [], rooms = [], edges = [];
    for (let i = 0; i < 4; i++) hall.push(room(3 + i * seg, y, seg, 7));
    for (let i = 1; i < 4; i++) edges.push([hall[i - 1], hall[i]]);
    for (const h of hall) for (const up of [true, false]) {
      if (chance(0.12)) continue;
      const w = randi(8, seg - 2), d = randi(8, 13), x = h.x + randi(0, seg - w);
      const r = room(x, up ? y - 3 - d : y + 10, w, d); rooms.push(r); edges.push([r, h]);
    }
    return { rooms: [...rooms, ...hall], edges };
  }
  return null;
}

export function generateDungeon(floor, theme, layout = 'rooms') {
  const isBoss = floor % 5 === 0;
  const planned = isBoss || layout === 'rooms' ? null : true;
  const W = isBoss ? 44 : planned ? 62 : 56 + Math.min(20, Math.floor(floor / 4) * 2), H = W;
  const grid = new Uint8Array(W * H);
  const plan = planned ? planRooms(layout, W, H) : null;
  const rooms = plan ? plan.rooms : scatter(W, H, isBoss ? 5 : randi(9, 13), 6, 12, 3);
  if (isBoss && rooms.length) {
    // enlarge the last room into a boss arena
    const r = rooms[rooms.length - 1];
    r.x = Math.min(r.x, W - 19); r.y = Math.min(r.y, H - 19); // always room for a full-size arena
    const nw = 16, nh = 16;
    r.w = Math.max(r.w, nw); r.h = Math.max(r.h, nh); r.cx = Math.floor(r.x + r.w / 2); r.cy = Math.floor(r.y + r.h / 2);
  }
  const set = (x, y) => { if (x > 1 && y > 1 && x < W - 2 && y < H - 2) grid[y * W + x] = FLOOR; };
  const organic = ORGANIC.has(theme.id);
  for (const r of rooms) {
    // built themes mix rectangular halls with round chambers
    r.round = !organic && !isBoss && chance(0.25) && r.w >= 7 && r.h >= 7;
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      if (r.round) { const dx = (x + 0.5 - (r.x + r.w / 2)) / (r.w / 2), dy = (y + 0.5 - (r.y + r.h / 2)) / (r.h / 2); if (dx * dx + dy * dy > 1.05) continue; }
      set(x, y);
    }
  }

  // connect rooms in a chain sorted by position, plus a few extra loops
  const order = [...rooms].sort((a, b) => a.cx + a.cy * 0.5 - (b.cx + b.cy * 0.5));
  const carve = (a, b) => {
    let x = a.cx, y = a.cy;
    const horizFirst = chance(0.5);
    const stepX = () => { while (x !== b.cx) { x += Math.sign(b.cx - x); set(x, y); set(x, y + 1); } };
    const stepY = () => { while (y !== b.cy) { y += Math.sign(b.cy - y); set(x, y); set(x + 1, y); } };
    if (horizFirst) { stepX(); stepY(); } else { stepY(); stepX(); }
  };
  if (plan) for (const [a, b] of plan.edges) carve(a, b);
  else {
    for (let i = 1; i < order.length; i++) carve(order[i - 1], order[i]);
    for (let i = 0; i < Math.floor(order.length / 3); i++) carve(pick(order), pick(order));
  }

  if (organic) {
    // erode room borders into ragged caverns, then fill pockets that are mostly open
    for (const r of rooms) for (let pass = 0; pass < 2; pass++)
      for (let y = r.y - 2; y < r.y + r.h + 2; y++) for (let x = r.x - 2; x < r.x + r.w + 2; x++) {
        if (grid[y * W + x] === FLOOR) continue;
        let n = 0;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (grid[(y + dy) * W + x + dx] === FLOOR) n++;
        if (n >= 3 && chance(0.28 + n * 0.04)) set(x, y);
      }
    for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) {
      if (grid[y * W + x] === FLOOR) continue;
      let n = 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (grid[(y + dy) * W + x + dx] === FLOOR) n++;
      if (n >= 6) set(x, y);
    }
  }

  const start = order[0];
  // Stairs go in the room farthest (by BFS) from the start.
  const distMap = bfs(grid, W, H, start.cx, start.cy);
  let far = order[order.length - 1], best = -1;
  for (const r of rooms) { const d = distMap[r.cy * W + r.cx]; if (d > best) { best = d; far = r; } }
  if (isBoss) far = rooms[rooms.length - 1] === start ? far : rooms[rooms.length - 1];

  // which room each floor tile belongs to (-1 = corridor)
  const roomOf = new Int16Array(W * H).fill(-1);
  rooms.forEach((r, i) => {
    for (let y = r.y - 2; y < r.y + r.h + 2; y++) for (let x = r.x - 2; x < r.x + r.w + 2; x++)
      if (x >= 0 && y >= 0 && x < W && y < H && grid[y * W + x] === FLOOR) roomOf[y * W + x] = i;
  });
  const d = { W, H, grid, rooms, roomOf, start, end: far, isBoss, floor, layout, organic, explored: new Uint8Array(W * H) };
  d.connected = distMap.reduce((a, v) => a + (v >= 0 ? 1 : 0), 0) === grid.reduce((a, v) => a + (v === FLOOR ? 1 : 0), 0) && far !== start;
  d.isFloor = (tx, ty) => tx >= 0 && ty >= 0 && tx < W && ty < H && grid[ty * W + tx] === FLOOR;
  d.walkable = (x, z) => d.isFloor(Math.floor(x / TS), Math.floor(z / TS));
  d.tileCenter = (tx, ty) => [(tx + 0.5) * TS, (ty + 0.5) * TS];
  // random open tile in a room (skips pillars and wall-hugging tiles), falling back to the centre
  d.randomPointInRoom = (r, margin = 1) => {
    for (let t = 0; t < 30; t++) {
      const tx = randi(r.x + margin, r.x + r.w - 1 - margin), ty = randi(r.y + margin, r.y + r.h - 1 - margin);
      if (r === far && !isBoss && t < 25 && Math.abs(tx - r.cx) < 3 && Math.abs(ty - r.cy) < 3) continue; // keep clear of the stairs
      if (d.isFloor(tx, ty) && d.isFloor(tx + 1, ty) && d.isFloor(tx - 1, ty) && d.isFloor(tx, ty + 1) && d.isFloor(tx, ty - 1)) return d.tileCenter(tx, ty);
    }
    for (let ty = r.y; ty < r.y + r.h; ty++) for (let tx = r.x; tx < r.x + r.w; tx++) if (d.isFloor(tx, ty)) return d.tileCenter(tx, ty);
    return d.tileCenter(r.cx, r.cy);
  };
  furnish(d, theme.id);
  return d;
}

function bfs(grid, W, H, sx, sy) {
  const dist = new Int32Array(W * H).fill(-1);
  const q = [sy * W + sx]; dist[q[0]] = 0;
  for (let i = 0; i < q.length; i++) {
    const c = q[i], x = c % W, y = (c / W) | 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy, n = ny * W + nx;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H || grid[n] !== FLOOR || dist[n] >= 0) continue;
      dist[n] = dist[c] + 1; q.push(n);
    }
  }
  return dist;
}

// Circle-vs-grid collision: slide along walls.
export function moveWithCollision(d, pos, dx, dz, r) {
  const tryAxis = (nx, nz) => {
    const pts = [[nx - r, nz - r], [nx + r, nz - r], [nx - r, nz + r], [nx + r, nz + r]];
    return pts.every(([x, z]) => d.walkable(x, z));
  };
  r = Math.min(r, 0.9); // anyone can cross a one-tile bridge
  if (!tryAxis(pos.x, pos.z)) {
    // wedged against something: slide back to the middle of the tile
    const cx = (Math.floor(pos.x / TS) + 0.5) * TS, cz = (Math.floor(pos.z / TS) + 0.5) * TS, l = Math.hypot(cx - pos.x, cz - pos.z) || 1, k = Math.min(l, Math.max(0.05, Math.hypot(dx, dz)));
    if (d.walkable(pos.x, pos.z)) { pos.x += ((cx - pos.x) / l) * k; pos.z += ((cz - pos.z) / l) * k; return; }
    // somehow standing in scenery: step out to the nearest open tile
    let best = null, bd = 1e9;
    for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const x = cx + i * TS, z = cz + j * TS, q = (x - pos.x) ** 2 + (z - pos.z) ** 2; if (q < bd && d.walkable(x, z)) { bd = q; best = [x, z]; } }
    if (best) { const m = Math.sqrt(bd) || 1, s = Math.min(m, 0.2); pos.x += ((best[0] - pos.x) / m) * s; pos.z += ((best[1] - pos.z) / m) * s; }
    return;
  }
  if (tryAxis(pos.x + dx, pos.z)) pos.x += dx;
  if (tryAxis(pos.x, pos.z + dz)) pos.z += dz;
}

// Line of sight by stepping through the grid.
// walk: true asks whether you could stroll there; otherwise liquid and low furniture don't block the view.
export function hasLOS(d, ax, az, bx, bz, walk = false) {
  const dx = bx - ax, dz = bz - az;
  const len = Math.hypot(dx, dz);
  const steps = Math.ceil(len / (TS * 0.4));
  for (let i = 1; i < steps; i++) {
    const t = i / steps;
    if (!(walk ? d.walkable : d.open)(ax + dx * t, az + dz * t)) return false;
  }
  return true;
}
