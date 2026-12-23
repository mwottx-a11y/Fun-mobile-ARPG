"""The eight dungeon kits. Naming contract with js/world.js and js/data/rooms.js:
wt0..  tall wall faces (seen from the front)     wl0.. low walls (all sides)     pt/pl  tall/low corner posts
col    colonnade pillar    bank  2-unit liquid rim    bridge  2x2 walkway tile    everything else is a prop."""
from kit import *
pi = math.pi; sin, cos = math.sin, math.cos
KITS = {}
def kit(name, top=None):
    KITS[name] = {'top': top, 'models': {}}
    def reg(fn): KITS[name]['models'][fn.__name__.strip('_')] = fn; return fn
    return reg
def four(m, fn):
    m.inset = True
    for i in range(4):
        with m.at(rz=i * pi / 2): fn(i)
    m.inset = False
def rubble_top(m, col, h, n=3, w=2.0, k=0.16, cap=None):
    s = w / n
    for i in range(n):
        for j in range(n): m.box(s * .96, s * .96, 0.3 + m.r.uniform(0, k), (i - (n - 1) / 2) * s, (j - (n - 1) / 2) * s, h - 0.3, cap or col, 0.05, jit=0.03, vary=0.14, cull='d')
def rocks(m, col, h, n=3, spread=0.45, r=0.75, alt=None):
    """A lump of living rock that fills one tile."""
    m.rock(1.12, 0, 0, h * 0.32, col, sz=h * 0.62, sub=3)
    for i in range(n):
        a = m.r.uniform(0, 6.28); q = m.r.uniform(0.7, 1.15); m.rock(r * q, cos(a) * spread, sin(a) * spread, h * m.r.uniform(0.3, 0.75) * q, alt or col, sz=1.1, sub=2)
def eye(m, x, y, z, r, iris, lid=None, rz=0, rx=0):
    with m.at(x, y, z, rz, r, rx):
        m.ball(1, 0, 0, 0, 0xfff4e8, sub=2); m.ball(0.62, 0, -0.52, 0, iris, sy=0.75, sub=2, glow=True); m.ball(0.3, 0, -0.93, 0, 0x120818, sy=0.4, sub=1, vary=0)
        if lid: m.lathe([(1.1, 0), (1.02, 0.4), (0.7, 0.85), (0.02, 1.12)], 0, 0, 0.18, lid, 10, rx=0.45, smooth=True)
def face(m, col, dark, glow, s=1, horns=True, y=0, z=0, x=0):
    """A grotesque stone mask: the house style of this dungeon."""
    with m.at(x, y, z, 0, s):
        m.ball(0.8, 0, 0, 0.9, col, sy=0.55, sz=1.1, sub=3, disp=0.05)
        m.box(1.25, 0.3, 0.24, 0, -0.36, 1.18, col, 0.08, rx=0.25)
        for q in (-1, 1):
            m.ball(0.2, q * 0.3, -0.42, 1.02, dark, sy=0.5, sub=2, vary=0); m.ball(0.1, q * 0.3, -0.52, 1.02, glow, sy=0.5, sub=1, glow=True, vary=0); m.ball(0.26, q * 0.42, -0.36, 0.74, col, sub=2); m.ball(0.2, q * 0.78, 0, 1.0, col, sx=0.6, sz=1.5, sub=2)
            if horns: m.tube([(q * 0.5, 0, 1.6), (q * 0.85, -0.05, 1.85), (q * 1.0, -0.1, 2.25), (q * 0.86, -0.15, 2.5)], [0.17, 0.14, 0.08, 0.01], 0xe0d0b0, 7)
        m.ball(0.2, 0, -0.5, 0.82, col, sz=1.1, sub=2); m.ball(0.42, 0, -0.36, 0.42, dark, sy=0.45, sz=0.62, sub=2, vary=0)
        for q in (-0.22, -0.08, 0.08, 0.22): m.cyl(0.055, 0.01, 0.2, q, -0.5, 0.42, 0xf0e4c8, 4, rx=pi)
def fire(m, x, y, z, s=1, a=0xff7a18, b=0xffd860):
    for i in range(5): m.cyl(0.16 * s, 0.01, m.r.uniform(0.45, 0.85) * s, x + cos(i * 1.26) * 0.13 * s, y + sin(i * 1.26) * 0.13 * s, z, a, 5, rx=m.r.uniform(-.2, .2), ry=m.r.uniform(-.2, .2), glow=True, vary=0)
    m.cyl(0.15 * s, 0.01, 0.62 * s, x, y - 0.06 * s, z, b, 5, glow=True, vary=0)
def barrel(m, x=0, y=0, z=0, s=1, col=0xb07a44, hoop=0x4a4650):
    with m.at(x, y, z, m.r.random(), s):
        m.lathe([(0.3, 0), (0.38, 0.22), (0.4, 0.45), (0.38, 0.68), (0.3, 0.9), (0.26, 0.9), (0.26, 0.84)], 0, 0, 0, col, 12, vary=0.12)
        for h in (0.16, 0.7): m.ring(0.375, 0.028, 0, 0, h, hoop, 12, 4)
def crate(m, x=0, y=0, z=0, s=1, col=0xe0ac6a, rz=0):
    with m.at(x, y, z, rz, s):
        m.box(0.74, 0.74, 0.74, 0, 0, 0.03, col, 0.02)
        for a in (-1, 1):
            for b in (-1, 1): m.box(0.12, 0.12, 0.8, a * 0.36, b * 0.36, 0, col, 0.02); m.box(0.8, 0.1, 0.11, 0, a * 0.37, 0.35 + b * 0.34, col, 0.02); m.box(0.1, 0.8, 0.11, a * 0.37, 0, 0.35 + b * 0.34, col, 0.02)
        m.box(0.86, 0.05, 0.09, 0, -0.385, 0.36, col, 0.01, ry=0.75)
def plank_bridge(m, col, rope=None):
    for i in range(7): m.box(0.27, 1.9 + m.r.uniform(-.12, .1), 0.09, -0.86 + i * 0.287, m.r.uniform(-.04, .04), -0.06, col, 0.02, vary=0.16, rz=m.r.uniform(-.03, .03))
    for q in (-1, 1): m.box(2, 0.14, 0.14, 0, q * 0.72, -0.2, col, 0.02)
    if rope: 
        for q in (-1, 1): m.tube([(-1, q * .95, .5), (0, q * .95, .34), (1, q * .95, .5)], 0.035, rope, 5); m.cyl(0.07, 0.06, 0.75, -0.9, q * 0.95, -0.15, col, 6)
def stone_bridge(m, col, trim=None):
    for i in range(3):
        for j in range(3): m.box(0.64, 0.64, 0.3, (i - 1) * 0.66, (j - 1) * 0.6, -0.29, col, 0.05, jit=0.01, vary=0.12)
    for q in (-1, 1):
        m.box(2, 0.2, 0.5, 0, q * 0.95, -0.3, trim or col, 0.05)

# ============ CRYPT: a gothic undercroft, violet stone, candle gold ============
S, S2, BONE, GOLD, CLOTH = 0x8a8298, 0x6e6680, 0xe6dcc0, 0xd8a840, 0x9a2436
K = kit('crypt', (0x6a8a4a, 0.42, 1))
def crypt_cap(m, h=3): 
    m.box(2.0, 0.5, 0.2, 0, -0.86, h - 0.2, 0xa49cae, 0.05); m.box(2.0, 1.7, 0.22, 0, 0.2, h - 0.3, 0x3a3448, 0.04, cull='bd')
def crypt_foot(m): m.box(2.0, 0.42, 0.26, 0, -0.98, 0, S2, 0.06)
@K
def wt0(m): m.bricks(2, 2.85, S, 7, 2.5, alt=0x9c8a8a); crypt_cap(m); crypt_foot(m)
@K
def wt1(m): # skull niche
    m.bricks(2, 2.85, S, 7, 2.5, hole=lambda x, z, w: abs(x) - w < 0.42 and 0.75 < z < 2.15); crypt_cap(m); crypt_foot(m)
    m.box(1.1, 0.4, 1.5, 0, -0.62, 0.72, 0x241e30, 0, cull='b'); m.box(1.2, 0.5, 0.12, 0, -0.98, 0.66, 0xa49cae, 0.03)
    for i in range(5): a = pi * (i + .5) / 5; m.box(0.24, 0.36, 0.34, cos(a) * 0.6, -1.0, 1.65 + sin(a) * 0.52, 0xa49cae, 0.05, ry=pi / 2 - a)
    for x, z, s in ((-.3, .95, .15), (0.02, .95, .16), (.31, .95, .15), (-.15, 1.24, .15), (.17, 1.24, .14)): m.skull(x, -0.92, z, s, rz=m.r.uniform(-.3, .3))
    m.candle(-0.42, -1.1, 0.78, 0.2, 0.04); m.candle(0.44, -1.1, 0.78, 0.3, 0.04)
@K
def wt2(m): # stained glass lancet
    m.bricks(2, 2.85, S, 7, 2.5, hole=lambda x, z, w: abs(x) - w < 0.36 and 0.6 < z < 2.7); crypt_cap(m, 3.1); crypt_foot(m)
    P = [(-.42, .8), (.42, .8), (.42, 1.9), (.25, 2.35), (0, 2.62), (-.25, 2.35), (-.42, 1.9)]; m.plate(P, -0.8, -0.7, 0x181024)
    cols = [0xff5a7a, 0x4ad0e0, 0xffc040, 0x9a6aff, 0x50e090]
    for r in range(5):
        for c in range(2): m.box(0.34, 0.05, 0.3, (c - .5) * .38, -0.84, 0.86 + r * 0.33, cols[(r * 2 + c) % 5], 0.02, glow=True)
    m.cyl(0.24, 0.24, 0.05, 0, -0.86, 2.2, 0xffd860, 6, rx=pi / 2, glow=True)
    for a, b in zip(P, P[1:] + P[:1]): m.tube([(a[0], -0.98, a[1]), (b[0], -0.98, b[1])], 0.09, 0xa49cae, 5, smooth=False)
@K
def wt3(m):
    m.bricks(2, 2.85, S, 7, 2.5); crypt_cap(m); crypt_foot(m); m.banner(1.0, 1.9, 0, -1.2, 2.65, CLOTH, GOLD, lambda x, y, z: m.skull(x, y - .02, z, .2, GOLD))
@K
def wt4(m): # collapsed, roots
    m.bricks(2, 2.85, S, 7, 2.5, hole=lambda x, z, w: z > 2.7 - abs(x - .3) * 1.4 + m.r.uniform(-.2, .2)); crypt_foot(m); m.box(2, 1.6, 1.7, 0, 0.2, 0, 0x3a3448, 0.05, cull='bd'); m.rock(.7, -.5, 0.1, 1.9, S2); m.rock(.6, .6, 0.2, 1.7, S2)
    for i in range(5): m.box(.4, .3, .26, m.r.uniform(-.8, .8), -1.25 - m.r.random() * .4, 0, S, .04, jit=.03, rz=m.r.uniform(0, 3))
def cr_low(m, v):
    four(m, lambda i: m.bricks(2, 1.0, S, 3, 2.5, alt=0x9c8a8a)); rubble_top(m, S, 1.15, 3, cap=0xa49cae if v == 0 else 0x968e9e)
    if v == 1: m.skull(.3, -.4, 1.35, .2, rz=.4); m.candle(-.4, -.5, 1.2, .3); m.candle(-.2, -.62, 1.2, .18)
@K
def wl0(m): cr_low(m, 0)
@K
def wl1(m): cr_low(m, 1)
@K
def pt(m):
    four(m, lambda i: m.bricks(1.7, 2.9, S, 7, 2, y=-0.85)); m.box(2, 2, .35, 0, 0, 0, S2, .08); m.box(1.95, 1.95, .28, 0, 0, 2.9, 0xa49cae, .08); m.box(1.2, 1.2, .3, 0, 0, 3.15, S, .08, taper=.7)
@K
def pl(m): cr_low(m, 0)
@K
def col(m):
    m.box(1.5, 1.5, .3, 0, 0, 0, S2, .08); m.lathe([(.68, .3), (.68, .42), (.55, .5), (.5, .6), (.47, 2.3), (.55, 2.4), (.7, 2.55), (.7, 2.7)], 0, 0, 0, S, 10); m.box(1.5, 1.5, .25, 0, 0, 2.7, 0xa49cae, .06)
    for i in range(4): a = i * pi / 2; m.skull(sin(a) * .54, -cos(a) * .54, 2.25, .15, rz=a)
@K
def bank(m):
    for i in range(3): m.box(.66, .5, .55, (i - 1) * .667, .1, -.48, 0xa49cae, .06, jit=.012, vary=.12)
@K
def bridge(m): stone_bridge(m, S, 0xa49cae)
@K
def sarcophagus(m):
    m.box(1.3, 2.3, .2, 0, 0, 0, S2, .05); m.box(1.1, 2.1, .6, 0, 0, .18, S, .05)
    for i in range(3): m.box(.06, .5, .4, .56, -.66 + i * .66, .28, S2, .02); m.box(.06, .5, .4, -.56, -.66 + i * .66, .28, S2, .02)
    m.box(1.25, 2.2, .16, .04, 0, .78, 0xa49cae, .05, rz=.05)
    with m.at(.04, 0, .94, .05): m.ball(.2, 0, .74, .1, 0xb8b0c0); m.ball(.34, 0, .05, .02, 0xb8b0c0, sy=1.9, sz=.55); m.box(.09, 1.1, .08, 0, -.1, .18, GOLD, .02); m.box(.42, .09, .08, 0, .22, .18, GOLD, .02)
@K
def grave(m):
    m.plate([(-.42, 0), (.42, 0), (.42, .85), (.28, 1.12), (0, 1.22), (-.28, 1.12), (-.42, .85)], -.11, .11, S, jit=.02); m.box(1.05, .5, .16, 0, 0, 0, S2, .05); m.skull(0, -.16, .85, .15, 0xb8b0c0); m.box(.5, .04, .05, 0, -.13, .5, S2, 0); m.box(.4, .04, .05, 0, -.13, .38, S2, 0); m.box(.8, 1.5, .16, 0, -.95, -.02, 0x4a3c34, .07, jit=.03)
@K
def angel(m): # hooded mourner
    m.box(1.2, 1.2, .35, 0, 0, 0, S2, .08); m.box(.95, .95, .3, 0, 0, .35, S, .06); c = 0xb4acbe
    m.lathe([(.42, 0), (.36, .3), (.26, .8), (.3, 1.1), (.1, 1.35)], 0, 0, .65, c, 10, disp=.03); m.ball(.24, 0, -.06, 2.05, c, sz=1.15); m.ball(.17, 0, -.18, 2.02, 0x2a2434, sub=1, vary=0)
    for q in (-1, 1):
        m.tube([(q * .3, 0, 1.65), (q * .3, -.28, 1.35), (q * .05, -.4, 1.45)], [.1, .09, .06], c, 6)
        for i in range(5): m.box(.13, .06, .95 - i * .13, q * (.32 + i * .13), .22 + i * .03, 1.1 + i * .16, c, .02, ry=q * (.25 + i * .13), taper=.4)
    m.candle(0, -.42, 1.48, .16, .04)
@K
def candelabra(m):
    m.lathe([(.32, 0), (.3, .06), (.07, .14), (.05, .8), (.1, .9), (.04, 1), (.04, 1.35)], 0, 0, 0, GOLD, 8)
    for i in range(5): a = i * 6.283 / 5; p = (cos(a) * .42, sin(a) * .42); m.tube([(0, 0, .95), (p[0] * .7, p[1] * .7, .9), (p[0], p[1], 1.1)], .03, GOLD, 5); m.candle(p[0], p[1], 1.1, m.r.uniform(.18, .32), .05)
    m.candle(0, 0, 1.35, .3, .05)
@K
def bones(m):
    for i in range(9): a, q = i * 2.4, .16 * math.sqrt(i); m.skull(cos(a) * q * 1.5, sin(a) * q * 1.5, .16 + max(0, .5 - q) * .55, .17, rz=m.r.uniform(-1, 1), rx=m.r.uniform(-.4, .4))
    for i in range(7): x, y, a = m.r.uniform(-.8, .8), m.r.uniform(-.7, .5), m.r.uniform(0, 3); m.tube([(x - cos(a) * .3, y - sin(a) * .3, .07), (x + cos(a) * .3, y + sin(a) * .3, .07)], [.06, .04], BONE, 5)
@K
def pew(m):
    w = 0x6a4430; m.box(2.6, .55, .1, 0, 0, .42, w, .03); m.box(2.6, .1, .55, 0, .28, .45, w, .03, rx=-.12)
    for q in (-1, 1): m.box(.12, .7, .95, q * 1.28, .05, 0, 0x5a3828, .04)
@K
def altar(m):
    m.box(3, 1.6, .22, 0, 0, 0, S2, .06); m.box(2.2, 1.0, .85, 0, 0, .22, S, .06); m.box(2.5, 1.25, .16, 0, 0, 1.05, 0xa49cae, .05); m.box(.9, 1.29, .5, 0, 0, .74, CLOTH, .02); m.box(.9, 1.31, .06, 0, 0, .8, GOLD, 0)
    m.skull(0, 0, 1.6, .38, rz=0); m.candle(-.9, -.1, 1.2, .5, .07); m.candle(-.68, -.3, 1.2, .3, .06); m.candle(.9, -.1, 1.2, .42, .07); m.candle(.7, -.32, 1.2, .24, .06)
@K
def urn(m): m.lathe([(.16, 0), (.2, .05), (.12, .14), (.3, .4), (.34, .62), (.2, .85), (.24, .95), (.02, 1.08)], 0, 0, 0, 0x5a7a78, 10); m.ring(.33, .03, 0, 0, .62, GOLD, 10, 4)
@K
def carpet(m):
    m.ground = False; m.box(3.4, 5.6, .03, 0, 0, 0, CLOTH, 0); m.box(3.0, 5.2, .035, 0, 0, 0, GOLD, 0); m.box(2.8, 5, .04, 0, 0, 0, 0x7a1a2c, 0)
    for i in range(5): m.box(.62, .62, .045, 0, (i - 2) * .95, 0, GOLD, 0, rz=pi / 4); m.box(.44, .44, .05, 0, (i - 2) * .95, 0, CLOTH, 0, rz=pi / 4)
@K
def boss(m): # throne of bones
    m.box(5, 3, .3, 0, 0, 0, S2, .08); m.box(4, 2.4, .3, 0, .2, .3, S, .08); m.box(2, 1.4, .9, 0, .4, .6, 0x4a4058, .08); m.box(1.7, .9, .12, 0, -.05, 1.5, CLOTH, .04); m.box(2, .4, 3, 0, 1, .6, 0x4a4058, .1, taper=.85)
    for i in range(9): a = pi * (i + .5) / 9; m.tube([(cos(a) * .7, .95, 2.6 + sin(a) * .5), (cos(a) * 1.5, .9, 2.7 + sin(a) * 1.3)], [.13, .02], BONE, 5)
    m.skull(0, .7, 3.0, .5)
    for q in (-1, 1):
        m.skull(q * 1.05, -.35, 1.7, .26); m.tube([(q * 1.05, .9, 1.6), (q * 1.05, -.3, 1.5)], .13, BONE, 6)
        for i in range(6): m.skull(q * (1.7 + m.r.uniform(-.3, .3)), m.r.uniform(-.9, .6), .78 + (i // 4) * .3, .2, rz=m.r.uniform(-.8, .8))
        m.candle(q * 2.2, -1.1, .3, .7, .09); m.candle(q * 2.0, -1.2, .3, .4, .08)

# ============ CAVES: goblin mine, ochre rock, teal fungus, purple gems ============
R1, R2, WD, WD2, TEAL, GEM = 0xa8744a, 0x835638, 0x9a6a3a, 0x6e4826, 0x3ae0c8, 0xb050ff
K = kit('caves', (0x7a9a48, 0.3, 1))
@K
def wt0(m): rocks(m, R1, 2.9, 4, .5, .85, R2)
@K
def wt1(m): # timber support and lantern
    rocks(m, R2, 2.9, 3, .35, .8, R1)
    for q in (-1, 1): m.box(.28, .28, 2.7, q * .82, -1.05, 0, WD, .05, jit=.02); m.box(.16, .16, 1, q * .55, -1.05, 1.9, WD2, .03, ry=-q * .8)
    m.box(2.2, .34, .3, 0, -1.05, 2.6, WD, .06, jit=.02); m.chain(0, -1.15, 2.6, 2.15); m.cyl(.16, .16, .32, 0, -1.15, 1.8, 0xffc050, 6, glow=True); m.cyl(.2, .06, .14, 0, -1.15, 2.1, 0x4a4040, 6); m.cyl(.2, .2, .06, 0, -1.15, 1.76, 0x4a4040, 6)
@K
def wt2(m): # gem seam
    rocks(m, R1, 2.8, 3, .45, .85, R2)
    for i in range(7): m.crystal(m.r.uniform(-.6, .6), -.85 - m.r.random() * .15, m.r.uniform(.5, 1.7), m.r.uniform(.4, .85), .13, GEM if i % 3 else 0xff70d0, rx=m.r.uniform(.5, 1.3), ry=m.r.uniform(-.7, .7), glow=True)
@K
def wt3(m): # shelf fungus
    rocks(m, R2, 3, 4, .5, .85, R1)
    for i in range(5): m.lathe([(.05, -.12), (.42, -.02), (.4, .06), (.1, .12)], m.r.uniform(-.6, .6), -.95, .6 + i * .38, TEAL if i % 2 else 0xffa850, 10, smooth=True, glow=i % 2 == 1)
@K
def wt4(m): # goblin door face
    rocks(m, R1, 3, 3, .4, .8, R2); face(m, 0x8a6a4a, 0x2a1810, 0xffd040, 1.0, False, -.72, .5)
@K
def wl0(m): rocks(m, R1, 1.25, 4, .5, .6, R2)
@K
def wl1(m): rocks(m, R2, 1.2, 3, .5, .6, R1); m.mushroom(.3, -.5, .5, .3, TEAL, glow=True, z=.75); m.mushroom(-.2, -.7, .35, .2, TEAL, glow=True, z=.6)
@K
def pt(m): rocks(m, R2, 3.1, 4, .5, .85, R1)
@K
def pl(m): rocks(m, R2, 1.3, 4, .5, .6, R1)
@K
def col(m): # natural column
    m.lathe([(1.0, 0), (.7, .35), (.42, 1), (.38, 1.6), (.55, 2.3), (.95, 2.9), (.7, 3.1)], 0, 0, 0, R1, 9, jit=.08, disp=.08)
    for i in range(4): a = i * 1.6; m.rock(.35, cos(a) * .8, sin(a) * .8, .15, R2)
@K
def bank(m):
    for i in range(3): m.rock(.42, (i - 1) * .68, .15, -.18, R2 if i % 2 else R1, sz=.75, sub=1)
@K
def bridge(m): plank_bridge(m, WD, 0xc8a870)
@K
def stalagmite(m):
    for x, y, h, r in ((0, 0, 1.9, .42), (.5, .2, 1.1, .28), (-.45, -.1, .8, .26), (.15, -.45, .55, .2)): m.lathe([(r * 1.25, 0), (r, h * .15), (r * .62, h * .5), (r * .3, h * .82), (.02, h)], x, y, 0, R1 if h > 1 else R2, 8, jit=.03, disp=.04)
@K
def fungus(m):
    for x, y, h, r, c in ((0, 0, 1.5, .8, 0xff6a50), (.75, -.35, .8, .42, 0xff9a50), (-.65, -.3, .95, .45, 0xff6a50), (.2, -.75, .4, .24, 0xff9a50), (-.3, -.7, .3, .18, TEAL)): m.mushroom(x, y, h, r, c, glow=c == TEAL)
@K
def glowcap(m):
    for i in range(6): a = i * 1.1; q = .15 + .1 * i; m.mushroom(cos(a) * q, sin(a) * q, m.r.uniform(.25, .75), m.r.uniform(.13, .27), TEAL, None, 0xb0e8d8, glow=True)
@K
def minecart(m):
    for q in (-1, 1): m.box(.1, 3, .08, q * .42, 0, .05, 0x6a6470, .02)
    for i in range(5): m.box(1.3, .2, .07, 0, -1.2 + i * .6, 0, WD2, .02, jit=.02)
    with m.at(0, 0, .3, .0):
        m.box(1.0, 1.4, .1, 0, 0, 0, 0x5a5460, .02); m.box(1.1, .1, .7, 0, -.72, .05, WD, .03, rx=.15); m.box(1.1, .1, .7, 0, .72, .05, WD, .03, rx=-.15)
        for q in (-1, 1): m.box(.1, 1.45, .7, q * .55, 0, .05, WD, .03, ry=q * .12); m.box(1.24, .06, .7, 0, 0, .05, 0x5a5460, .01) if q > 0 else None
        for i in range(12): m.rock(m.r.uniform(.13, .24), m.r.uniform(-.38, .38), m.r.uniform(-.5, .5), .68 + m.r.random() * .14, 0xffc838 if i % 4 else GEM, sub=1, rough=.2, glow=i % 4 == 0)
    for x in (-.5, .5):
        for y in (-.45, .45): m.cyl(.2, .2, .1, x, y, .15, 0x4a4450, 10, ry=pi / 2)
@K
def barrels(m): barrel(m, -.45, .1); barrel(m, .45, .15, 0, .9); barrel(m, .05, -.6, 0, .75); barrel(m, 0, .1, .9, .8)
@K
def crates(m): crate(m, -.4, .1, 0, 1, rz=.1); crate(m, .5, .2, 0, .85, rz=-.2); crate(m, -.05, .15, .8, .8, rz=.5); m.box(.5, .4, .25, .35, -.55, 0, 0xc8b088, .1, disp=.05)
@K
def tent(m): # goblin tent
    c = 0xb86a3a; m.lathe([(1.15, 0), (1.05, .15), (.5, 1.25), (.1, 1.95)], 0, 0, 0, c, 7, jit=.04)
    for i in range(7): a = i / 7 * 6.283; m.tube([(cos(a) * 1.2, sin(a) * 1.2, 0), (cos(a) * -.16, sin(a) * -.16, 2.3)], .04, WD2, 5)
    m.plate([(-.36, 0), (.36, 0), (0, 1.1)], -1.12, -.7, 0x20140c); m.box(.45, .06, .4, .55, -.86, .55, 0xd8b050, .01, rx=-.42, rz=.5); m.skull(0, -.75, 1.35, .17)
@K
def totem(m):
    m.cyl(.42, .3, 1.7, 0, 0, 0, WD, 8, jit=.02)
    for i, (c, g) in enumerate(((0x4a9a5a, 0xffe040), (0xc8583a, 0xffffff), (0x4a78b8, 0xffe040))): face(m, c, 0x20140c, g, .5, i == 2, -.22, .08 + i * .72)
    for q in (-1, 1): m.box(1.0, .08, .4, q * .7, 0, 1.75, 0xd8a840, .03, ry=-q * .3, taper=.6)
@K
def cauldron(m):
    for i in range(8): a = i * .785; m.rock(.18, cos(a) * .75, sin(a) * .75, .1, R2, sub=1)
    for i in range(4): m.tube([(cos(i * 1.57) * .55, sin(i * 1.57) * .55, .06), (0, 0, .22)], .08, WD2, 5)
    fire(m, 0, 0, .1, .8); m.lathe([(.2, .4), (.5, .55), (.58, .85), (.46, 1.12), (.54, 1.2), (.44, 1.2), (.42, 1.08)], 0, 0, 0, 0x3a3640, 12); m.cyl(.44, .44, .04, 0, 0, 1.08, 0x90e040, 12, glow=True); m.ball(.1, .15, -.1, 1.14, 0xb8ff60, sub=1, glow=True); m.tube([(.1, .1, 1.05), (.42, .3, 1.75)], .035, WD, 5)
@K
def pebbles(m):
    for i in range(7): m.rock(m.r.uniform(.08, .2), m.r.uniform(-.7, .7), m.r.uniform(-.7, .7), .05, R2, sub=1)
@K
def boss(m): # colossal goblin idol
    m.box(4.6, 2.6, .35, 0, 0, 0, R2, .1, jit=.04); m.box(3.6, 2, .3, 0, .1, .35, R1, .1, jit=.04); face(m, 0x5a9a5a, 0x1c140c, 0xffd040, 1.7, True, 0, .5)
    for q in (-1, 1): m.tube([(q * 1.2, .1, 2.1), (q * 2.0, .2, 2.6), (q * 2.5, .25, 2.5)], [.4, .28, .02], 0x5a9a5a, 7); m.ring(.2, .05, q * 2.1, 0, 2.15, GOLD, 10, 5, rx=pi / 2); fire(m, q * 1.9, -.8, .8, 1); m.lathe([(.15, 0), (.12, .5), (.4, .8), (.42, .9)], q * 1.9, -.8, .0, 0x5a5460, 8)
    for i in range(16): m.rock(m.r.uniform(.1, .2), m.r.uniform(-1.3, 1.3), -1.0 - m.r.random() * .5, .4 if i % 2 else .1, 0xffc838, sub=1, rough=.2)

# ============ NEST: plum resin, silk, glowing eggs ============
P1, P2, SILK, EGG, EG2 = 0x94709e, 0x745a88, 0xe8e4ee, 0xb8f060, 0xff80c0
K = kit('nest', None)
def web(m, x, y, z, R, n=8, rings=4, rx=pi / 2, col=SILK, rz=0):
    with m.at(x, y, z, rz, 1, rx):
        P = [(cos(i / n * 6.283) * R * m.r.uniform(.85, 1.1), sin(i / n * 6.283) * R * m.r.uniform(.85, 1.1)) for i in range(n)]
        for p in P: m.tube([(0, 0, 0), (p[0], p[1], 0)], .018, col, 3)
        for k in range(1, rings + 1):
            q = k / (rings + .3)
            for i in range(n): a, b = P[i], P[(i + 1) % n]; m.tube([(a[0] * q, a[1] * q, 0), ((a[0] + b[0]) / 2 * q * .88, (a[1] + b[1]) / 2 * q * .88, 0), (b[0] * q, b[1] * q, 0)], .014, col, 3)
def eggs(m, n=7, s=1, spread=.5, z=0, y=0):
    for i in range(n):
        a = i * 2.4; q = spread * math.sqrt(i / n); r = m.r.uniform(.17, .32) * s; c = EGG if i % 3 else EG2
        m.ball(r, cos(a) * q, y + sin(a) * q, z + r * 1.05, c, sz=1.35, glow=True, vary=.12); m.lathe([(r * .9, 0), (r * 1.05, r * .4), (r * .8, r * .65)], cos(a) * q, y + sin(a) * q, z, P2, 8)
def resin(m, h, n=4):
    rocks(m, P1, h, n, .5, .7 if h < 2 else .85, P2)
    for i in range(4): x = m.r.uniform(-.8, .8); m.tube([(x, -.6, h * .85), (x + .1, -1.0, h * .5), (x - .05, -1.08, 0)], [.16, .1, .2], P2, 6)
@K
def wt0(m): resin(m, 2.9)
@K
def wt1(m): resin(m, 2.9, 3); web(m, 0, -1.12, 1.6, 1.05); m.ball(.13, .2, -1.2, 1.5, 0x201428); [m.tube([(.2, -1.2, 1.5), (.2 + q * .2, -1.3, 1.6 + k), (.2 + q * .34, -1.2, 1.45 + k)], .02, 0x201428, 3) for q in (-1, 1) for k in (-.12, 0, .12)]
@K
def wt2(m): resin(m, 2.9, 3); m.box(1.2, .3, 1.3, 0, -.85, .7, 0x1c1024, .3); eggs(m, 6, .95, .4, .7, -1.0)
@K
def wt3(m): # cocooned adventurer
    resin(m, 3, 3); m.lathe([(.05, .4), (.3, .7), (.38, 1.3), (.3, 1.9), (.22, 2.15), (.05, 2.5)], 0, -1.05, 0, SILK, 10, disp=.04); m.ball(.17, 0, -1.28, 1.95, 0xe0a880, sub=2); [m.ball(.035, q * .07, -1.44, 1.98, 0x181018, sub=1, vary=0) for q in (-1, 1)]
    for z in (.8, 1.05, 1.3, 1.6): m.ring(.37, .03, 0, -1.05, z, 0xc8c0d4, 10, 4, rx=m.r.uniform(-.25, .25))
@K
def wl0(m): resin(m, 1.2)
@K
def wl1(m): resin(m, 1.15, 3); eggs(m, 5, .7, .4, .85, -.3)
@K
def pt(m): resin(m, 3.1)
@K
def pl(m): resin(m, 1.25)
@K
def col(m): # silk-wrapped pillar
    m.lathe([(1.0, 0), (.6, .3), (.36, 1.1), (.34, 1.7), (.6, 2.5), (1.0, 3)], 0, 0, 0, P1, 9, disp=.09)
    for i in range(7): m.ring(.4 + abs(i - 3) * .05, .04, 0, 0, .5 + i * .32, SILK, 12, 4, rx=m.r.uniform(-.2, .2), ry=m.r.uniform(-.2, .2))
@K
def bank(m):
    for i in range(3): m.rock(.42, (i - 1) * .68, .15, -.18, P2 if i % 2 else P1, sz=.75, sub=1)
@K
def bridge(m): # silk hammock
    for i in range(9): m.tube([(-1, -1 + i * .25, -.02), (0, -1 + i * .25, -.12), (1, -1 + i * .25, -.02)], .05, SILK, 5)
    for i in range(7): m.tube([(-.9 + i * .3, -1, -.05), (-.9 + i * .3, 1, -.05)], .04, 0xc8c0d4, 4)
@K
def eggcluster(m): eggs(m, 9, 1.15, .75)
@K
def cocoon(m):
    m.lathe([(.12, 0), (.36, .3), (.45, .9), (.34, 1.4), (.12, 1.75), (.03, 2.1)], 0, 0, 0, SILK, 10, disp=.05)
    for z in (.4, .7, 1.0, 1.3): m.ring(.43, .03, 0, 0, z, 0xc0b8d0, 10, 4, rx=m.r.uniform(-.3, .3), ry=m.r.uniform(-.3, .3))
    m.tube([(.3, -.3, .9), (.55, -.55, 1.1), (.62, -.6, 1.35)], [.09, .08, .05], BONE, 6); web(m, 0, 0, .02, 1.0, 7, 2, 0)
@K
def webposts(m):
    for q in (-1, 1): m.tube([(q * 1.3, 0, 0), (q * 1.15, .1, 1.2), (q * .7, .1, 2.2)], [.3, .16, .05], P1, 7)
    web(m, 0, .02, 1.1, 1.05, 9, 5)
@K
def ribs(m):
    m.tube([(0, -1.5, .1), (0, 0, .2), (0, 1.5, .1)], .13, BONE, 6)
    for i in range(5):
        for q in (-1, 1): y = -1.1 + i * .55; h = 1.35 - abs(i - 2) * .2; m.tube([(0, y, .15), (q * .75, y, .45), (q * .85, y, h * .75), (q * .4, y, h)], [.09, .08, .07, .02], BONE, 6)
    m.skull(0, -1.75, .32, .35)
@K
def spidereye(m): # stone spider idol
    m.ball(.7, 0, .3, .8, P2, sy=1.2); m.ball(.45, 0, -.6, .75, P1)
    for i in range(6): m.ball(.09 + .03 * (i < 2), (-1) ** i * (.12 + .1 * (i // 2)), -.98 + .05 * (i // 2), .85 + .12 * (i // 2), 0xff3060, sub=1, glow=True, vary=0)
    for q in (-1, 1):
        for k in range(4): y = -.5 + k * .35; m.tube([(q * .4, y * .5, .8), (q * 1.0, y, 1.5 - k * .1), (q * 1.45, y * 1.7, 0)], [.13, .1, .02], P2, 6)
@K
def puffs(m):
    for i in range(5): m.mushroom(m.r.uniform(-.5, .5), m.r.uniform(-.5, .5), m.r.uniform(.2, .55), m.r.uniform(.14, .26), EG2, None, 0xd8c0d8, glow=True)
@K
def webfloor(m): m.ground = False; web(m, 0, 0, .03, 3.2, 11, 7, 0)
@K
def silkball(m):
    for x, y, r in ((0, 0, .34), (.5, .2, .22), (-.35, -.35, .18)): m.ball(r, x, y, r * .85, SILK, disp=.04)
@K
def boss(m): # the brood throne
    m.rock(1.8, 0, .4, .5, P2, sx=1.5, sz=.7, sub=3); eggs(m, 16, 1.5, 2.1, .3, -.2); m.ball(1.1, 0, .5, 2.2, EGG, sz=1.3, glow=True, sub=3); web(m, 0, 1.0, 2.6, 2.7, 11, 6)
    for i in range(6): a = i * 1.05; m.tube([(cos(a) * 1.4, .5 + sin(a) * .8, .4), (cos(a) * 1.4, .5 + sin(a) * 1.0, 2), (cos(a) * .7, .5 + sin(a) * .5, 3.5)], [.25, .16, .05], P1, 7)

# ============ FROZEN: drowned winter keep, blue ice, lantern orange ============
I1, I2, SNOW, ICEG, LAMP = 0x86b8dc, 0x5a86b4, 0xf4faff, 0x8ae8ff, 0xffb048
K = kit('frozen', (0xf6fbff, -0.25))
def icicles(m, z, y=-1.05, n=7, w=1.8, l=.6):
    for i in range(n): h = m.r.uniform(.25, 1) * l; m.cyl(.07, .005, h, -w / 2 + w * (i + .5) / n, y, z - h, 0xc8f0ff, 5, rx=0 * pi, taper=None) if False else m.lathe([(.005, -h), (.05, -h * .4), (.08, 0)], -w / 2 + w * (i + .5) / n, y, z, 0xc8f0ff, 5)
def iceblocks(m, h, hole=None): m.bricks(2, h, I1, max(2, int(h / .55)), 1.8, hole=hole, mortar=0x2a4468, alt=0xa8d4ee, bev=.06, d=.3)
@K
def wt0(m): iceblocks(m, 2.8); rubble_top(m, I1, 2.95); icicles(m, 2.65)
@K
def wt1(m): # someone froze here
    iceblocks(m, 2.8, lambda x, z, w: abs(x) - w < .4 and .4 < z < 2.3); rubble_top(m, I1, 2.95); m.box(1.1, .35, 2, 0, -.75, .3, 0x9ae0ff, .1, glow=True)
    d = 0x2c5478; m.ball(.2, 0, -.96, 1.75, d, sy=.3); m.box(.45, .1, .7, 0, -.96, .95, d, .1); [m.tube([(q * .2, -.96, 1.5), (q * .42, -.96, 1.75), (q * .35, -.96, 2.05)], .07, d, 5) for q in (-1, 1)]; [m.box(.14, .1, .5, q * .12, -.96, .45, d, .04) for q in (-1, 1)]; icicles(m, 2.65)
@K
def wt2(m):
    iceblocks(m, 2.8); rubble_top(m, I1, 2.95); m.banner(1, 1.7, 0, -1.25, 2.5, 0x2c58a8, 0xe8f4ff); icicles(m, 2.62, n=5)
@K
def wt3(m): # lantern
    iceblocks(m, 2.8); rubble_top(m, I1, 2.95); m.tube([(0, -.9, 2.1), (0, -1.4, 2.2)], .05, 0x3a4458, 5); m.cyl(.17, .17, .34, 0, -1.4, 1.7, LAMP, 6, glow=True); m.cyl(.23, .05, .18, 0, -1.4, 2.03, 0x3a4458, 6); m.cyl(.21, .21, .06, 0, -1.4, 1.65, 0x3a4458, 6)
@K
def wt4(m): rocks(m, I2, 2.9, 4, .5, .85, I1); [m.crystal(m.r.uniform(-.6, .6), -.8, m.r.uniform(.1, 1), m.r.uniform(.8, 1.5), .18, ICEG, rx=m.r.uniform(.2, .7), ry=m.r.uniform(-.5, .5), glow=True) for i in range(5)]
def ice_low(m): four(m, lambda i: iceblocks(m, 1.0)); rubble_top(m, I1, 1.15); m.ball(.8, 0, 0, 1.08, SNOW, sz=.25)
@K
def wl0(m): ice_low(m)
@K
def wl1(m): rocks(m, I2, 1.2, 4, .5, .6, I1); m.ball(.7, .1, .1, 1.0, SNOW, sz=.35)
@K
def pt(m): four(m, lambda i: m.bricks(1.8, 2.9, I1, 5, 1.6, y=-.9, mortar=0x2a4468, bev=.06, d=.3)); rubble_top(m, I1, 3.05); icicles(m, 2.8); m.ball(.9, 0, 0, 3.0, SNOW, sz=.3)
@K
def pl(m): ice_low(m)
@K
def col(m): m.box(1.5, 1.5, .35, 0, 0, 0, I2, .08); m.lathe([(.6, .3), (.48, .5), (.44, 2.3), (.65, 2.6)], 0, 0, 0, I1, 8); m.box(1.5, 1.5, .3, 0, 0, 2.6, I2, .08); m.ball(.7, 0, 0, 2.9, SNOW, sz=.3); [m.lathe([(.005, -.5), (.08, 0)], cos(i * 1.05) * .66, sin(i * 1.05) * .66, 2.62, 0xc8f0ff, 5) for i in range(6)]
@K
def bank(m): [m.rock(.44, (i - 1) * .68, .15, -.16, SNOW if i % 2 else 0xb8dcf4, sz=.7, sub=1) for i in range(3)]
@K
def bridge(m): stone_bridge(m, 0xb8dcf4, SNOW)
@K
def crystals(m):
    for i in range(7): a = i * .9; q = .12 * i; m.crystal(cos(a) * q, sin(a) * q, 0, 2.0 - i * .2, .24 - i * .015, ICEG if i % 2 else 0x5ac0f0, rx=-sin(a) * .35, ry=cos(a) * .35, glow=True)
    m.ball(.7, 0, 0, .02, SNOW, sz=.25)
@K
def pine(m):
    m.cyl(.14, .1, .6, 0, 0, 0, WD2, 7)
    for i in range(4): r = .95 - i * .2; m.lathe([(r, 0), (r * .9, .08), (.08, .75)], 0, 0, .4 + i * .42, 0x3a7a6a, 9, jit=.05); m.lathe([(r * .75, .22), (r * .6, .34), (.06, .8)], 0, 0, .41 + i * .42, SNOW, 9, jit=.05)
@K
def snowman(m):
    m.ball(.55, 0, 0, .45, SNOW); m.ball(.4, 0, 0, 1.15, SNOW); m.ball(.29, 0, 0, 1.7, SNOW); m.cyl(.07, .01, .38, 0, -.44, 1.68 - .19, 0xff8a2a, 6, rx=pi / 2)
    for q in (-1, 1): m.ball(.045, q * .1, -.26, 1.8, 0x181420, sub=1, vary=0); m.tube([(q * .35, 0, 1.25), (q * .75, -.1, 1.5), (q * .9, -.12, 1.75)], .03, WD2, 4)
    for z in (1.0, 1.18, 1.36): m.ball(.04, 0, -.4, z, 0x181420, sub=1, vary=0)
    m.cyl(.32, .32, .05, 0, 0, 1.92, 0x2a2434, 10); m.cyl(.21, .21, .34, 0, 0, 1.95, 0x2a2434, 10); m.ring(.3, .07, 0, 0, 1.45, 0xd83a4a, 10, 5); m.box(.14, .08, .5, .18, -.32, .98, 0xd83a4a, .02)
@K
def iceblock(m): # a very surprised goblin on ice
    m.box(1.2, 1.1, 1.6, 0, 0, 0, 0x8adcff, .12, jit=.04, glow=True); d = 0x3a7a5a
    m.ball(.34, 0, -.5, 1.05, d, sy=.25); [m.ball(.12, q * .14, -.58, 1.12, 0xffffff, sy=.3, sub=1) for q in (-1, 1)]; [m.ball(.05, q * .14, -.62, 1.12, 0x101018, sy=.3, sub=1, vary=0) for q in (-1, 1)]; m.ball(.1, 0, -.58, .87, 0x101018, sy=.3, sub=1, vary=0); [m.tube([(q * .3, -.5, 1.1), (q * .55, -.5, 1.25)], [.1, .01], d, 5) for q in (-1, 1)]; m.box(.4, .1, .45, 0, -.5, .25, 0x7a4a2a, .08); m.ball(.75, 0, 0, 1.58, SNOW, sz=.2)
@K
def sled(m):
    for q in (-1, 1): m.tube([(q * .4, .8, .08), (q * .4, -.7, .08), (q * .4, -1.0, .3), (q * .4, -.9, .5)], .05, 0xd83a4a, 5); [m.box(.06, .06, .3, q * .4, y, .08, WD, .01) for y in (-.5, .1, .6)]
    for x in (-.33, 0, .33): m.box(.28, 1.6, .07, x, 0, .36, WD, .02)
    m.box(.7, .6, .4, 0, .3, .43, 0x4a9a6a, .04); m.box(.12, .64, .43, 0, .3, .43, 0xffd050, .01); m.box(.5, .4, .3, 0, -.35, .43, 0xd83a4a, .04); m.box(.1, .43, .33, 0, -.35, .43, 0xf0f0f0, .01)
@K
def drift(m): m.ball(1, 0, 0, -.05, SNOW, sz=.38, sy=.7); m.ball(.6, .7, .2, -.05, SNOW, sz=.4)
@K
def brazier(m): m.lathe([(.35, 0), (.3, .1), (.1, .2), (.1, .7), (.45, .95), (.5, 1.05), (.4, 1.05)], 0, 0, 0, 0x4a5468, 8); fire(m, 0, 0, .95, 1.1)
@K
def icefloor(m): m.ground = False; m.lathe([(3.0, 0), (2.9, .03)], 0, 0, 0, 0xa8dcf8, 11); m.lathe([(2.4, 0), (2.3, .06)], .1, 0, 0, 0x7ac4ec, 9); [m.tube([(m.r.uniform(-2, 2), m.r.uniform(-2, 2), .05), (m.r.uniform(-2, 2), m.r.uniform(-2, 2), .05)], .015, SNOW, 3) for i in range(7)]
@K
def snowlumps(m): [m.ball(m.r.uniform(.12, .28), m.r.uniform(-.6, .6), m.r.uniform(-.6, .6), 0, SNOW, sz=.6, sub=1) for i in range(5)]
@K
def boss(m): # ice throne
    m.box(4.8, 2.8, .35, 0, 0, 0, I2, .1); m.box(3.8, 2.2, .35, 0, .1, .35, I1, .1); m.box(1.9, 1.3, .8, 0, .3, .7, 0xa8d4ee, .1); m.box(1.9, .5, 2.4, 0, .9, .7, 0xa8d4ee, .12)
    for i in range(11): a = (i - 5) / 5; m.crystal(a * 1.5, .95, 1.5 - abs(a) * .5, 3.0 - abs(a) * 1.7, .26, ICEG if i % 2 else 0x5ac0f0, ry=a * .55, glow=True)
    for q in (-1, 1): m.box(.4, 1.2, .3, q * .95, .1, 1.5, I1, .06); m.crystal(q * 2, -.8, .3, 1.6, .28, ICEG, ry=q * .2, glow=True); m.crystal(q * 1.7, -1.1, .3, .9, .18, 0x5ac0f0, ry=q * .3, glow=True)
    m.ball(.8, 0, .1, 1.5, SNOW, sz=.15)

# ============ HELL: infernal forge, basalt, brass, molten seams ============
B1, B2, LAVA, LAV2, BRASS = 0x6a5262, 0x483848, 0xff6a14, 0xffc83c, 0xc88a3a
K = kit('hell', None)
def seams(m, h=2.9, n=3):
    for i in range(n):
        x = m.r.uniform(-.8, .8); P = [(x, -1.13, h)]
        while P[-1][2] > .3: P.append((max(-.95, min(.95, P[-1][0] + m.r.uniform(-.3, .3))), -1.13, P[-1][2] - m.r.uniform(.25, .5)))
        m.tube(P, .035, LAVA, 4, glow=True, vary=0)
def hellcap(m, h=3): m.box(2, .5, .22, 0, -.88, h - .22, BRASS, .05); [m.cyl(.13, .01, .5, x, -.9, h, B2, 4) for x in (-.66, 0, .66)]; m.box(2, 1.7, .2, 0, .2, h - .3, 0x241820, .03, cull='bd')
@K
def wt0(m): m.bricks(2, 2.85, B1, 5, 2, mortar=0xc83a08, bev=.05); hellcap(m)
@K
def wt1(m): # lava-spewing face
    m.bricks(2, 2.85, B1, 5, 2, mortar=0x2a1820); hellcap(m); face(m, 0x7a5a6a, 0x200c10, LAV2, .95, True, -.95, .75); m.lathe([(.12, 0), (.16, .5), (.2, 1.05)], 0, -1.42, 0, LAVA, 7, glow=True); m.lathe([(.5, 0), (.42, .07)], 0, -1.42, 0, LAV2, 10, glow=True)
@K
def wt2(m): # furnace
    m.bricks(2, 2.85, B1, 5, 2, hole=lambda x, z, w: abs(x) - w < .5 and z < 1.7, mortar=0x2a1820); hellcap(m); m.box(1.3, .3, 1.5, 0, -.7, .1, LAVA, 0, glow=True); m.box(.8, .3, .7, 0, -.76, .1, LAV2, .1, glow=True)
    for x in (-.5, -.25, 0, .25, .5): m.cyl(.05, .05, 1.6, x, -1.08, 0, 0x3a3038, 6)
    for i in range(7): a = pi * (i + .5) / 7; m.box(.3, .4, .3, cos(a) * .78, -1.05, 1.5 + sin(a) * .42, BRASS, .05, ry=pi / 2 - a)
@K
def wt3(m): m.bricks(2, 2.85, B1, 5, 2, mortar=0x2a1820); hellcap(m); m.banner(1, 1.9, 0, -1.22, 2.6, 0xa81c1c, BRASS, lambda x, y, z: (m.ring(.26, .04, x, y, z, BRASS, 12, 4, rx=pi / 2), m.cyl(.2, .01, .4, x, y, z - .2, BRASS, 3)))
@K
def wt4(m): m.bricks(2, 2.85, B1, 5, 2, mortar=0x2a1820); hellcap(m); seams(m); [m.chain(x, -1.2, 2.7, .9 + abs(x), 0x5a5058, .08) for x in (-.5, .5)]
def hell_low(m, v): four(m, lambda i: m.bricks(2, 1, B1, 2, 2, mortar=0xc83a08 if v else 0x2a1820, bev=.05)); rubble_top(m, B2, 1.15, 3); [m.cyl(.12, .01, .5, x, y, 1.0, B2, 4) for x, y in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7))]
@K
def wl0(m): hell_low(m, 0)
@K
def wl1(m): hell_low(m, 1)
@K
def pt(m): four(m, lambda i: (m.bricks(1.7, 2.9, B1, 5, 1.6, y=-.85, mortar=0xc83a08, bev=.05), m.cyl(.16, .01, .9, .8, -.8, 2.9, 0xe0d0b0, 5, rx=.3, ry=.3))); m.box(1.9, 1.9, .25, 0, 0, 2.85, BRASS, .06); fire(m, 0, 0, 3.0, 1.1)
@K
def pl(m): hell_low(m, 0)
@K
def col(m): m.box(1.5, 1.5, .3, 0, 0, 0, B2, .08); m.lathe([(.55, .3), (.42, .6), (.4, 2.2), (.65, 2.6)], 0, 0, 0, B1, 8); [m.ring(.44, .06, 0, 0, z, BRASS, 10, 5) for z in (.7, 1.45, 2.15)]; m.lathe([(.5, 0), (.75, .3), (.65, .3), (.5, .15)], 0, 0, 2.6, BRASS, 8); fire(m, 0, 0, 2.7, 1.3)
@K
def bank(m): [m.box(.66, .55, .6, (i - 1) * .667, .12, -.5, B2 if i % 2 else B1, .08, jit=.03, vary=.14) for i in range(3)]; m.box(2, .05, .1, 0, -.12, -.44, LAVA, 0, glow=True)
@K
def bridge(m): [m.box(.09, 2, .1, -.9 + i * .3, 0, -.1, 0x5a4a54, .02) for i in range(7)]; [m.box(2, .16, .2, 0, y, -.14, BRASS, .03) for y in (-.92, 0, .92)]
@K
def brazier(m): m.lathe([(.4, 0), (.34, .1), (.12, .22), (.1, .8), (.5, 1.05), (.56, 1.2), (.45, 1.2)], 0, 0, 0, BRASS, 8); fire(m, 0, 0, 1.1, 1.4); [m.skull(cos(a) * .5, sin(a) * .5, 1.0, .11, rz=a + pi / 2) for a in (0, 2.1, 4.2)]
@K
def spikes(m): [m.lathe([(.22, 0), (.12, .5 * h), (.01, h)], cos(i * 1.3) * .17 * i, sin(i * 1.3) * .17 * i, 0, B2 if i % 2 else B1, 5, rx=-sin(i * 1.3) * .3, ry=cos(i * 1.3) * .3) for i, h in enumerate((1.7, 1.2, 1.1, .9, .7, .6))]; m.lathe([(.3, 0), (.2, .05)], 0, 0, 0, LAVA, 7, glow=True)
@K
def anvil(m):
    m.cyl(.45, .4, .5, 0, 0, 0, WD2, 9); i = 0x6a6472; m.box(.5, .4, .15, 0, 0, .5, i, .03); m.box(.3, .28, .15, 0, 0, .64, i, .03); m.box(1, .42, .22, .05, 0, .78, i, .04); m.lathe([(.18, 0), (.02, .5)], -.4, 0, .9, i, 7, ry=-pi / 2)
    m.box(.7, .12, .05, .1, 0, 1.0, LAV2, .02, glow=True); m.box(.24, .16, .16, .55, -.5, .0, i, .03); m.tube([(.55, -.5, .08), (.75, -.9, .08)], .03, WD, 5)
@K
def cage(m): # occupied
    m.lathe([(.7, 0), (.7, .1)], 0, 0, .1, 0x4a4048, 10); [m.tube([(cos(a) * .65, sin(a) * .65, .1), (cos(a) * .65, sin(a) * .65, 1.5), (0, 0, 2.1)], .035, 0x5a5058, 5) for a in [i * .628 for i in range(10)]]; m.ring(.66, .04, 0, 0, .8, 0x5a5058, 14, 4); m.ring(.12, .03, 0, 0, 2.2, 0x5a5058, 8, 4, rx=pi / 2)
    m.skull(0, -.1, .75, .22); [m.tube([(q * .1, 0, .2), (q * .25, -.2, .45), (q * .2, -.35, .2)], .05, BONE, 5) for q in (-1, 1)]; m.tube([(0, .05, .2), (0, .05, .6)], .06, BONE, 5)
@K
def pikes(m): [(m.tube([(x, y, 0), (x + dx, y, h)], .05, WD2, 5), m.skull(x + dx, y - .02, h + .05, .22, rz=dx * 3)) for x, y, h, dx in ((-.5, 0, 1.5, -.1), (0, .2, 2.0, .05), (.5, -.1, 1.3, .12))]
@K
def coalpile(m): [m.rock(m.r.uniform(.15, .32), cos(i * 2.4) * .16 * math.sqrt(i) * 1.3, sin(i * 2.4) * .16 * math.sqrt(i) * 1.3, max(.05, .5 - .13 * math.sqrt(i) * 1.1), LAVA if i % 5 == 0 else 0x2c2430, sub=1, glow=i % 5 == 0) for i in range(18)]
@K
def crucible(m): m.box(2, .3, .3, 0, 0, 0, B2, .05); [m.box(.25, .25, 1.7, q * .95, 0, 0, BRASS, .05) for q in (-1, 1)]; m.lathe([(.35, .5), (.6, .75), (.7, 1.35), (.78, 1.42), (.62, 1.42), (.6, 1.3)], 0, 0, 0, 0x5a4a54, 12); m.cyl(.62, .62, .04, 0, 0, 1.3, LAV2, 12, glow=True); m.tube([(-.95, 0, 1.3), (.95, 0, 1.3)], .07, 0x5a5058, 6); m.tube([(0, -.68, 1.38), (0, -.85, 1.1), (0, -.88, 0)], [.1, .07, .09], LAVA, 5, glow=True)
@K
def pentacle(m):
    m.ground = False; m.ring(2.7, .07, 0, 0, .02, LAVA, 32, 4, glow=True); m.ring(2.3, .04, 0, 0, .02, LAVA, 32, 4, glow=True); Q = [(cos(pi / 2 + i * 4 * pi / 5) * 2.3, sin(pi / 2 + i * 4 * pi / 5) * 2.3) for i in range(6)]; [m.tube([(a[0], a[1], .02), (b[0], b[1], .02)], .045, LAV2, 4, glow=True) for a, b in zip(Q, Q[1:])]
@K
def cinders(m): [m.rock(m.r.uniform(.07, .17), m.r.uniform(-.7, .7), m.r.uniform(-.7, .7), .04, B2, sub=1) for i in range(6)]; m.rock(.1, .1, .1, .05, LAVA, sub=1, glow=True)
@K
def boss(m): # the forge mouth
    m.box(5.2, 2.8, .35, 0, 0, 0, B2, .1); m.box(4.2, 2.1, .3, 0, .2, .35, B1, .1); face(m, 0x8a4a4a, LAVA, LAV2, 2.0, False, .2, .3); m.ball(.75, 0, -.52, 1.15, LAV2, sy=.4, sz=.6, glow=True)
    for q in (-1, 1): m.tube([(q * 1.2, .2, 3.6), (q * 2.1, .1, 4.0), (q * 2.6, -.2, 4.8), (q * 2.2, -.4, 5.3)], [.42, .34, .2, .02], 0xe8d8b8, 8); m.lathe([(.4, 0), (.15, .3), (.15, 1), (.55, 1.4), (.6, 1.5)], q * 2.1, -.8, .3, BRASS, 8); fire(m, q * 2.1, -.8, 1.7, 1.7); m.chain(q * 1.5, -.7, 2.6, .9, 0x5a5058, .12)

# ============ STORM: brass and riveted navy, tubes, dials, arcs ============
N1, N2, CU, CY, YE = 0x5c7098, 0x3e4c70, 0xd08848, 0x60e8ff, 0xffe070
K = kit('storm', None)
def rivets(m, w, z, y, n=5, col=CU): [m.ball(.05, -w / 2 + w * (i + .5) / n, y, z, col, sub=1) for i in range(n)]
def panel(m, h=2.85, hole=False):
    m.box(2, .3, h, 0, -.72, 0, N2, 0, cull='bd')
    for i in range(2):
        for j in range(2 if h > 2 else 1):
            if hole and j == 1: continue
            m.box(.94, .2, (h / 2 if h > 2 else h) - .08, (i - .5) * .98, -.92, .04 + j * h / 2, N1, .05, cull='b')
    m.box(2, .3, .16, 0, -.98, 0, CU, .04); m.box(2, .3, .14, 0, -.95, h / 2 - .07, CU, .03) if h > 2 else None; rivets(m, 1.9, h / 2 if h > 2 else .1, -1.12)
def scap(m, h=3): m.box(2.0, .5, .2, 0, -.86, h - .2, CU, .05); m.box(2, 1.7, .2, 0, .2, h - .25, 0x2a3450, .03, cull='bd'); m.box(1.4, .5, .12, 0, .2, h - .06, N1, .04)
def dial(m, x, y, z, r, a=.7): m.cyl(r, r, .1, x, y, z - .05, CU, 14, rx=pi / 2); m.cyl(r * .82, r * .82, .12, x, y, z - .06, 0xfff4d8, 14, rx=pi / 2); m.box(.03, .02, r * .7, x + sin(a) * r * .3, y - .07, z + cos(a) * r * .3 - r * .35, 0xd83030, 0, ry=a)
def coil(m, x, y, z, s=1):
    with m.at(x, y, z, 0, s): m.lathe([(.34, 0), (.3, .15), (.14, .2), (.14, 1.3)], 0, 0, 0, N2, 10); [m.ring(.2, .045, 0, 0, .3 + i * .12, CU, 12, 5) for i in range(8)]; m.ring(.26, .1, 0, 0, 1.42, 0xa8b0c8, 14, 7); m.ball(.17, 0, 0, 1.62, CY, glow=True)
def gear(m, R, th, col, x=0, y=0, z=0, rx=0, rz=0, n=10):
    with m.at(x, y, z, rz, 1, rx): m.lathe([(R, -th / 2), (R, th / 2)], 0, 0, 0, col, n * 2); [m.box(R * .3, R * .24, th * .9, cos(i / n * 6.283) * R * 1.1, sin(i / n * 6.283) * R * 1.1, -th * .45, col, .02, rz=i / n * 6.283) for i in range(n)]; m.cyl(R * .3, R * .3, th * 1.5, 0, 0, -th * .75, N2, 8); [m.ball(R * .1, cos(i * 1.57 + .8) * R * .62, sin(i * 1.57 + .8) * R * .62, th / 2, N2, sub=1) for i in range(4)]
@K
def wt0(m): panel(m); scap(m)
@K
def wt1(m): # pipes and gauges
    panel(m); scap(m); [m.tube([(x, -1.16, 0), (x, -1.16, 1.6), (x + .25, -1.16, 1.9), (x + .25, -1.16, 2.8)], .1, CU, 8) for x in (-.75, -.45)]; [m.ring(.12, .04, -.75, -1.16, z, 0xa8b0c8, 8, 4) for z in (.4, 1.2)]; dial(m, .5, -1.08, 1.0, .3); dial(m, .5, -1.08, 2.1, .24, -1)
@K
def wt2(m): # gears in the wall
    panel(m, hole=True); scap(m); m.box(1.9, .1, 1.35, 0, -.88, 1.45, 0x1c2438, 0); gear(m, .48, .14, CU, -.4, -1.05, 2.1, pi / 2); gear(m, .34, .14, 0xa8b0c8, .5, -1.05, 1.86, pi / 2, .2, 8); gear(m, .2, .12, YE, .42, -1.0, 2.5, pi / 2, 0, 7)
@K
def wt3(m): # arc window
    panel(m, hole=True); scap(m); m.box(1.5, .1, 1.05, 0, -.9, 1.6, 0x1c3c68, .05); m.tube([(-.65, -1.0, 2.1), (-.3, -1.0, 2.35), (-.05, -1.0, 1.95), (.3, -1.0, 2.3), (.65, -1.0, 2.0)], .045, CY, 4, glow=True, vary=0); [m.ball(.12, q * .68, -1.0, 2.1, YE, glow=True, sub=1) for q in (-1, 1)]; [m.tube([a, b], .06, CU, 6) for a, b in (((-.8, -1.05, 1.55), (.8, -1.05, 1.55)), ((-.8, -1.05, 2.7), (.8, -1.05, 2.7)), ((-.8, -1.05, 1.55), (-.8, -1.05, 2.7)), ((.8, -1.05, 1.55), (.8, -1.05, 2.7)))]
@K
def wt4(m): panel(m); scap(m); [m.box(.1, .06, 2.4, x, -1.06, .3, CY, .02, glow=True) for x in (-.5, .5)]; m.box(.6, .16, .6, 0, -1.08, 1.7, N2, .05); m.box(.42, .06, .3, 0, -1.16, 1.88, YE, .02, glow=True)
def st_low(m, v): four(m, lambda i: panel(m, 1.0)); m.box(2, 2, .15, 0, 0, 1.0, CU if v else N1, .05, cull='d'); m.box(1.5, 1.5, .12, 0, 0, 1.12, N2, .05, cull='d'); (gear(m, .5, .12, 0xa8b0c8, 0, 0, 1.3) if v else [m.ball(.06, x, y, 1.16, CU, sub=1) for x in (-.85, .85) for y in (-.85, .85)])
@K
def wl0(m): st_low(m, 0)
@K
def wl1(m): st_low(m, 1)
@K
def pt(m): m.box(1.8, 1.8, 2.8, 0, 0, 0, N1, .15); [m.box(1.95, 1.95, .16, 0, 0, z, CU, .05) for z in (0, 1.35, 2.75)]; coil(m, 0, 0, 2.9, .8)
@K
def pl(m): st_low(m, 0)
@K
def col(m): m.cyl(.8, .7, .3, 0, 0, 0, N2, 10, .05); m.lathe([(.45, .3), (.45, 2.5), (.75, 2.75), (.75, 2.95)], 0, 0, 0, N1, 12); [m.ring(.48, .06, 0, 0, z, CU, 14, 5) for z in (.4, .9, 2.0, 2.5)]; m.cyl(.47, .47, .8, 0, 0, 1.05, CY, 12, glow=True); [m.box(.08, .08, .85, cos(a) * .48, sin(a) * .48, 1.03, CU, .01) for a in [i * 1.047 for i in range(6)]]
@K
def bank(m): m.box(2, .45, .5, 0, .1, -.45, N1, .06); m.box(2, .14, .12, 0, -.1, -.02, CU, .03); rivets(m, 1.9, .07, .2, 4)
@K
def bridge(m): m.box(1.96, 1.7, .08, 0, 0, -.1, N2, .02); [m.box(.07, 1.7, .05, -.88 + i * .22, 0, -.05, N1, .01) for i in range(9)]; [m.box(2, .14, .16, 0, q * .9, -.1, CU, .03) for q in (-1, 1)]
@K
def tesla(m): m.box(1.1, 1.1, .2, 0, 0, 0, CU, .05); coil(m, 0, 0, .2, 1.25)
@K
def boiler(m):
    m.box(1.7, 1.3, .2, 0, 0, 0, N2, .04); m.lathe([(.6, 0), (.65, .1), (.65, 1.4), (.45, 1.75), (.05, 1.9)], 0, 0, .2, CU, 14, smooth=False); [m.ring(.66, .04, 0, 0, z, N2, 16, 4) for z in (.45, 1.0, 1.55)]; m.box(.5, .2, .4, 0, -.62, .4, N2, .05); m.box(.36, .1, .26, 0, -.72, .47, 0xff8a28, .03, glow=True); dial(m, 0, -.66, 1.25, .2); m.tube([(.5, 0, 1.6), (.85, 0, 1.9), (.95, 0, 1.4), (.95, 0, 0)], .1, 0xa8b0c8, 8); m.lathe([(.14, 0), (.12, .5), (.2, .55)], -.25, .2, 1.9, N2, 8)
@K
def gears(m): gear(m, .7, .18, CU, 0, 0, .1); gear(m, .42, .16, 0xa8b0c8, .5, -.3, .28, .15); gear(m, .5, .16, YE, -.35, .45, .55, 1.2, .3)
@K
def console(m): m.box(1.6, .7, .75, 0, 0, 0, N1, .06); m.box(1.6, .5, .1, 0, -.12, .78, CU, .03, rx=.4); m.box(1.5, .2, .8, 0, .3, .75, N2, .05); m.box(.7, .08, .45, -.3, .18, .95, CY, .03, glow=True); dial(m, .45, .17, 1.15, .2); [m.ball(.06, -.55 + i * .22, -.24, .86 - .0, (0xff4040, YE, 0x50f080)[i % 3], glow=True, sub=1) for i in range(5)]; m.tube([(.55, -.2, .85), (.6, -.35, 1.2)], .03, N2, 5); m.ball(.08, .6, -.35, 1.22, 0xff4040, sub=1)
@K
def crates(m): crate(m, -.4, .1, 0, 1, 0x8a7a60, .1); crate(m, .5, .1, 0, .8, 0x8a7a60, -.3); m.box(.7, .5, .3, -.3, .1, .82, N1, .05); [m.box(.2, .1, .1, -.5 + i * .2, -.12, 1.08, CY, .02, glow=True) for i in range(3)]
@K
def lamp(m): m.lathe([(.25, 0), (.2, .1), (.05, .15), (.05, 1.7)], 0, 0, 0, CU, 8); m.ball(.24, 0, 0, 1.95, YE, glow=True); m.ring(.26, .03, 0, 0, 1.95, CU, 12, 4); m.ring(.26, .03, 0, 0, 1.95, CU, 12, 4, rx=pi / 2)
@K
def clock(m): m.cyl(.95, .95, .2, 0, 0, 0, CU, 20, rx=.0); m.cyl(.82, .82, .04, 0, 0, .19, 0xfff4d8, 20); [m.box(.06, .16, .03, sin(i * .5236) * .68, cos(i * .5236) * .68, .22, N2, 0, rz=-i * .5236) for i in range(12)]; m.box(.07, .55, .04, .12, .2, .23, N2, .01, rz=-.6); m.box(.05, .7, .04, -.3, .05, .24, 0xd83030, .01, rz=1.4); gear(m, .3, .12, 0xa8b0c8, 1.0, -.6, .08)
@K
def floorplate(m): m.ground = False; m.lathe([(2.8, 0), (2.7, .04)], 0, 0, 0, N2, 24); [m.ring(r, .05, 0, 0, .04, CU, 28, 4) for r in (2.7, 1.9)]; m.ring(1.5, .06, 0, 0, .03, CY, 28, 4, glow=True); [m.box(.08, 1.0, .05, cos(a) * 2.3, sin(a) * 2.3, .02, CY, 0, rz=a + pi / 2, glow=True) for a in [i * .785 for i in range(8)]]; gear(m, .9, .06, CU, 0, 0, .03, 0, 0, 12)
@K
def bolts(m): [m.cyl(.09, .09, .08, m.r.uniform(-.6, .6), m.r.uniform(-.6, .6), 0, 0xa8b0c8 if i % 2 else CU, 6) for i in range(5)]
@K
def boss(m): # the orrery engine
    m.cyl(2.5, 2.3, .4, 0, 0, 0, N2, 16, .06); m.cyl(1.9, 1.8, .3, 0, 0, .4, N1, 16, .06); m.lathe([(.7, 0), (.4, .4), (.35, 1.2), (.6, 1.5)], 0, 0, .7, CU, 12); m.ball(.75, 0, 0, 2.85, CY, sub=3, glow=True); [m.ring(R, .07, 0, 0, 2.85, c, 30, 6, rx=a, ry=b) for R, a, b, c in ((1.15, .4, .2, CU), (1.5, 1.2, .4, YE), (1.85, .15, -.5, 0xa8b0c8))]
    [m.ball(.22, x, y, z, c) for x, y, z, c in ((1.5, -.6, 2.5, 0xff8060), (-1.6, .5, 3.3, 0x80e080), (.3, -1.6, 3.2, 0xe080ff))]; [coil(m, cos(a) * 2.1, sin(a) * 1.9, .35, .8) for a in (.5, 2.64, 3.9, 5.5)]

# ============ SWAMP: mossy bog, purple toadstools, drowned wood ============
M1, M2, BARK, TOAD, LIME = 0x6e7a4a, 0x525c3a, 0x6a5240, 0xb858d0, 0xc8ff50
K = kit('swamp', (0x7aa83c, -0.05, 1))
def vines(m, z=2.6, n=5):
    for i in range(n):
        x = m.r.uniform(-.85, .85); L = m.r.uniform(.8, 2); m.tube([(x, -.85, z), (x + .08, -1.1, z - L * .4), (x - .05, -1.12, z - L)], [.05, .04, .02], 0x4a7a30, 4)
        for k in range(5): m.ball(.1, x + m.r.uniform(-.1, .1), -1.13, z - L * k / 5, 0x6ab040, sub=1, sy=.4)
def roots(m, h, n=5):
    for i in range(n): x = -.9 + 1.8 * i / (n - 1); m.tube([(x * .5, -.4, h * .95), (x * .8, -.95, h * .6), (x, -1.1, h * .25), (x * 1.15, -1.35, -.05)], [.2, .17, .13, .09], BARK, 6, disp=.04)
@K
def wt0(m): rocks(m, M1, 2.8, 4, .5, .85, M2); vines(m)
@K
def wt1(m): rocks(m, M2, 2.9, 3, .4, .8, M1); roots(m, 2.8)
@K
def wt2(m): rocks(m, M1, 2.9, 3, .45, .85, M2); [m.lathe([(.05, -.14), (.5, -.04), (.46, .08), (.08, .16)], x, -.98, z, c, 10, smooth=True, glow=c == LIME) for x, z, c in ((-.5, .7, TOAD), (.4, 1.2, LIME), (-.3, 1.75, TOAD), (.55, 2.2, TOAD))]
@K
def wt3(m): # mossy face
    rocks(m, M1, 2.9, 3, .4, .8, M2); face(m, 0x7a8458, 0x1c2010, LIME, 1.05, False, -.75, .4); vines(m, 2.7, 4)
def trunk(m):
    m.lathe([(1.15, 0), (.95, .3), (.8, 1.2), (.85, 2.2), (1.0, 2.9), (.7, 2.95), (.55, 2.4)], 0, 0, 0, BARK, 11, jit=.06, disp=.08); m.ball(.38, 0, -.75, 1.4, 0x1c140c, sz=1.35, sy=.45, sub=2, vary=0); [m.ball(.07, q * .13, -.95, 1.5, YE, glow=True, sub=1, vary=0) for q in (-1, 1)]; roots(m, .9)
@K
def wt4(m): trunk(m)
@K
def wl0(m): rocks(m, M1, 1.2, 4, .5, .6, M2)
@K
def wl1(m): rocks(m, M2, 1.1, 3, .5, .6, M1); m.tube([(-1, .1, .9), (0, -.2, 1.15), (1, .1, .95)], [.3, .33, .28], BARK, 8, disp=.05); m.mushroom(.2, -.2, .3, .22, TOAD, z=1.4); m.mushroom(-.3, -.1, .2, .15, TOAD, z=1.35)
@K
def pt(m): trunk(m)
@K
def pl(m): rocks(m, M2, 1.25, 4, .5, .6, M1)
@K
def col(m): # living tree
    m.lathe([(.8, 0), (.5, .35), (.38, 1.2), (.42, 2.2)], 0, 0, 0, BARK, 9, jit=.05, disp=.06); [m.tube([(cos(a) * .3, sin(a) * .3, .3), (cos(a) * .8, sin(a) * .8, .1), (cos(a) * 1.15, sin(a) * 1.15, -.05)], [.2, .13, .04], BARK, 6) for a in [i * 1.257 for i in range(5)]]; [m.rock(.62, cos(i * 1.4) * .5, sin(i * 1.4) * .5, 2.5 + .2 * (i % 2), 0x5a9038 if i % 2 else 0x76b048, sub=2) for i in range(5)]
@K
def bank(m): [m.rock(.42, (i - 1) * .68, .15, -.2, M2 if i % 2 else M1, sz=.7, sub=1) for i in range(3)]; [m.tube([(x, 0, -.2), (x + .05, -.1, .5)], [.03, .01], 0x7ab040, 4) for x in (-.6, -.5, .4)]
@K
def bridge(m): plank_bridge(m, 0x8a7050)
@K
def deadtree(m):
    m.tube([(0, 0, 0), (.1, 0, .9), (-.1, .05, 1.8), (.1, .1, 2.5)], [.36, .25, .18, .08], BARK, 8, disp=.05); [m.tube(p, [.12, .08, .02], BARK, 5) for p in ([(.05, 0, 1.1), (.6, -.1, 1.6), (.9, -.2, 2.2)], [(-.05, 0, 1.6), (-.6, .1, 2.0), (-.95, 0, 2.5)], [(0, 0, 2.0), (.35, .1, 2.5), (.3, .2, 3.0)])]; [m.tube([(0, 0, .2), (cos(a) * .55, sin(a) * .55, .06), (cos(a) * .9, sin(a) * .9, -.05)], [.17, .1, .03], BARK, 6) for a in (0, 1.3, 2.5, 3.7, 5)]; m.tube([(-.6, .1, 2.0), (-.6, .1, 1.3)], .015, 0xc8b890, 3); m.cyl(.1, .1, .2, -.6, .1, 1.1, LIME, 6, glow=True)
@K
def toadstools(m): [m.mushroom(x, y, h, r, c, 0xf0ffd0, glow=False) for x, y, h, r, c in ((0, 0, 1.35, .75, TOAD), (.7, -.3, .75, .4, 0xe070a0), (-.6, -.35, .85, .42, TOAD), (.1, -.7, .35, .2, 0xe070a0))]
@K
def glowshroom(m): [m.mushroom(cos(i * 1.2) * .13 * i, sin(i * 1.2) * .13 * i, m.r.uniform(.25, .8), m.r.uniform(.14, .28), LIME, None, 0xd8e0b0, glow=True) for i in range(6)]
@K
def reeds(m): [(lambda x, y, h, l: (m.tube([(x, y, 0), (x + l * .4, y, h * .5), (x + l, y, h)], [.03, .025, .01], 0x8ab84a if i % 2 else 0x6a9a3a, 4), m.cyl(.06, .06, .26, x + l * .85, y, h * .86, 0x7a4a28, 6) if i % 3 == 0 else None))(m.r.uniform(-.5, .5), m.r.uniform(-.4, .4), m.r.uniform(.8, 1.7), m.r.uniform(-.2, .2)) for i in range(14)]
@K
def log(m): m.tube([(-1.2, .1, .3), (0, 0, .34), (1.2, -.1, .3)], [.32, .34, .3], BARK, 9, disp=.05); [m.cyl(.2, .2, .04, q * 1.21, -q * .1, .28, 0xc8a070, 9, ry=pi / 2) for q in (-1, 1)]; m.mushroom(-.4, -.15, .25, .2, TOAD, z=.6); m.mushroom(.3, -.2, .18, .14, LIME, None, z=.6, glow=True)
@K
def frog(m): # enormous stone frog
    c = 0x7a9458; m.box(1.5, 1.3, .3, 0, 0, 0, M2, .08); m.ball(.62, 0, .1, .85, c, sy=1.05, sz=.95); m.ball(.5, 0, -.35, 1.1, c, sx=1.2, sz=.75); m.box(.95, .1, .04, 0, -.78, 1.0, 0x2a3018, 0); [(m.ball(.2, q * .33, -.35, 1.48, c), m.ball(.13, q * .33, -.5, 1.5, LIME, sub=1, glow=True), m.ball(.36, q * .55, .1, .55, c, sy=1.2), m.ball(.17, q * .45, -.6, .38, c, sy=1.5, sz=.6)) for q in (-1, 1)]; m.lathe([(.16, 0), (.2, .16), (.12, .1)], 0, -.1, 1.55, GOLD, 6)
@K
def witchpot(m): m.lathe([(.2, .15), (.62, .35), (.72, .8), (.55, 1.1), (.68, 1.2), (.52, 1.2)], 0, 0, 0, 0x3a3a48, 12); m.cyl(.54, .54, .04, 0, 0, 1.08, TOAD, 12, glow=True); [m.ball(r, x, y, 1.14, 0xe090ff, sub=1, glow=True) for x, y, r in ((.2, .1, .13), (-.2, -.1, .09), (.05, -.28, .07))]; [m.cyl(.07, .05, .25, cos(a) * .4, sin(a) * .4, 0, 0x3a3a48, 6) for a in (0.5, 2.6, 4.7)]; m.tube([(-.1, .1, 1), (-.5, .3, 1.8)], .04, WD, 5); m.skull(.85, -.4, .15, .18)
@K
def lilies(m): m.ground = False; [m.lathe([(r, 0), (r * .92, .04)], x, y, 0, 0x5aa040, 9) for x, y, r in ((0, 0, .5), (.7, .3, .32), (-.55, .4, .26))]; [m.ball(.13, .1 + cos(a) * .12, sin(a) * .12, .12, 0xff90d0, sz=1.4, sx=.6, sub=1) for a in [i * 1.257 for i in range(5)]]; m.ball(.08, .1, 0, .16, YE, sub=1)
@K
def tufts(m): [m.tube([(x, y, 0), (x + m.r.uniform(-.12, .12), y - .05, m.r.uniform(.2, .5))], [.035, .005], 0x8ac048, 3) for x, y in [(m.r.uniform(-.5, .5), m.r.uniform(-.5, .5)) for i in range(12)]]
@K
def boss(m): # Grandfather Toad
    c = 0x7a8a4a; m.rock(2.2, 0, .3, .2, M2, sx=1.2, sz=.35, sub=3); m.ball(1.5, 0, .5, 1.7, c, sx=1.15, sub=3, disp=.05); m.ball(1.2, 0, -.4, 2.2, c, sx=1.3, sz=.8, sub=3); m.ball(1.0, 0, -.95, 1.6, 0xc8c890, sx=1.15, sz=.75, sub=3); m.box(2.3, .3, .08, 0, -1.3, 2.1, 0x20200c, .03)
    for q in (-1, 1): m.ball(.45, q * .75, -.5, 3.1, c); eye(m, q * .75, -.68, 3.15, .34, LIME); m.ball(.8, q * 1.5, .3, .9, c, sy=1.2); m.ball(.35, q * 1.1, -1.2, .5, c, sy=1.6, sz=.5); m.mushroom(q * 2.3, -.6, 1.1, .55, TOAD)
    [m.ball(m.r.uniform(.08, .18), cos(a) * 1.4, .4 + sin(a) * .9, 2.5 + m.r.random() * .4, 0x96a65c, sub=1) for a in [i * .5 for i in range(7)]]; m.lathe([(.5, 0), (.62, .5), (.5, .2)], 0, -.3, 3.05, GOLD, 7)

# ============ ABYSS: indigo ruin adrift, magenta and teal, watching eyes ============
V1, V2, MAG, TL, AU = 0x6e5ca8, 0x4a3c7c, 0xff50e0, 0x50ffe0, 0xe8b850
K = kit('abyss', None)
def runes(m, w, z, y=-1.14, n=5, col=TL): [m.box(m.r.choice((.06, .16)), .04, m.r.choice((.08, .22)), -w / 2 + w * (i + .5) / n, y, z + m.r.uniform(-.04, .04), col, 0, glow=True, vary=0) for i in range(n)]
def vcap(m, h=3): m.box(2, .5, .2, 0, -.86, h - .2, 0x8a78c8, .05); m.box(2, 1.7, .2, 0, .2, h - .3, 0x241a44, .03, cull='bd')
def tent(m, x, y, z, h, r=.2, col=0xa0409a, lean=.6, a=None):
    a = m.r.uniform(0, 6.28) if a is None else a; dx, dy = cos(a) * lean, sin(a) * lean; P = [(x, y, z), (x + dx * .5, y + dy * .5, z + h * .4), (x + dx * .2, y + dy * .2, z + h * .75), (x - dx * .4, y - dy * .4, z + h)]; m.tube(P, [r, r * .75, r * .45, .01], col, 8)
    for i in range(3): p = P[i]; q = P[i + 1]; m.ball(r * .3, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - r * .6, (p[2] + q[2]) / 2, 0xffa0e0, sub=1)
@K
def wt0(m): m.bricks(2, 2.85, V1, 5, 2, mortar=0x1c1238, alt=0x7a6ac0, bev=.05); vcap(m)
@K
def wt1(m): m.bricks(2, 2.85, V1, 5, 2, mortar=0x1c1238, hole=lambda x, z, w: abs(x) - w < .35 and .9 < z < 2.3); vcap(m); m.ball(.75, 0, -.72, 1.6, 0x2a1c50, sy=.4); eye(m, 0, -.85, 1.6, .48, MAG, V2); [m.box(.3, .3, .24, cos(a) * .82, -1.0, 1.6 + sin(a) * .82 - .12, AU, .04, ry=-a) for a in [i * .785 for i in range(8)]]
@K
def wt2(m): m.bricks(2, 2.85, V1, 5, 2, mortar=0x1c1238, bev=.05); vcap(m); [runes(m, 1.5, z, col=c) for z, c in ((.8, TL), (1.4, MAG), (2.0, TL))]
@K
def wt3(m): m.bricks(2, 2.85, V1, 5, 2, mortar=0x1c1238, hole=lambda x, z, w: m.r.random() < .3); vcap(m); [tent(m, x, -.9, z, 1.1, .15, a=a) for x, z, a in ((-.5, .6, 3.6), (.4, 1.3, 5.5), (.1, .3, 4.7))]
@K
def wt4(m): # shattered, floating
    m.bricks(2, 1.4, V1, 3, 2, mortar=0x1c1238, bev=.05); [m.box(m.r.uniform(.4, .8), .5, m.r.uniform(.3, .5), m.r.uniform(-.7, .7), -.6 + m.r.uniform(-.3, .3), 1.5 + i * .3, V1, .06, rx=m.r.uniform(-.4, .4), ry=m.r.uniform(-.5, .5), rz=m.r.uniform(-.5, .5)) for i in range(6)]; m.crystal(0, -.6, 1.5, 1.4, .2, MAG, glow=True)
def v_low(m, v): four(m, lambda i: m.bricks(2, 1, V1, 2, 2, mortar=0x1c1238, alt=0x7a6ac0, bev=.05)); rubble_top(m, V1, 1.15, 3, cap=0x8a78c8); (m.crystal(.3, -.3, 1.1, .8, .16, MAG, .2, .2, True), m.crystal(-.1, -.4, 1.1, .5, .12, TL, -.2, -.3, True)) if v else None
@K
def wl0(m): v_low(m, 0)
@K
def wl1(m): v_low(m, 1)
@K
def pt(m): four(m, lambda i: (m.bricks(1.7, 2.4, V1, 4, 1.6, y=-.85, mortar=0x1c1238, bev=.05), runes(m, 1.2, 1.3, -1.0))); m.box(1.9, 1.9, .25, 0, 0, 2.4, AU, .06); m.lathe([(.02, 0), (.6, .8), (.02, 1.5)], 0, 0, 2.85, MAG, 4, glow=True)
@K
def pl(m): v_low(m, 0)
@K
def col(m): m.box(1.4, 1.4, .3, 0, 0, 0, V2, .08); m.lathe([(.5, 0), (.42, .7), (.36, .8)], 0, 0, .3, V1, 8, jit=.02); m.lathe([(.3, 0), (.42, .15), (.42, .6), (.32, .72)], .08, 0, 1.25, V1, 8, rx=.1); m.lathe([(.36, 0), (.44, .3), (.68, .55)], 0, 0, 2.15, V1, 8, ry=.06); m.box(1.4, 1.4, .25, 0, 0, 2.7, AU, .06); m.ball(.14, 0, 0, 1.18, TL, glow=True, sub=1); m.ball(.14, 0, 0, 2.05, MAG, glow=True, sub=1)
@K
def bank(m): [m.box(.62, .5, .5 + m.r.uniform(0, .5), (i - 1) * .667 + m.r.uniform(-.03, .03), .1, -.5 - m.r.uniform(0, .5) * 0, V1 if i % 2 else V2, .06, jit=.03, vary=.12) for i in range(3)] and None
@K
def bridge(m): [m.box(.56, 1.75, .22, -.67 + i * .67, m.r.uniform(-.08, .08), -.22, 0x8a78c8, .06, rz=m.r.uniform(-.05, .05), rx=m.r.uniform(-.02, .02)) for i in range(3)]; [m.box(.3, .04, .02, -.67 + i * .67, -.2, .0, TL, 0, glow=True) for i in range(3)]
@K
def crystal(m): m.rock(.7, 0, 0, .1, V2, sz=.5); [m.crystal(cos(i * 1.3) * .14 * i, sin(i * 1.3) * .14 * i, .1, 1.9 - i * .26, .24 - i * .02, MAG if i % 2 == 0 else 0xa860ff, -sin(i * 1.3) * .35, cos(i * 1.3) * .35, True) for i in range(6)]
@K
def eyestalk(m): m.tube([(0, 0, 0), (.15, 0, .6), (-.05, 0, 1.2), (0, -.05, 1.6)], [.32, .17, .13, .15], 0xa0409a, 8); eye(m, 0, -.08, 1.85, .4, TL, 0xa0409a); [m.tube([(cos(a) * .2, sin(a) * .2, .1), (cos(a) * .7, sin(a) * .7, .05)], [.13, .02], 0xa0409a, 6) for a in (0.4, 1.7, 3, 4.2, 5.5)]
@K
def tentacles(m): [tent(m, x, y, 0, h, .22) for x, y, h in ((0, 0, 2.1), (.55, .2, 1.4), (-.5, -.1, 1.6), (.1, -.5, 1.0))]
@K
def obelisk(m): m.box(1.2, 1.2, .3, 0, 0, 0, V2, .07); m.box(.8, .8, 2.0, 0, 0, .4, V1, .06, taper=.72); m.box(.6, .6, .45, 0, 0, 2.42, AU, .03, taper=.05); four(m, lambda i: [m.box(.12, .03, .14, 0, -.395 + k * .021, .7 + k * .38, TL, 0, glow=True) for k in range(4)])
@K
def arch(m): # a doorway to nowhere
    [m.box(.55, .6, 1.8, q * 1.05, 0, 0, V1, .08, jit=.03) for q in (-1, 1)]; [m.box(.5, .6, .45, cos(a) * 1.05, 0, 1.8 + sin(a) * 1.0 - .2, 0x8a78c8, .06, ry=pi / 2 - a) for a in [pi * (i + .5) / 6 for i in range(6)]]; m.plate([(-.8, 0), (.8, 0), (.8, 1.8), (.55, 2.35), (0, 2.6), (-.55, 2.35), (-.8, 1.8)], .02, .06, 0x5a20b8, glow=True); [m.ball(.05, m.r.uniform(-.6, .6), -.02, m.r.uniform(.3, 2.2), 0xffffff, sub=1, glow=True) for i in range(9)]
@K
def books(m): [m.box(.62, .46, .13, m.r.uniform(-.06, .06), m.r.uniform(-.06, .06), i * .135, (0xc84a6a, 0x4a9ac8, AU, 0x5ac88a)[i % 4], .02, rz=m.r.uniform(-.4, .4)) for i in range(6)]; m.box(.55, .4, .1, .6, -.3, 0, 0x4a9ac8, .02, rz=.6); m.box(.3, .42, .03, -.15, -.05, 1.3, 0xfff4d8, 0, ry=.25); m.box(.3, .42, .03, .15, -.05, 1.3, 0xfff4d8, 0, ry=-.25); m.candle(.1, .1, .81, .2, .05, flame=TL)
@K
def shards(m): [m.box(m.r.uniform(.25, .5), m.r.uniform(.25, .4), .2, m.r.uniform(-.6, .6), m.r.uniform(-.6, .6), m.r.uniform(.2, .9), V1, .04, rx=m.r.uniform(-.5, .5), ry=m.r.uniform(-.5, .5)) for i in range(4)]; m.ball(.09, 0, 0, .6, TL, sub=1, glow=True)
@K
def runecircle(m): m.ground = False; m.ring(2.8, .06, 0, 0, .02, MAG, 36, 4, glow=True); m.ring(2.2, .04, 0, 0, .02, TL, 36, 4, glow=True); [m.box(.12, .32, .03, cos(a) * 2.5, sin(a) * 2.5, .01, AU if i % 2 else MAG, 0, rz=a, glow=True) for i, a in enumerate([k * .3491 for k in range(18)])]; [m.tube([(cos(a) * 2.2, sin(a) * 2.2, .02), (cos(a + 2.0944) * 2.2, sin(a + 2.0944) * 2.2, .02)], .03, MAG, 4, glow=True) for a in [k * 1.0472 for k in range(6)]]
@K
def boss(m): # the Watcher's gate
    m.box(5, 2.6, .35, 0, 0, 0, V2, .1); m.box(4, 2, .3, 0, .1, .35, V1, .1); m.ring(1.75, .32, 0, .3, 2.7, 0x8a78c8, 18, 8, rx=pi / 2); [m.box(.4, .5, .5, cos(a) * 1.75, .22, 2.7 + sin(a) * 1.75 - .25, AU, .06, ry=-a + pi / 2) for a in [i * .785 for i in range(8)]]; m.cyl(1.5, 1.5, .1, 0, .42, 2.65, 0x3a1880, 24, rx=pi / 2, glow=True); eye(m, 0, .25, 2.7, 1.0, MAG); [tent(m, q * 2.0, -.2, .3, h, .3, a=pi if q > 0 else 0) for q, h in ((-1, 2.8), (1, 2.5))]; [m.crystal(q * 1.6, -.9, .3, 1.3, .22, TL, .1, q * .25, True) for q in (-1, 1)]

# ============ COMMON: things found on every floor ============
K = kit('common', None)
@K
def torch(m): m.ground = False; m.box(.3, .1, .5, 0, .02, -.25, 0x3e3844, .04); m.tube([(0, 0, -.05), (0, -.28, 0)], .05, 0x5a5460, 6); m.lathe([(.05, -.25), (.07, 0), (.17, .22), (.13, .22)], 0, -.3, 0, 0x5a5460, 8); fire(m, 0, -.3, .15, .62)
@K
def chest(m):
    w = 0x9a5c2c; m.box(1.1, .75, .5, 0, 0, .06, w, .04)
    for q in (-1, 1): m.box(.14, .82, .58, q * .5, 0, 0, GOLD, .04); m.box(1.1, .1, .1, 0, q * .36, 0, GOLD, .03)
    m.box(.95, .6, .06, 0, 0, .54, 0xffd860, 0, glow=True); [m.cyl(.09, .09, .04, m.r.uniform(-.38, .38), m.r.uniform(-.2, .2), .58, 0xffd860, 8, rx=m.r.uniform(-.6, .6)) for i in range(9)]; [m.ball(.09, q * .42, -.42, .03, GOLD, sub=1) for q in (-1, 1)]
@K
def chestlid(m): # hinge at origin (back edge)
    m.ground = False; w = 0xa8683a
    with m.at(0, -.36, 0):
        P = [(cos(a) * .39, sin(a) * .34) for a in [pi * i / 6 for i in range(7)]]
        for x0, x1, c, g in ((-.55, .55, w, 0), (-.58, -.42, GOLD, .04), (.42, .58, GOLD, .04), (-.09, .09, GOLD, .03)):
            with m.at((x0 + x1) / 2, 0, 0, pi / 2): m.plate([(p[0] * (1 + g * 2), p[1] * (1 + g * 2.5)) for p in P], -(x1 - x0) / 2, (x1 - x0) / 2, c)
        m.box(.26, .1, .3, 0, -.4, -.16, GOLD, .03); m.cyl(.045, .045, .03, 0, -.46, -.03, 0x201410, 8, rx=pi / 2)
        m.skull(0, -.3, .27, .1, 0xffe8a0, rx=.3)
@K
def pot0(m): m.lathe([(.2, 0), (.34, .22), (.38, .42), (.22, .68), (.27, .76), (.2, .76), (.16, .66)], 0, 0, 0, 0xc87848, 10); m.ring(.375, .03, 0, 0, .42, 0x4ab0b8, 12, 4); m.ring(.34, .02, 0, 0, .26, 0xf0dca8, 12, 4)
@K
def pot1(m): barrel(m, 0, 0, 0, .9)
@K
def pot2(m): m.ball(.36, 0, 0, .3, 0xc8a878, sz=.9, disp=.03); m.ball(.13, 0, 0, .66, 0xc8a878, sz=.7, sub=1); m.ring(.11, .03, 0, 0, .58, 0xa03838, 8, 4); m.box(.26, .03, .24, 0, -.36, .2, 0xf0dca8, .01, rz=.1)
@K
def shrine(m):
    s = 0xa098a8; m.cyl(.85, .8, .16, 0, 0, 0, 0x6e6878, 8, .03); m.cyl(.62, .56, .16, 0, 0, .16, s, 8, .03); m.lathe([(.36, 0), (.2, .25), (.18, .7), (.42, 1.0), (.46, 1.1)], 0, 0, .32, s, 8)
    for i in range(4): a = i * pi / 2 + pi / 4; m.tube([(cos(a) * .36, sin(a) * .36, 1.35), (cos(a) * .55, sin(a) * .55, 1.75), (cos(a) * .3, sin(a) * .3, 2.2)], [.09, .07, .02], GOLD, 6)
    for i in range(4): a = i * pi / 2; m.skull(sin(a) * .22, -cos(a) * .22, .82, .13, 0xe8e0d0, rz=a)
@K
def portal(m): # spiral stair ringed with standing stones
    s = 0x8a86a0
    for i in range(12): a = i / 12 * 6.283; m.box(.52, .5, .28 + (.12 if i % 3 == 0 else 0), cos(a) * 1.72, sin(a) * 1.72, -.02, s, .06, rz=a, jit=.015, vary=.13)
    for i in range(10): a = i * .55; m.box(1.0, .5, .3, cos(a) * .95, sin(a) * .95, -.28 - i * .16, 0x6e6a88, .04, rz=a)
    for a in (pi * .25, pi * .75): m.box(.42, .42, 1.9, cos(a) * 1.85, sin(a) * 1.85, 0, s, .07, taper=.75, jit=.02); m.ball(.16, cos(a) * 1.85, sin(a) * 1.85, 2.08, 0x9ad8ff, glow=True)
@K
def stall(m): # the travelling merchant's cart
    w = 0xa87444; m.box(2.8, 1.2, .14, 0, .2, .75, w, .03); [m.box(.14, .14, .8, x, y, 0, WD2, .02) for x in (-1.25, 1.25) for y in (-.25, .65)]; m.box(2.6, .08, .5, 0, -.36, .22, w, .02)
    for q in (-1, 1): m.ring(.45, .06, q * 1.5, .3, .45, WD2, 14, 5, ry=pi / 2); [m.box(.05, .05, .84, q * 1.5, .3, .03, WD2, 0, rx=a) for a in (0, 1.05, 2.09)]; m.box(.1, .1, 1.9, q * 1.3, .65, .8, WD2, .02); m.box(.1, .1, 1.5, q * 1.3, -.35, .8, WD2, .02)
    for i in range(8): m.box(.38, 1.5, .06, -1.33 + i * .38, .13, 2.45, 0xd84848 if i % 2 else 0xfff0d0, .01, rx=.38); m.plate([(-1.52 + i * .38, 2.18), (-1.14 + i * .38, 2.18), (-1.33 + i * .38, 1.95)], -.62, -.56, 0xd84848 if i % 2 else 0xfff0d0)
    for i, (x, c) in enumerate(((-1.0, 0xff4a6a), (-.75, 0x50c8ff), (-.5, 0x80f060))): m.lathe([(.09, 0), (.12, .08), (.12, .2), (.04, .3), (.05, .38)], x, -.1, .89, c, 8, glow=True); m.cyl(.04, .04, .06, x, -.1, 1.27, 0x9a7040, 6)
    m.box(.5, .4, .1, .1, 0, .89, 0x7a3a8a, .02); m.ball(.16, .1, 0, 1.13, 0xc8a0ff, glow=True); m.tube([(.6, -.1, .92), (1.1, .2, .95)], .03, 0xc8d0e0, 5); m.box(.2, .06, .05, .7, -.05, .92, GOLD, .01, rz=2.1); m.skull(1.05, -.15, 1.0, .13)
    with m.at(2.15, -1.5, 0, .25):
        m.lathe([(.5, 0), (.42, .4), (.3, 1.0), (.12, 1.25)], 0, 1.0, .1, 0x4a3a8a, 9, disp=.03); m.ball(.25, 0, .95, 1.5, 0x6aa04a); m.lathe([(.36, 0), (.3, .12), (.04, .6)], 0, 1.0, 1.58, 0x4a3a8a, 9, rx=-.12); [m.ball(.07, q * .1, .74, 1.55, YE, glow=True, sub=1) for q in (-1, 1)]; [m.tube([(q * .2, .95, 1.5), (q * .5, .95, 1.6)], [.08, .01], 0x6aa04a, 5) for q in (-1, 1)]; m.ball(.06, 0, .7, 1.46, 0x5a9040, sub=1)
    m.chain(1.3, -.4, 2.3, 2.0); m.cyl(.12, .12, .26, 1.3, -.4, 1.72, 0xffc050, 6, glow=True); m.cyl(.16, .04, .12, 1.3, -.4, 1.96, 0x4a4040, 6); barrel(m, -2.0, 0, 0, .8); m.lathe([(.18, 0), (.32, .3), (.26, .55), (.12, .62)], 2.2, .5, 0, 0xc8a878, 9)
