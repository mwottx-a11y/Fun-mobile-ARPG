"""Seamless floor textures: real geometry on a torus (everything is repeated 3x3), rendered top-down in Cycles.
Two per theme: a = rooms, b = corridors and rough edges. Outputs colour (ambient light + AO baked in), normals, glow."""
from kit import *
import themes as th, os, sys, time
from PIL import Image
L = 12.0; RES = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')

def fnoise(n, lo, hi, seed, beta=1.6):
    """Tileable noise from filtered white noise; features between lo and hi cycles per tile."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    f *= np.where((k >= lo) & (k <= hi), np.maximum(k, 1) ** -beta, 0); x = np.fft.ifft2(f).real; return x / np.abs(x).max()

class Floor:
    def __init__(self, name): self.name = name; self.r = random.Random(name); self.m = Model(name); self.m.ground = False; self.base = None
    def ground(self, c1, c2, amp=0.12, lo=2, hi=40, z=-0.16, n=256, c3=None):
        s = self.r.randrange(9999); h = fnoise(n, lo, hi, s); q = np.clip(fnoise(n, 1, 24, s + 1, 1.1) * 1.5 + .5, 0, 1)[..., None]; c = lin(c1) * (1 - q) + lin(c2) * q
        if c3 is not None: w = np.clip(fnoise(n, 2, 9, s + 2) * 4 - 1.1, 0, 1)[..., None]; c = c * (1 - w) + lin(c3) * w
        c = c * (0.86 + 0.28 * np.clip(h * 1.5 + .5, 0, 1))[..., None]; self.base = (h * amp + z, c, n)
    def voronoi(self, cells, jitter=.8, gap=.05):
        s = L / cells; P = {(i, j): ((i + .5 + self.r.uniform(-.5, .5) * jitter) * s, (j + .5 + self.r.uniform(-.5, .5) * jitter) * s) for i in range(cells) for j in range(cells)}
        for (i, j), p in P.items():
            poly = [(p[0] + a * s * 2, p[1] + b * s * 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for di in range(-2, 3):
                for dj in range(-2, 3):
                    if not (di or dj): continue
                    a, b = (i + di) % cells, (j + dj) % cells; q = P[(a, b)]; q = (q[0] + ((i + di) - a) * s, q[1] + ((j + dj) - b) * s)
                    n = Vector((q[0] - p[0], q[1] - p[1])); d = n.length; n /= d; lim = d / 2 - gap; out = []
                    for u, v in zip(poly, poly[1:] + poly[:1]):
                        du, dv = (u[0] - p[0]) * n.x + (u[1] - p[1]) * n.y - lim, (v[0] - p[0]) * n.x + (v[1] - p[1]) * n.y - lim
                        if du <= 0: out.append(u)
                        if du * dv < 0: t = du / (du - dv); out.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                    poly = out
            if len(poly) > 2: yield p, poly
    def poly(self, pts, h, col, z=-.2, bev=.05, tilt=.02, glow=False, vary=.12, disp=0, **k):
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); bm = bmesh.new(); lo = [bm.verts.new((p[0] - cx, p[1] - cy, 0)) for p in pts]; tx, ty = self.r.uniform(-tilt, tilt), self.r.uniform(-tilt, tilt); hi = [bm.verts.new((v.co.x, v.co.y, h + v.co.x * tx + v.co.y * ty)) for v in lo]; n = len(pts); top = bm.faces.new(hi)
        for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        E = []
        if bev: E = [f for f in bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.verts[0].co.z > h * .5 or e.verts[1].co.z > h * .5], offset=bev, segments=2, profile=.6, affect='EDGES', clamp_overlap=True)['faces'] if f.is_valid]
        bm.transform(Matrix.Translation((cx, cy, z))); bm.verts.index_update(); self.m.add(bm, col, edges=E, wear=1.18, glow=glow, vary=vary, **k)
    def rect(self, x, y, w, h, t, col, **k): self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], t, col, **k)
    def flags(self, unit, sizes, col, t=.2, gap=.04, alt=None, alt_p=.15, **k):
        n = int(round(L / unit)); used = set()
        for j in range(n):
            for i in range(n):
                if (i, j) in used: continue
                for w, h in self.r.sample(sizes, len(sizes)) + [(1, 1)]:
                    c = [((i + a) % n, (j + b) % n) for a in range(w) for b in range(h)]
                    if not any(q in used for q in c): break
                used.update(c); hh = t + self.r.uniform(-.025, .025); self.rect(i * unit + gap, j * unit + gap, w * unit - gap * 2, h * unit - gap * 2, hh, alt if alt and self.r.random() < alt_p else col, **k); yield (i + w / 2) * unit, (j + h / 2) * unit, w * unit, h * unit, hh
    def scatter(self, n, fn):
        for _ in range(n): fn(self.r.uniform(0, L), self.r.uniform(0, L))
    def render(self, glow=False):
        sc = setup(); m = self.m; sc.render.resolution_x = sc.render.resolution_y = RES; sc.cycles.samples = 32; sc.view_settings.view_transform = 'Standard'; sc.cycles.max_bounces = 3; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
        cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = L; co = bpy.data.objects.new('c', cam); co.location = (L / 2, L / 2, 10); sc.collection.objects.link(co); sc.camera = co
        w = sc.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85; w.light_settings.distance = 1
        sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 1.1; sun.angle = .5; so = bpy.data.objects.new('s', sun); so.rotation_euler = (-.75, -.5, 0); sc.collection.objects.link(so)
        me = bpy.data.meshes.new('f'); me.from_pydata(m.v, [], m.f); meshes = [(me, np.array(m.c), np.array(m.glow))] if m.f else []
        if self.base:
            h, c, n = self.base; i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing='ij'); v = np.stack([i * L / n, j * L / n, h[i % n, j % n]], -1).reshape(-1, 3); a, b = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); o = (a * (n + 1) + b).ravel(); F = np.stack([o, o + n + 1, o + n + 2, o + 1], 1)
            bm_ = bpy.data.meshes.new('b'); bm_.from_pydata(v.tolist(), [], F.tolist()); bm_.shade_smooth(); meshes.append((bm_, c.reshape(-1, 3), np.zeros(n * n, bool)))
        mats = []
        for me, c, g in meshes:
            for key, val in (('C', np.concatenate([c, np.ones((len(c), 1))], 1)), ('G', np.repeat(g[:, None].astype(float), 4, 1))): at = me.color_attributes.new(key, 'FLOAT_COLOR', 'CORNER'); lp = np.array([p.loop_total for p in me.polygons]); at.data.foreach_set('color', np.repeat(val, lp, 0).astype('f').ravel())
        mt = bpy.data.materials.new('x'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N = lambda t: nt.nodes.new('ShaderNode' + t); out = N('OutputMaterial'); C = N('VertexColor'); C.layer_name = 'C'; G = N('VertexColor'); G.layer_name = 'G'; D = N('BsdfDiffuse'); E = N('Emission'); E.inputs[1].default_value = 1.6; X = N('MixShader')
        for a, b in ((C.outputs[0], D.inputs[0]), (C.outputs[0], E.inputs[0]), (G.outputs[0], X.inputs[0]), (D.outputs[0], X.inputs[1]), (E.outputs[0], X.inputs[2]), (X.outputs[0], out.inputs[0])): nt.links.new(a, b)
        geo = N('NewGeometry'); mul = N('VectorMath'); mul.operation = 'MULTIPLY_ADD'; mul.inputs[1].default_value = mul.inputs[2].default_value = (.5, .5, .5); E2 = N('Emission'); nt.links.new(geo.outputs['Normal'], mul.inputs[0]); nt.links.new(mul.outputs[0], E2.inputs[0]); mg = N('VectorMath'); mg.operation = 'MULTIPLY'; nt.links.new(C.outputs[0], mg.inputs[0]); nt.links.new(G.outputs[0], mg.inputs[1]); E3 = N('Emission'); nt.links.new(mg.outputs[0], E3.inputs[0])
        for me, _, _ in meshes:
            me.materials.append(mt)
            for ox in (-L, 0, L):
                for oy in (-L, 0, L): ob = bpy.data.objects.new('o', me); ob.location = (ox, oy, 0); sc.collection.objects.link(ob)
        os.makedirs(OUT, exist_ok=True); tmp = os.path.join(OUT, '_' + self.name + '.png'); sc.render.filepath = tmp; sc.render.image_settings.file_format = 'PNG'
        def shot(suffix, q, size=RES):
            bpy.ops.render.render(write_still=True); Image.open(tmp).convert('RGB').resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f'{self.name}{suffix}.webp'), quality=q, method=6)
        sc.cycles.use_denoising = True; shot('', 82)
        sc.cycles.use_denoising = False; sc.cycles.samples = 12; nt.links.new(E2.outputs[0], out.inputs[0]); sc.view_settings.view_transform = 'Raw'; shot('_n', 80, 768)
        if glow: nt.links.new(E3.outputs[0], out.inputs[0]); sc.view_settings.view_transform = 'Standard'; shot('_g', 78, 512)
        os.remove(tmp)

F = {}
def reg(fn): F[fn.__name__] = fn; return fn
def crack(f, x, y, z, n, col, w=.03, glow=False, step=.35):
    a = f.r.uniform(0, 6.28); P = [(x, y, z)]
    for _ in range(n): a += f.r.uniform(-.8, .8); P.append((P[-1][0] + math.cos(a) * step, P[-1][1] + math.sin(a) * step, z))
    f.m.tube(P, [w] * n + [.003], col, 4, glow=glow, vary=0)
def pebbles(f, n, cols, r=(.04, .13), z=-.08): f.scatter(n, lambda x, y: f.m.rock(f.r.uniform(*r), x, y, z, f.r.choice(cols), sz=.6, sub=1, grad=0))

@reg
def crypt_a(f):
    f.ground(0x4a4454, 0x3c3a48, c3=0x5a7040); tiles = list(f.flags(1.0, [(2, 2), (2, 1), (1, 2), (2, 2)], 0x8d859a, alt=0xa2949c))
    for x, y, w, h, t in tiles:
        if w == h == 2 and f.r.random() < .5: f.poly([(x + math.cos(a) * .6, y + math.sin(a) * .6) for a in (0, 1.571, 3.142, 4.712)], .03, 0x6e5a72, z=t - .2, bev=.02, tilt=0); f.poly([(x + math.cos(a) * .28, y + math.sin(a) * .28) for a in (0, 1.571, 3.142, 4.712)], .05, 0xb49660, z=t - .2, bev=.02, tilt=0)
    f.scatter(16, lambda x, y: crack(f, x, y, .02, 5, 0x4a4454, .018))
@reg
def crypt_b(f):
    f.ground(0x443e4c, 0x3a3844, c3=0x566a3c)
    for p, q in f.voronoi(15, .75, .045): f.poly(q, .19 + f.r.uniform(-.03, .03), f.r.choice((0x7c7488, 0x8a8092, 0x74707c)), bev=.09, tilt=.06)
@reg
def caves_a(f):
    f.ground(0x94704e, 0x7a5a40, .2, c3=0x6a7a42, z=-.1)
    for p, q in f.voronoi(7, 1, .14):
        if f.r.random() < .55: f.poly(q, .17 + f.r.uniform(-.05, .02), f.r.choice((0xa08064, 0x947256)), bev=.14, tilt=.05)
    pebbles(f, 130, (0xa08262, 0x7a6048, 0x8a8074))
@reg
def caves_b(f): f.ground(0x7e5e42, 0x684a34, .24, z=-.08); pebbles(f, 420, (0x967454, 0x6a523e, 0x80766a), (.05, .2))
@reg
def nest_a(f):
    f.ground(0x6c5472, 0x584660, .3, 3, 30, c3=0x7a6a88, z=-.12)
    def strand(x, y): a = f.r.uniform(0, 6.28); n = f.r.randint(5, 9); f.m.tube([(x + math.cos(a + k * .12) * k * .45, y + math.sin(a + k * .12) * k * .45, .02 + .04 * math.sin(k)) for k in range(n)], .022, 0xcfc6d8, 4)
    f.scatter(36, strand); f.scatter(26, lambda x, y: f.m.ball(f.r.uniform(.12, .3), x, y, -.12, 0x84688c, sz=.6))
@reg
def nest_b(f): f.ground(0x54425e, 0x44364e, .34, 3, 34, z=-.1); pebbles(f, 140, (0x6a5474, 0x4c3c58), (.06, .2)); f.scatter(9, lambda x, y: crack(f, x, y, .03, 7, 0xb8aec4, .016))
@reg
def frozen_a(f):
    f.ground(0xe4f0fa, 0xcfe2f2, .08, z=-.06)
    for p, q in f.voronoi(6, .95, .07): f.poly(q, .2 + f.r.uniform(-.03, .02), f.r.choice((0x8ec0de, 0x9accE6, 0x82b2d4)), bev=.07, tilt=.025, vary=.05)
    f.scatter(20, lambda x, y: crack(f, x, y, .012, 6, 0xd8f0ff, .02)); f.scatter(16, lambda x, y: f.m.ball(f.r.uniform(.3, .8), x, y, -.1, 0xeef6fc, sz=.24))
@reg
def frozen_b(f): f.ground(0xe6f0f8, 0xc4d8ea, .22, 2, 26, z=-.08); pebbles(f, 100, (0x8aa8c4, 0x9cb8d0), (.07, .22)); 
@reg
def hell_a(f):
    f.ground(0x3a2028, 0x2c1a22, .08, z=-.2); s = L / 12; hgt = L / 14; R = hgt / 1.5
    for j in range(14):
        for i in range(12):
            x, y = (i + (.5 if j % 2 else 0) + .25) * s, (j + .5) * hgt; k = f.r.random()
            P = [(x + math.sin(a) * s * .55 * .97, y + math.cos(a) * R * .97 * .97) for a in [q * 1.0472 for q in range(6)]]
            if k < .035: f.poly(P, .06, 0xff6a18, z=-.18, bev=.02, tilt=0, glow=True, vary=0)
            else: f.poly(P, .2 + f.r.uniform(-.05, .02), f.r.choice((0x6c5660, 0x604c58, 0x76606a)), bev=.055, tilt=.05)
@reg
def hell_b(f):
    f.ground(0xff5a10, 0xffa030, .03, z=-.2); f.base = (f.base[0], f.base[1] * .0 + lin(0x2a161c), f.base[2])
    for p, q in f.voronoi(8, .95, .06): f.poly(q, .18 + f.r.uniform(-.04, .03), f.r.choice((0x5e4a54, 0x54424e)), bev=.08, tilt=.05)
    f.scatter(12, lambda x, y: crack(f, x, y, .0, 9, 0xff6a18, .028, True))
@reg
def storm_a(f):
    f.ground(0x20283c, 0x1a2236, .01, z=-.2)
    for x, y, w, h, t in f.flags(2.0, [(1, 1), (2, 1), (1, 2)], 0x62749a, gap=.05, tilt=0, vary=.07, alt=0x54668a, alt_p=.3):
        k = f.r.random()
        for a in (-1, 1):
            for b in (-1, 1): f.m.ball(.07, x + a * (w / 2 - .22), y + b * (h / 2 - .22), t - .19, 0xc89058, sz=.6, sub=2)
        if k < .28 and w == h: 
            f.rect(x - .62, y - .62, 1.24, 1.24, .02, 0x1c2438, z=t - .2, bev=0, tilt=0)
            for i in range(6): f.rect(x - .58, y - .56 + i * .2, 1.16, .1, .06, 0x8290b4, z=t - .2, bev=.02, tilt=0)
        elif k < .6: f.rect(x - w / 2 + .4, y - .05, w - .8, .1, .02, 0xc89058, z=t - .2, bev=.01, tilt=0)
    for i in range(0, 12, 6): f.rect(i - .04, 0, .08, L, .06, 0x50d8ff, z=-.2, bev=0, tilt=0, glow=True, vary=0)
@reg
def storm_b(f):
    f.ground(0x1a2236, 0x161c2c, .01, z=-.25)
    for i in range(48): f.rect(i * .25 + .04, 0, .1, L, .14, 0x64749a, bev=.02, tilt=0, vary=.06)
    for j in range(6): f.rect(0, j * 2 - .12, L, .24, .18, 0xb07c4c, bev=.03, tilt=0, vary=.05)
@reg
def swamp_a(f):
    f.ground(0x6a6644, 0x565a3a, .26, c3=0x4e6a34, z=-.1)
    for p, q in f.voronoi(7, 1, .2):
        if f.r.random() < .34: f.poly(q, .15 + f.r.uniform(-.04, .02), 0x858a6e, bev=.16, tilt=.05)
    f.scatter(46, lambda x, y: f.m.ball(f.r.uniform(.15, .5), x, y, -.14, f.r.choice((0x6c8e3c, 0x7c9c46, 0x5c7e36)), sz=.45, disp=.05)); pebbles(f, 60, (0x7c7a5e, 0xa06a3c))
@reg
def swamp_b(f):
    f.ground(0x5a5238, 0x464830, .3, c3=0x4a6230, z=-.1); pebbles(f, 90, (0x6e6a4c, 0x565640), (.06, .2)); f.scatter(12, lambda x, y: f.m.tube([(x + k * .4, y + math.sin(k + x) * .25, -.04 + .05 * math.sin(k * 1.3)) for k in range(7)], [.03, .08, .1, .1, .08, .06, .01], 0x6e563c, 6))
@reg
def abyss_a(f):
    f.ground(0x2a1c50, 0x1c1238, .04, z=-.22); u = 2.0
    for j in range(6):
        for i in range(6):
            x, y = (i + .5) * u, (j + .5) * u; c = .52; P = [(x + a * u * .48, y + b * u * .48) for a, b in ((-1, -c), (-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c))]; t = .2 + f.r.uniform(-.03, .02); f.poly(P, t, f.r.choice((0x7264ac, 0x665a9e, 0x7a6cb6)), bev=.05, tilt=.015)
            if (i + j) % 2 == 0: f.m.ring(.52, .028, x, y, t - .2, 0xd0a858, 24, 4); f.poly([(x + math.cos(a) * r, y + math.sin(a) * r) for a, r in [(k * .7854, .4 if k % 2 == 0 else .15) for k in range(8)]], .025, 0xd0a858, z=t - .2, bev=.01, tilt=0)
            f.poly([(i * u + math.cos(a) * .4, j * u + math.sin(a) * .4) for a in (0, 1.571, 3.142, 4.712)], .17, 0x40e8d8 if (i * 5 + j * 3) % 7 == 0 else 0x463a7c, bev=.04, tilt=0, glow=(i * 5 + j * 3) % 7 == 0, vary=.05)
@reg
def abyss_b(f):
    f.ground(0x241848, 0x180f32, .04, z=-.22)
    for p, q in f.voronoi(8, .9, .06): f.poly(q, .18 + f.r.uniform(-.05, .04), f.r.choice((0x5e5296, 0x544a88)), bev=.07, tilt=.07)
    f.scatter(5, lambda x, y: crack(f, x, y, .02, 6, 0xe050e0, .02, True))
def build(names):
    for n in names or [k for k in F]:
        t = time.time(); f = Floor(n); F[n](f); f.render(glow=n in ('hell_a', 'hell_b', 'storm_a', 'abyss_a', 'abyss_b')); print(n, round(time.time() - t, 1), 's')
