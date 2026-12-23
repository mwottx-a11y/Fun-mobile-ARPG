"""Blender (bpy) modelling helpers for the dungeon kits.

Models are assembled from bevelled, jittered, noise-displaced parts, get a hand-painted look from lightened
bevels plus moss/snow on upward faces, then have ambient occlusion baked by Cycles into their vertex colours.
Blender axes: Z up, the front of everything faces -Y (towards the game camera). 1 unit = 1 game unit; a tile is 2.
"""
import bpy, bmesh, math, random, base64, json
import numpy as np
from mathutils import Matrix, Vector, Euler, noise

def lin(h):
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])

class Model:
    def __init__(self, name):
        self.name = name; self.r = random.Random(name); self.T = Matrix(); self.v = []; self.f = []; self.c = []; self.glow = []; self.smooth = []
        self.inset = False; self.lb = []; self.limb = (0, 0, 0); self.ground = True; self.ao = 1.0
    # ---- plumbing
    def at(self, x=0, y=0, z=0, rz=0, s=1, rx=0, ry=0):
        """Context: everything added inside is moved/turned/scaled."""
        m = self
        class C:
            def __enter__(_): _.old = m.T; m.T = m.T @ Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Scale(s, 4)
            def __exit__(_, *a): m.T = _.old
        return C()
    def add(self, bm, col, glow=False, smooth=False, vary=0.07, edges=(), wear=1.35, cull='', grad=0.0):
        base = lin(col); k0 = 1 + self.r.uniform(-vary, vary); edges = set(edges); o = len(self.v); nm = self.T.to_3x3()
        bm.verts.ensure_lookup_table(); bm.normal_update()
        zs = [v.co.z for v in bm.verts]; z0, z1 = min(zs), max(zs) + 1e-6
        self.v += [self.T @ v.co for v in bm.verts]; self.lb += [self.limb] * len(bm.verts)
        for f in bm.faces:
            n = f.normal
            if ('b' in cull and n.y > 0.5) or ('d' in cull and n.z < -0.6): continue
            k = 1.0 if glow else k0 * (1 + self.r.uniform(-vary, vary) * 0.5) * (wear if f in edges else 1)
            if grad and not glow: k *= 1 - grad * (1 - (f.calc_center_median().z - z0) / (z1 - z0))
            self.f.append([o + v.index for v in f.verts]); self.c.append(np.clip(base * k, 0, 1)); self.glow.append(glow); self.smooth.append(smooth)
        bm.free()
    def _fin(self, bm, col, x, y, z, rx, ry, rz, bev=0, jit=0, disp=0, freq=1.6, **k):
        E = []
        if jit:
            for v in bm.verts: v.co += Vector([self.r.uniform(-jit, jit) for _ in range(3)])
        if bev: E = bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)['faces']
        if disp:
            s = Vector([self.r.uniform(-50, 50) for _ in range(3)])
            for v in bm.verts: v.co += noise.noise_vector(v.co * freq + s) * disp
        E = [f for f in E if f.is_valid]
        bm.transform(Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4())
        bm.verts.index_update(); self.add(bm, col, edges=E, **k)
    # ---- primitives. For box/cyl/cone z is the bottom; for ball/rock it is the centre
    def box(self, sx, sy, sz, x=0, y=0, z=0, col=0x888888, bev=0.04, rx=0, ry=0, rz=0, taper=1, cuts=0, **k):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            t = taper if v.co.z > 0 else 1; v.co = Vector((v.co.x * sx * t, v.co.y * sy * t, v.co.z * sz))
        if cuts: bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
        self._fin(bm, col, x, y, z + sz / 2, rx, ry, rz, bev=0 if cuts else min(bev, 0.3 * min(sx, sy, sz)), **k)
    def cyl(self, r1, r2, h, x=0, y=0, z=0, col=0x888888, n=8, bev=0, rx=0, ry=0, rz=0, **k):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=max(r2, 0.0005), depth=h)
        self._fin(bm, col, x, y, z + h / 2, rx, ry, rz, bev=bev, **k)
    def ball(self, r, x=0, y=0, z=0, col=0x888888, sx=1, sy=1, sz=1, sub=2, rx=0, ry=0, rz=0, **k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        k.setdefault('smooth', True); self._fin(bm, col, x, y, z, rx, ry, rz, **k)
    def rock(self, r, x=0, y=0, z=0, col=0x888888, sx=1, sy=1, sz=1, sub=2, rough=0.35, rz=None, **k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); s = Vector([self.r.uniform(-50, 50) for _ in range(3)])
        for v in bm.verts:
            n = v.co.normalized(); v.co *= 1 + rough * (noise.noise(n * 1.3 + s) + 0.45 * noise.noise(n * 3.1 + s))
            v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        # facet it: planar cuts read as chiselled stone rather than potato
        for _ in range(5):
            d = Vector([self.r.uniform(-1, 1) for _ in range(3)]).normalized(); lim = r * self.r.uniform(0.62, 0.85)
            for v in bm.verts:
                q = Vector((v.co.x / sx, v.co.y / sy, v.co.z / sz)); t = q.dot(d)
                if t > lim: q -= d * (t - lim) * 0.9; v.co = Vector((q.x * sx, q.y * sy, q.z * sz))
        self._fin(bm, col, x, y, z, 0, 0, self.r.uniform(0, 6.28) if rz is None else rz, **{'grad': 0.25, **k})
    def lathe(self, prof, x=0, y=0, z=0, col=0x888888, n=12, **k):
        """prof: [(radius, height)...] bottom to top."""
        bm = bmesh.new(); rings = [[bm.verts.new((r * math.cos(i / n * 6.2832), r * math.sin(i / n * 6.2832), h)) for i in range(n)] for r, h in prof]
        for a, b in zip(rings, rings[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        for ring, up in ((rings[0], False), (rings[-1], True)): bm.faces.new(ring if up else ring[::-1])
        self._fin(bm, col, x, y, z, k.pop('rx', 0), k.pop('ry', 0), k.pop('rz', 0), **k)
    def tube(self, pts, rad, col=0x888888, n=6, **k):
        """Swept tube. rad: number or list per point."""
        pts = [Vector(p) for p in pts]; rad = rad if isinstance(rad, (list, tuple)) else [rad] * len(pts); bm = bmesh.new(); rings = []; up = Vector((0.13, 0.31, 1)).normalized()
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(up)
            a = a.normalized() if a.length > 0.01 else Vector((1, 0, 0)); b = d.cross(a)
            rings.append([bm.verts.new(p + (a * math.cos(j / n * 6.2832) + b * math.sin(j / n * 6.2832)) * max(rad[i], 0.002)) for j in range(n)])
        for a, b in zip(rings, rings[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.setdefault('smooth', n > 5); self._fin(bm, col, 0, 0, 0, 0, 0, 0, **k)
    def ring(self, R, r, x=0, y=0, z=0, col=0x888888, n=20, m=6, rx=0, ry=0, rz=0, arc=1, **k):
        c = n if arc == 1 else n + 1
        with self.at(x, y, z, rz, 1, rx, ry):
            bm = bmesh.new(); R_ = [[bm.verts.new(((R + r * math.cos(j / m * 6.2832)) * math.cos(i / n * 6.2832 * arc), (R + r * math.cos(j / m * 6.2832)) * math.sin(i / n * 6.2832 * arc), r * math.sin(j / m * 6.2832))) for j in range(m)] for i in range(c)]
            for i in range(n):
                a, b = R_[i], R_[(i + 1) % c]
                for j in range(m): bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
            self._fin(bm, col, 0, 0, 0, 0, 0, 0, **k)
    def plate(self, pts, y0, y1, col, **k):
        """Extrude an (x,z) outline along Y."""
        bm = bmesh.new(); a = [bm.verts.new((p[0], y0, p[1])) for p in pts]; b = [bm.verts.new((p[0], y1, p[1])) for p in pts]; n = len(pts)
        bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); self._fin(bm, col, 0, 0, 0, 0, 0, 0, **k)
    # ---- composites
    def bricks(self, w, h, col, rows=6, per=2.5, y=-1, z=0, d=0.22, hole=None, mortar=0x2a2630, alt=None, bev=0.035):
        """A masonry face. hole(x, z) -> True leaves a gap for a niche or window."""
        rh = h / rows; bw = w / per
        self.box(w - (0.3 if self.inset else 0), 0.3, h, 0, y + 0.3, z, mortar, 0, cull='bd')
        for j in range(rows):
            x = -w / 2 - (bw / 2 if j % 2 else 0)
            while x < w / 2 - 0.02:
                a, b = max(x, -w / 2), min(x + bw * self.r.uniform(0.85, 1.15), w / 2)
                if w / 2 - b < 0.12: b = w / 2
                cx, cz = (a + b) / 2, z + (j + 0.5) * rh; x = b
                if b - a < 0.08 or (hole and hole(cx, cz, (b - a) / 2)): continue
                self.box(b - a - 0.035, d, rh - 0.035, cx, y + self.r.uniform(-0.06, 0.05) + d / 2, z + j * rh, alt if alt and self.r.random() < 0.18 else col, bev, jit=0.012, vary=0.13, cull='b')
    def skull(self, x, y, z, s=0.17, col=0xe6dcc0, rz=0, rx=0):
        with self.at(x, y, z, rz, s, rx):
            self.ball(1, 0, 0, 0.25, col, sub=2, sy=1.12, sz=0.95); self.box(1.05, 0.9, 0.6, 0, -0.35, -0.85, col, 0.15, taper=1.2)
            for q in (-1, 1): self.ball(0.3, q * 0.4, -0.92, 0.1, 0x120c10, sub=1, sy=0.55, vary=0)
            self.cyl(0.13, 0.02, 0.28, 0, -1.08, -0.38, 0x120c10, 3)
            for q in (-0.3, 0, 0.3): self.box(0.07, 0.08, 0.35, q, -0.84, -0.86, 0x40342c, 0)
    def candle(self, x, y, z=0, h=0.4, r=0.055, col=0xefe2c0, flame=0xffc860):
        self.cyl(r * 1.15, r, h, x, y, z, col, 6); self.ball(r * 0.95, x, y, z + h + r * 1.7, flame, sz=1.9, sub=1, glow=True, vary=0); self.cyl(r * 2, r * 1.6, 0.03, x, y, z, col, 6)
    def mushroom(self, x, y, h, r, col, spots=0xfff0d8, stem=0xe8dcc4, glow=False, lean=0.12, z=0):
        dx, dy = self.r.uniform(-lean, lean), self.r.uniform(-lean, lean)
        self.tube([(x, y, z), (x + dx * 0.4, y + dy * 0.4, z + h * 0.5), (x + dx, y + dy, z + h)], [r * 0.32, r * 0.2, r * 0.24], stem)
        with self.at(x + dx, y + dy, z + h, 0, r): self.lathe([(0.25, -0.05), (0.95, -0.12), (1.0, 0.02), (0.86, 0.32), (0.55, 0.56), (0.02, 0.68)], 0, 0, 0, col, 12, smooth=True, glow=glow)
        if spots:
            for i in range(6): a, q = i * 1.05 + self.r.random(), self.r.uniform(0.35, 0.75); self.ball(r * self.r.uniform(0.07, 0.15), x + dx + math.cos(a) * r * q, y + dy + math.sin(a) * r * q, z + h + r * (0.66 - q * q * 0.62), spots, sub=1, sz=0.5)
    def crystal(self, x, y, z, h, r, col, rx=0, ry=0, glow=False, tip=0.45):
        self.lathe([(r * 0.6, 0), (r, h * tip), (r * 0.02, h)], x, y, z, col, 6, rx=rx, ry=ry, rz=self.r.uniform(0, 1), glow=glow, vary=0.18)
    def banner(self, w, h, x, y, z, col, trim=0xd8a840, sign=None):
        pts = [(x - w / 2, z), (x + w / 2, z), (x + w / 2 - 0.02, z - h * 0.8), (x + w / 4, z - h), (x, z - h * 0.82), (x - w / 4, z - h), (x - w / 2 + 0.02, z - h * 0.8)]
        self.plate([(p[0] * 1, p[1]) for p in pts], y, y + 0.05, col); self.box(w * 0.94, 0.02, 0.07, x, y - 0.02, z - 0.16, trim, 0); self.box(w * 0.94, 0.02, 0.05, x, y - 0.02, z - h * 0.72, trim, 0)
        self.cyl(0.035, 0.035, w + 0.24, x, y, z - (w + 0.24) / 2, trim, 6, ry=math.pi / 2)
        if sign: sign(x, y - 0.04, z - h * 0.45)
    def chain(self, x, y, z0, z1, col=0x50505a, r=0.06):
        n = max(1, int(abs(z1 - z0) / (r * 2.6)))
        for i in range(n): self.ring(r, r * 0.3, x, y, z0 + (z1 - z0) * (i + 0.5) / n, col, 6, 3, rx=math.pi / 2, rz=(i % 2) * math.pi / 2)

# ---------------- finishing: AO bake + export ----------------
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 0.9; return sc

def finish(m, top=None):
    """Bake AO and return exportable arrays. top=(colour, threshold): moss or snow settling on upward faces."""
    me = bpy.data.meshes.new(m.name); me.from_pydata(m.v, [], m.f); me.update(); ob = bpy.data.objects.new(m.name, me); sc = bpy.context.scene; sc.collection.objects.link(ob)
    me.materials.append(bpy.data.materials.get('M') or mat())
    at = me.color_attributes.new('ao', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = at
    gp = None
    if m.ground:
        gm = bpy.data.meshes.new('g'); gm.from_pydata([(-6, -6, -.01), (6, -6, -.01), (6, 6, -.01), (-6, 6, -.01)], [], [(0, 1, 2, 3)]); gp = bpy.data.objects.new('g', gm); sc.collection.objects.link(gp)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    n = len(me.loops); ao = np.zeros(n * 4, 'f'); at.data.foreach_get('color', ao); ao = ao.reshape(-1, 4)[:, 0]
    me.calc_loop_triangles(); tri = np.array([t.loops[:] for t in me.loop_triangles]); tp = np.array([t.polygon_index for t in me.loop_triangles])
    lv = np.array([l.vertex_index for l in me.loops]); co = np.array([v.co[:] for v in me.vertices]); vn = np.array([v.normal[:] for v in me.vertices]); pn = np.array([p.normal[:] for p in me.polygons]); lp = np.array([p.loop_total for p in me.polygons])
    col = np.array([c if np.ndim(c) == 1 else np.mean(c, 0) for c in m.c]); lcol = np.concatenate([np.broadcast_to(c, (k, 3)) for c, k in zip(m.c, lp)])
    lb = np.array(m.lb, float); moves = len(lb) and np.abs(lb[:, 0]).max() > 0
    glow = np.array(m.glow, int); sm = np.array(m.smooth); ls = np.repeat(sm, lp)  # glow: 0 lit, 1 glowing, 2 eyes, 3 tinted by rarity
    if ls.any(): t = np.bincount(lv[ls], ao[ls], len(co)); q = np.bincount(lv[ls], minlength=len(co)); ao[ls] = (t / np.maximum(q, 1))[lv[ls]]
    if top:
        tc, th = lin(top[0]), top[1]
        for i, p in enumerate(me.polygons):
            if glow[i] or pn[i][2] < 0.55 or p.area > 0.2: continue  # never flood a whole slab with one flat colour
            if len(top) > 2 and sm[i]: continue  # moss keeps off mushrooms and carved figures
            q = noise.noise(Vector(p.center) * 1.1) + noise.noise(Vector(p.center) * 3.7) * 0.5
            if q > th: lcol[p.loop_start:p.loop_start + p.loop_total] = col[i] * 0.25 + tc * 0.75 * (1 + 0.25 * q)
    out = {}
    for key, sel in (('l', glow[tp] == 0), ('g', glow[tp] == 1), ('e', glow[tp] == 2), ('a', glow[tp] == 3)):
        T = tri[sel]
        if not len(T): continue
        P = np.repeat(tp[sel], 3); L = T.reshape(-1); pos = co[lv[L]]; nor = np.where(sm[P][:, None], vn[lv[L]], pn[P])
        a = np.clip(ao[L], 0, 1)[:, None]; tint = np.array([0.20, 0.16, 0.26]) * m.ao  # shadows lean violet, never dead black
        # glowing parts keep some form: brighter on top and in front, deeper towards the edges
        form = 0.5 + 0.62 * np.clip(nor @ np.array([-0.2, -0.55, 0.8]), 0, 1)[:, None]
        if key == 'e': form = 0.88 + 0.12 * form
        c = lcol[L] * form if key != 'l' else lcol[L] * (tint + (1 - tint) * a ** 1.1)
        pos = np.stack([pos[:, 0], pos[:, 2], -pos[:, 1]], 1); nor = np.stack([nor[:, 0], nor[:, 2], -nor[:, 1]], 1)
        out[key] = (pos, nor, np.sqrt(np.clip(c, 0, 1)))
        if moves: q = lb[lv[L]]; out[key] += (np.column_stack([q[:, 0], q[:, 1], -q[:, 2]]),)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    if gp: bpy.data.objects.remove(gp)
    return out
def mat():
    x = bpy.data.materials.new('M'); return x

def pack(models, path):
    """Write { name: buckets } as a JS module: indexed, quantised, base64."""
    idx = {}; blob = bytearray(); tris = 0
    for name, o in models.items():
        idx[name] = {}
        for key, (pos, nor, col, *limb) in o.items():
            s = float(np.abs(pos).max()) or 1
            rec = np.concatenate([np.round(pos / s * 32000), np.round(nor * 120), np.round(col * 255)] + ([np.round(limb[0] * [120, 30, 60])] if limb else []), 1).astype('i4'); u, inv = np.unique(rec, axis=0, return_inverse=True); inv = inv.reshape(-1)
            # keep first-seen order so indices compress well
            while len(blob) % 4: blob.append(0)
            off = len(blob); blob += u[:, :3].astype('<i2').tobytes(); blob += inv.astype('<u2').tobytes(); blob += u[:, 3:6].astype('i1').tobytes(); blob += u[:, 6:9].astype('u1').tobytes(); blob += u[:, 9:].astype('i1').tobytes()
            assert len(u) < 65535; idx[name][key] = [off, len(u), len(inv), round(s, 5)] + ([1] if limb else []); tris += len(inv) // 3
    open(path, 'w').write('// Generated by art/build.py in Blender. Do not edit.\nexport const index = ' + json.dumps(idx, separators=(',', ':')) + ';\nexport const data = "' + base64.b64encode(bytes(blob)).decode() + '";\n')
    print(path, len(models), 'models', tris, 'tris', len(blob) // 1024, 'KB')
