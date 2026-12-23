"""Digital clay: smoothly blended ellipsoids and tapered limbs, meshed, reduced by Blender and painted per vertex.
Shapes added while `s.limb` is set swing when the creature walks: (direction, pivot height, pivot depth)."""
from kit import *

class Sculpt:
    def __init__(self, m, k=0.07): self.m = m; self.k = k; self.a = []; self.cuts = []; self.limb = (0, 0, 0)
    def e(self, p, r, col, rot=None, k=None):
        """Ellipsoid at p with radii r (number or 3)."""
        r = np.array([r] * 3 if np.isscalar(r) else r, float); R = np.array(Euler(rot).to_matrix()) if rot else None; p = np.array(p, float)
        def d(X):
            q = X - p
            if R is not None: q = q @ R
            a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1) + 1e-9; return a * (a - 1) / b
        ext = r.max(); self.a.append((d, lin(col), k or self.k, self.limb, p - ext, p + ext)); return self
    def c(self, a, b, ra, rb, col, k=None):
        """Tapered capsule from a to b."""
        a, b = np.array(a, float), np.array(b, float); ab = b - a; L = max(ab @ ab, 1e-9)
        def d(X): t = np.clip(((X - a) @ ab) / L, 0, 1); return np.linalg.norm(X - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
        r = max(ra, rb); self.a.append((d, lin(col), k or self.k, self.limb, np.minimum(a, b) - r, np.maximum(a, b) + r)); return self
    def p(self, pts, rad, col, k=None):
        rad = rad if isinstance(rad, (list, tuple)) else [rad] * len(pts)
        for i in range(len(pts) - 1): self.c(pts[i], pts[i + 1], rad[i], rad[i + 1], col, k)
        return self
    def cut(self, p, r, col): t = Sculpt(self.m); t.e(p, r, col); self.cuts.append(t.a[0]); return self
    def field(self, X):
        D = None
        for d, _, k, *_ in self.a:
            v = d(X)
            if D is None: D = v
            else: h = np.clip(.5 + .5 * (D - v) / k, 0, 1); D = D * (1 - h) + v * h - k * h * (1 - h)
        for d, _, k, *_ in self.cuts: v = -d(X); h = np.clip(.5 - .5 * (v - D) / -.02, 0, 1); D = np.maximum(D, v)
        return D
    def go(self, tris=900, h=None, mottle=.07, paint=None, warm=.12):
        lo = np.min([a[4] for a in self.a], 0) - .12; hi = np.max([a[5] for a in self.a], 0) + .12; h = h or max(.022, (hi - lo).max() / 62)
        n = np.ceil((hi - lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1); D = self.field(G); S = D < 0
        # surface nets: one vertex per cell that the surface crosses
        c = np.zeros(tuple(n - 1), int); O = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        for o in O: c += S[o[0]:n[0] - 1 + o[0], o[1]:n[1] - 1 + o[1], o[2]:n[2] - 1 + o[2]]
        cell = (c > 0) & (c < 8); idx = -np.ones(cell.shape, int); C = np.argwhere(cell); idx[cell] = np.arange(len(C)); V = np.zeros((len(C), 3)); W = np.zeros(len(C))
        for a in O:
            for ax in range(3):
                if a[ax]: continue
                b = list(a); b[ax] = 1; da = D[tuple((C + a).T)]; db = D[tuple((C + b).T)]; x = (da < 0) != (db < 0); t = da / (da - db + 1e-12); P = (C + a).astype(float); P[:, ax] += t; V[x] += P[x]; W[x] += 1
        V = lo + V / W[:, None] * h; F = []
        for ax in range(3):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; sl = [slice(None)] * 3; sl[ax] = slice(0, -1); s2 = [slice(None)] * 3; s2[ax] = slice(1, None); A, B = S[tuple(sl)], S[tuple(s2)]
            for flip in (0, 1):
                E = np.argwhere(A & ~B if not flip else ~A & B); E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < n[u] - 1) & (E[:, v] < n[v] - 1)]; q = []
                for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)): z = E.copy(); z[:, u] += du; z[:, v] += dv; q.append(idx[tuple(z.T)])
                Q = np.stack(q if not flip else q[::-1], 1); F.append(Q[(Q >= 0).all(1)])
        F = np.concatenate(F); e = h * .5
        def grad(X): return np.stack([(self.field(X + d) - self.field(X - d)) for d in np.eye(3) * e], -1) / (2 * e)
        for _ in range(3): g = grad(V); V -= g * (self.field(V) / np.maximum((g * g).sum(-1), .2))[:, None] * .8
        me = bpy.data.meshes.new('s'); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris / (len(F) * 2)); md.use_collapse_triangulate = True
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:] for v in ev.vertices]); T = [list(p.vertices) for p in ev.polygons]; bpy.data.objects.remove(ob)
        # paint: blend the colours of whatever clay is nearest, then warm light above and cool shade below
        d = np.stack([a[0](V) for a in self.a], 1); w = np.exp(-np.maximum(d - d.min(1, keepdims=True), 0) / .022) + 1e-9; w /= w.sum(1, keepdims=True); col = w @ np.array([a[1] for a in self.a]); lm = np.array([a[3] for a in self.a], float)
        sw = w @ lm[:, 0]; act = (lm[:, 0] != 0).astype(float); wa = w * act; pv = (wa @ lm[:, 1:]) / np.maximum(wa.sum(1, keepdims=True), 1e-6)
        for a in self.cuts: near = np.exp(-np.abs(a[0](V)) / .012)[:, None]; col = col * (1 - near) + a[1] * near
        nz = grad(V); nz /= np.linalg.norm(nz, axis=1, keepdims=True) + 1e-9; k = np.array([1 + mottle * (noise.noise(Vector(v) * 5.5) + .5 * noise.noise(Vector(v) * 13)) for v in V]); col = col * k[:, None] * (1 + warm * nz[:, 2:3] * np.array([1.1, 1.0, .6]))
        if paint: col = np.array([paint(v, c, q) for v, c, q in zip(V, col, nz)])
        m = self.m; o = len(m.v); m.v += [m.T @ Vector(v) for v in V]; m.lb += [tuple(x) for x in np.column_stack([sw, pv])]; col = np.clip(col, 0, 1)
        for t in T: m.f.append([o + i for i in t]); m.c.append(col[t]); m.glow.append(False); m.smooth.append(True)
        self.a = []; self.cuts = []; return self
