"""Monsters. Each theme defines grunt runner archer caster brute swarmer bomber charger boss.
Feet at z=0, facing -Y. Heads are functions, so the title screen can graft them onto the wrong bodies."""
from sculpt import *
import themes as th
pi = math.pi; sin, cos = math.sin, math.cos
MOBS = {}
def cast(theme):
    MOBS[theme] = {}
    def reg(fn): MOBS[theme][fn.__name__] = fn; return fn
    return reg
INK, WHITE, GOLD, STEEL, WOOD, BONE = 0x16101c, 0xffffff, 0xf0b83c, 0xb8c2d4, 0x9a6638, 0xf0e4c8

# ---------------- faces ----------------
def eyes(m, x, y, z, r, sep, iris=0x181018, white=0xffffff, glow=None, brow=None, tilt=.45, odd=1, look=0, lid=None):
    for q in (-1, 1):
        R = r * (odd if q > 0 else 1); X = x + q * sep
        if glow is not None:
            m.ball(R * 1.12, X, y, z, INK, sy=.55, sz=1.12, glow=2, vary=0); m.ball(R * .62, X, y - R * .42, z, glow, sy=.45, sz=1.1, glow=2, vary=0); m.ball(R * .24, X - R * .18, y - R * .68, z + R * .24, WHITE, sub=1, glow=2, vary=0)
        else:
            m.ball(R, X, y, z, white, sy=.6, sz=1.14, glow=2, vary=0); m.ball(R * .6, X + look - q * R * .12, y - R * .4, z - R * .06, iris, sy=.45, sz=1.1, glow=2, vary=0)
            m.ball(R * .32, X + look - q * R * .12, y - R * .6, z - R * .06, INK, sy=.35, sub=1, glow=2, vary=0); m.ball(R * .2, X + look - R * .28, y - R * .72, z + R * .3, WHITE, sub=1, glow=2, vary=0)
        if lid: m.ball(R * 1.12, X, y + R * .06, z + R * .3, lid, sy=.62, sz=.95, sub=2)
        if brow: m.tube([(X - q * R * 1.05, y - R * .52, z + R * (1.05 - tilt)), (X, y - R * .66, z + R * 1.18), (X + q * R * 1.1, y - R * .35, z + R * (1.05 + tilt))], [R * .2, R * .3, R * .14], brow, 6)
def mouth(m, x, y, z, w, open_=.4, teeth=3, fang=True, dark=0x3a0a18, col=0xfff6e0, curve=.12):
    m.ball(w * .5, x, y, z, dark, sy=.35, sz=open_, sub=2, vary=0)
    for i in range(teeth):
        t = (i - (teeth - 1) / 2) / max(teeth - 1, 1); X = x + t * w * .74
        if fang: m.cyl(w * .075, .002, w * .24, X, y - w * .12, z + w * (open_ * .42 - .24) - abs(t) * w * .06, col, 5, rx=pi)
        else: m.box(w * .15, .02, w * .15, X, y - w * .13, z + w * (open_ * .42 - .16), col, .005)
def smile(m, x, y, z, w, col=0x4a1420, r=.012, up=1): m.tube([(x - w / 2, y + .02, z + up * w * .16), (x - w * .22, y - .005, z - up * w * .02), (x + w * .22, y - .005, z - up * w * .02), (x + w / 2, y + .02, z + up * w * .16)], r, col, 5)
def blush(m, x, y, z, sep, r=.05, col=0xff8a98): [m.ball(r, x + q * sep, y, z, col, sy=.3, sz=.65, sub=2, vary=0) for q in (-1, 1)]

# head(s, m, x, y, z, r): clay goes in s (blends with the body), hard details in m
def h_skull(s, m, x, y, z, r, helm=None, eye=0x58c8ff):
    s.e((x, y, z + r * .1), (r, r * 1.02, r * .92), BONE); s.e((x, y - r * .3, z - r * .55), (r * .6, r * .55, r * .42), BONE); [s.e((x + q * r * .55, y - r * .55, z - r * .18), (r * .3, r * .3, r * .2), BONE) for q in (-1, 1)]
    [s.cut((x + q * r * .38, y - r * .95, z + r * .02), (r * .3, r * .34, r * .33), 0x2a1c30) for q in (-1, 1)]; s.cut((x, y - r * 1.0, z - r * .32), (r * .1, r * .2, r * .15), 0x2a1c30)
    for q in (-1, 1): m.ball(r * .19, x + q * r * .38, y - r * .78, z + r * .02, eye, sy=.7, glow=2, vary=0); m.ball(r * .07, x + q * r * .38 - r * .05, y - r * .91, z + r * .09, WHITE, sub=1, glow=2, vary=0)
    for i in range(5): m.box(r * .13, r * .1, r * .2, x + (i - 2) * r * .17, y - r * .82 + abs(i - 2) * r * .05, z - r * .72, 0xfffaf0, .008)
def h_goblin(s, m, x, y, z, r, mood=1, col=0x7cc046):
    s.e((x, y, z), (r * 1.05, r * .95, r * .86), col); s.e((x, y - r * .2, z - r * .45), (r * .72, r * .62, r * .4), col); s.p([(x, y - r * .8, z), (x, y - r * 1.25, z - r * .16)], [r * .17, r * .2], 0x9ad05a)
    for q in (-1, 1): s.p([(x + q * r * .8, y + r * .1, z + r * .1), (x + q * r * 1.5, y + r * .25, z + r * .42), (x + q * r * 2.05, y + r * .35, z + r * .42)], [r * .28, r * .22, r * .04], col); s.e((x + q * r * 1.35, y + r * .08, z + r * .32), (r * .34, r * .08, r * .14), 0xe89a80, rot=(0, -q * .35, 0)); m.ring(r * .12, r * .035, x + q * r * 1.72, y + r * .25, z + r * .2, GOLD, 8, 4, rx=pi / 2)
    eyes(m, x, y - r * .74, z + r * .22, r * .27, r * .38, 0xe0b020, 0xfff8d0, brow=0x4a7a28); mouth(m, x, y - r * .74, z - r * .42, r * .95, .42, 4)
def h_spider(s, m, x, y, z, r, col=0x5a4a78, mark=0xff5a9a, worried=False):
    s.e((x, y, z), (r, r * .95, r * .92), col); eyes(m, x, y - r * .76, z + r * .12, r * .32, r * .36, 0xd02050, brow=None if worried else 0x342848, tilt=.4)
    for q in (-1, 1): [m.ball(r * a, x + q * r * b, y - r * c, z + r * d, 0xff3a5a, sub=2, glow=2, vary=0) for a, b, c, d in ((.12, .2, .74, .62), (.09, .52, .6, .6), (.08, .78, .5, .3))]; m.tube([(x + q * r * .3, y - r * .85, z - r * .4), (x + q * r * .36, y - r * 1.12, z - r * .62), (x + q * r * .2, y - r * 1.14, z - r * .92)], [r * .15, r * .13, r * .02], 0xfff0d8, 6)
def h_snow(s, m, x, y, z, r, hat=True, scarf=True):
    s.e((x, y, z), r, 0xf6fbff); m.tube([(x, y - r * .9, z), (x + r * .05, y - r * 1.5, z + r * .03), (x + r * .1, y - r * 1.95, z - r * .05)], [r * .19, r * .13, r * .02], 0xff8a28, 7, smooth=False)
    for q in (-1, 1): m.ball(r * .15, x + q * r * .36, y - r * .86, z + r * .24, INK, sy=.5, sz=1.2, glow=2, vary=0); m.ball(r * .05, x + q * r * .36 - r * .04, y - r * .94, z + r * .32, WHITE, sub=1, glow=2, vary=0); m.tube([(x + q * r * .14, y - r * .92, z + r * .42), (x + q * r * .56, y - r * .76, z + r * .62)], r * .06, 0x5a3a28, 5)
    for i in range(5): a = (i - 2) * .3; m.ball(r * .07, x + sin(a) * r * .72, y - r * .84 + abs(a) * .2 * r, z - r * .36 - (cos(a * 1.6) - .6) * r * .2, INK, sub=1)
    if hat:
        with m.at(x + r * .06, y, z + r * .72, 0, r, .1, .16): m.lathe([(.98, 0), (1.0, .06), (.62, .1), (.56, .3), (.64, .95), (.6, 1.0)], 0, 0, 0, 0x2c2638, 14); m.lathe([(.61, .1), (.62, .28)], 0, 0, 0, 0xe04050, 14); m.box(.1, .5, .06, .55, 0, .3, 0x4a9a50, .02, rz=.4)
def h_imp(s, m, x, y, z, r, col=0xe8483a):
    s.e((x, y, z), (r, r * .95, r * .88), col); s.e((x, y - r * .3, z - r * .42), (r * .66, r * .6, r * .36), col); [s.p([(x + q * r * .85, y + r * .05, z + r * .05), (x + q * r * 1.5, y + r * .2, z + r * .3)], [r * .24, r * .03], col) for q in (-1, 1)]
    for q in (-1, 1): m.tube([(x + q * r * .45, y - r * .1, z + r * .7), (x + q * r * .8, y - r * .1, z + r * 1.15), (x + q * r * .72, y - r * .22, z + r * 1.65)], [r * .22, r * .16, r * .02], 0x3a2430, 7)
    eyes(m, x, y - r * .78, z + r * .18, r * .27, r * .37, 0xffa010, 0xfff4b0, brow=0x7a1a20); mouth(m, x, y - r * .8, z - r * .4, r * .95, .46, 4)
def h_robot(s, m, x, y, z, r, col=0xd8c8a0):
    m.box(r * 1.9, r * 1.55, r * 1.45, x, y, z - r * .75, col, r * .22); m.box(r * 1.62, r * .2, r * .8, x, y - r * .74, z - r * .3, 0x1c2840, r * .12)
    for q in (-1, 1): m.ball(r * .24, x + q * r * .42, y - r * .84, z + r * .1, 0x60f0ff, sy=.35, sz=1.25, glow=2, vary=0); m.cyl(r * .3, r * .26, r * .22, x + q * r * 1.04, y, z - r * .11, 0xd08848, 10, ry=pi / 2)
    [m.box(r * .1, r * .06, r * .16, x + (i - 1.5) * r * .24, y - r * .8, z - r * .6, 0x4a4050, .004) for i in range(4)]; m.tube([(x + r * .3, y, z + r * .65), (x + r * .34, y, z + r * 1.15)], r * .06, 0x8a94a8, 5); m.ball(r * .17, x + r * .35, y, z + r * 1.28, 0xff5040, glow=1); [m.ball(r * .07, x + a * r * .8, y - r * .74, z + b * r * .55, 0xd08848, sub=1) for a in (-1, 1) for b in (-1, 1.02)]
def h_zombie(s, m, x, y, z, r, col=0x9cc0a0):
    s.e((x, y, z + r * .06), (r * .98, r * .96, r * .95), col); s.e((x + r * .06, y - r * .3, z - r * .5), (r * .62, r * .56, r * .36), col); s.e((x + r * .3, y + r * .1, z + r * .8), (r * .42, r * .5, r * .22), 0xf090a8)  # brain peeking out
    [s.e((x + q * r * .95, y, z), (r * .14, r * .2, r * .26), col) for q in (-1, 1)]; eyes(m, x, y - r * .78, z + r * .16, r * .32, r * .38, 0x8a9a30, 0xf8f8d8, odd=.62, look=.012); m.ball(r * .3, x, y - r * .8, z - r * .44, 0x3a1428, sy=.4, sz=.6, vary=0); m.tube([(x + r * .08, y - r * .9, z - r * .46), (x + r * .14, y - r * 1.02, z - r * .75), (x + r * .14, y - r * .95, z - r * .95)], [r * .13, r * .14, r * .05], 0xff7a90, 6)
    [m.box(r * .3, .015, r * .05, x - r * .5, y - r * .86, z + r * (.6 + i * .13) - r * .06, 0x4a3040, 0, ry=.3 * (-1) ** i) for i in range(2)]; [m.tube([(x - r * .3 + i * r * .13, y, z + r * .92), (x - r * .4 + i * r * .13, y, z + r * 1.25)], [r * .05, .003], 0x5a4a38, 4) for i in range(3)]
def h_cyclops(s, m, x, y, z, r, col=0xa070e0):
    s.e((x, y, z), r, col); s.e((x, y - r * .35, z + r * .62), (r * .75, r * .5, r * .2), 0x8450c0); m.ball(r * .56, x, y - r * .62, z + r * .1, 0xfff8ff, sy=.62, glow=2, vary=0); m.ball(r * .34, x, y - r * .92, z + r * .08, 0xff50d8, sy=.4, glow=2, vary=0); m.ball(r * .17, x, y - r * 1.03, z + r * .08, INK, sy=.35, sz=1.4, glow=2, vary=0); m.ball(r * .1, x - r * .16, y - r * 1.05, z + r * .26, WHITE, sub=1, glow=2, vary=0)
    for q in (-1, 1): s.p([(x + q * r * .5, y, z + r * .75), (x + q * r * .75, y, z + r * 1.2), (x + q * r * .55, y - r * .05, z + r * 1.5)], [r * .18, r * .12, r * .03], 0xf0c0ff)
    [s.p([(x + a * r * .3, y - r * .55, z - r * .7), (x + a * r * .42, y - r * .75, z - r * 1.0), (x + a * r * .3, y - r * .7, z - r * 1.3)], [r * .14, r * .1, r * .02], 0x8450c0) for a in (-1.6, -.55, .55, 1.6)]

# ---------------- body parts ----------------
def legs(s, col, foot, w=.13, h=.3, r=.085, fr=.11, y=0, sw=1):
    for q in (-1, 1): s.limb = (q * sw, h, y); s.c((q * w, y, h), (q * w, y, .1), r * 1.15, r, col); s.e((q * w * 1.05, y - fr * .5, .075), (fr, fr * 1.45, .075), foot)
    s.limb = (0, 0, 0)
def arms(s, col, hand, sh=(.27, .02, .72), out=(.4, -.12, .46), r=.075, hr=.095, sw=-.8, bend=None):
    for q in (-1, 1): s.limb = (q * sw, sh[2], sh[1]); b = bend or ((sh[0] + out[0]) / 2 + .04, (sh[1] + out[1]) / 2 + .05, (sh[2] + out[2]) / 2); s.p([(q * sh[0], sh[1], sh[2]), (q * b[0], b[1], b[2]), (q * out[0], out[1], out[2])], [r * 1.1, r, r * .85], col); s.e((q * out[0], out[1], out[2] - .02), hr, hand)
    s.limb = (0, 0, 0)
def hand(m, right=1, out=(.4, -.12, .46), sh=.72, sw=-.8, rx=.5):
    """Context: geometry held in a hand (right=1 is the creature's right on screen-left... whichever, it swings with it)."""
    class H:
        def __enter__(_): _.o = m.limb; m.limb = (right * sw, sh, .02); _.c = m.at(right * out[0], out[1], out[2], 0, 1, rx); _.c.__enter__()
        def __exit__(_, *a): _.c.__exit__(); m.limb = _.o
    return H()
def quad(s, skin, foot, L=.3, w=.17, z=.42, r=.08, h=.3, fr=.085):
    for i, (qx, qy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): s.limb = (qx * qy, h, qy * L); s.c((qx * w, qy * L, h), (qx * w, qy * L - .01, .07), r * 1.15, r * .85, skin); s.e((qx * w, qy * L - .04, .05), (fr, fr * 1.3, .05), foot)
    s.limb = (0, 0, 0)
def spiderlegs(s, m, col, tip, z=.42, R=.72, up=.72, r=.05, n=4, y0=0, len_=1):
    for q in (-1, 1):
        for i in range(n):
            a = (i - (n - 1) / 2) * .5; dx, dy = cos(a) * q, sin(a); s.limb = (q * (-1) ** i * .9, z, y0 + dy * .2); s.p([(dx * .16, y0 + dy * .2, z), (dx * R * .62, y0 + dy * R * .85, up), (dx * R * len_, y0 + dy * R * 1.35, .02)], [r * 1.1, r * .85, r * .25], col); m.limb = s.limb; m.ball(r * .95, dx * R * .62, y0 + dy * R * .85, up, tip, sub=1); m.limb = (0, 0, 0)
    s.limb = (0, 0, 0)
def staff(m, orb, wood=WOOD, h=1.25, kind='orb'):
    m.tube([(0, 0, -.55), (.02, 0, 0), (-.02, 0, .5), (0, 0, h - .5)], .032, wood, 6)
    for a in (0, 2.1, 4.2): m.tube([(0, 0, h - .52), (cos(a) * .11, sin(a) * .11, h - .42), (cos(a) * .05, sin(a) * .05, h - .24)], [.03, .025, .008], wood, 5)
    m.ball(.1, 0, 0, h - .36, orb, glow=1)
def witchhat(m, x, y, z, r, col, band, star=0xffe060, lean=.25):
    with m.at(x, y, z, 0, r, .1, lean * .4): m.lathe([(1.35, -.05), (1.4, 0), (.8, .1), (.62, .5), (.36, 1.05)], 0, 0, 0, col, 14, jit=.02); m.tube([(0, 0, 1.0), (.12, .1, 1.45), (.42, .15, 1.75), (.62, .1, 1.62)], [.37, .22, .1, .03], col, 8); m.lathe([(.8, .1), (.75, .28)], 0, 0, 0, band, 14); m.ball(.1, .66, .1, 1.56, star, glow=1); m.box(.3, .08, .24, 0, -.78, .08, GOLD, .03)
def robe(s, col, trim, h=.95, w=.4, arms_=True, skin=None):
    s.c((0, 0, .2), (0, 0, h * .8), w * .95, w * .5, col); s.e((0, 0, .09), (w * 1.12, w * 1.05, .1), trim)
    if arms_:
        for q in (-1, 1): s.limb = (q * -.35, .75, 0); s.p([(q * .2, 0, .74), (q * .4, -.1, .6)], [.09, .13], col); s.e((q * .43, -.14, .55), .075, skin or col)
        s.limb = (0, 0, 0)
def pauldron(m, x, z, r, col, spike=None):
    for q in (-1, 1): m.ball(r, q * x, 0, z, col, sz=.7, sub=2); m.ring(r * .92, r * .13, q * x, 0, z - r * .12, GOLD, 12, 4); spike and m.cyl(r * .3, .003, r * 1.1, q * (x + r * .3), 0, z + r * .4, spike, 6, ry=q * .5)
def bow(m, col=WOOD, R=.4):
    m.tube([(0, sin(a) * -R * .55, cos(a) * R) for a in [pi * (i / 8) for i in range(9)]], [.012, .024, .03, .034, .036, .034, .03, .024, .012], col, 5); m.tube([(0, 0, R), (0, 0, -R)], .006, 0xf4ecd8, 3); m.tube([(0, .06, 0), (0, -R * .8, 0)], .012, 0xd8b880, 4); m.cyl(.03, .002, .09, 0, -R * .86, -.045, STEEL, 4, rx=pi / 2)
def quiver(m, col=0x8a4a2a, tip=WHITE): m.cyl(.085, .1, .42, .1, .26, .5, col, 8, rx=-.25, ry=.2); [m.box(.015, .06, .12, .1 + (i - 1) * .05, .36, .9, tip, 0, rx=-.25) for i in range(3)]
def fuse(m, x=.04, z=1.02): m.cyl(.11, .1, .09, 0, 0, z - .06, 0x2a2434, 9); m.tube([(0, 0, z), (x, 0, z + .12), (x + .08, 0, z + .16)], .02, 0xc8a878, 5); m.ball(.06, x + .1, 0, z + .18, 0xffd850, glow=1); [m.cyl(.018, .001, .1, x + .1 + cos(a) * .05, 0, z + .18 + sin(a) * .05 - .05, 0xff7a20, 4, ry=pi / 2 - a, glow=1) for a in (0, 1.3, 2.6, 3.9, 5.2)]
def crown(m, x, y, z, r, gem=0xff3a5a):
    m.lathe([(r, 0), (r * 1.06, r * .4)], x, y, z, GOLD, 14)
    for i in range(7): a = i * .8976 - pi / 2; m.cyl(r * .2, .004, r * .7, x + cos(a) * r, y + sin(a) * r, z + r * .3, GOLD, 5); m.ball(r * .11, x + cos(a) * r * 1.05, y + sin(a) * r * 1.05, z + r * .2, gem if i % 2 == 0 else 0x50d0ff, sub=1, glow=1)
def cape(m, col, w=.7, h=1.0, z=1.0, y=.3, trim=GOLD): m.plate([(-w * .32, z), (w * .32, z), (w * .6, z - h), (w * .3, z - h * .92), (0, z - h), (-w * .3, z - h * .92), (-w * .6, z - h)], y, y + .05, col); m.tube([(-w * .34, y - .1, z), (0, y + .04, z + .03), (w * .34, y - .1, z)], .06, trim, 6)
def tail(s, pts, rad, col, sw=0): s.limb = (sw, pts[0][2], pts[0][1]); s.p(pts, rad, col); s.limb = (0, 0, 0)

# ================= CRYPT =================
K = cast('crypt'); PURP, RUST = 0x7a5aa8, 0x9a6a4a
def ribs(s, m, z=.5, w=.2, n=3):
    s.p([(0, .06, z - .16), (0, .08, z + .1), (0, .04, z + .32)], .045, BONE)
    for i in range(n): m.ring(w - i * .012, .026, 0, .01, z - .02 + i * .095, BONE, 14, 5, rx=.12)
    s.e((0, .02, z - .16), (.17, .12, .08), BONE)
@K
def grunt(m):
    s = Sculpt(m, .04); legs(s, BONE, BONE, .11, .32, .042, .085); ribs(s, m); arms(s, BONE, BONE, (.24, .02, .8), r=.04, hr=.075); h_skull(s, m, 0, 0, 1.16, .31); s.go(950)
    m.lathe([(.325, 0), (.345, .03), (.31, .16), (.2, .28), (.02, .33)], 0, .01, 1.26, 0x8a94ac, 12); m.ring(.33, .03, 0, .01, 1.28, RUST, 14, 4); m.cyl(.04, .003, .2, 0, .01, 1.56, RUST, 6); m.box(.4, .26, .16, 0, .02, .26, PURP, .04, taper=.85)
    with hand(m): m.box(.075, .025, .62, 0, 0, .1, STEEL, .01, taper=.55); m.box(.26, .07, .055, 0, 0, .07, GOLD, .015); m.ball(.04, 0, 0, -.08, GOLD, sub=1)
    with hand(m, -1, rx=0): m.cyl(.24, .24, .05, 0, -.1, -.02, WOOD, 14, rx=pi / 2); m.ring(.23, .03, 0, -.11, 0, 0x8a94ac, 16, 5, rx=pi / 2); m.ball(.07, 0, -.15, 0, 0x8a94ac, sy=.6)
@K
def runner(m): # bone hound
    s = Sculpt(m, .04); quad(s, BONE, BONE, .27, .13, r=.035, h=.42, fr=.06); s.p([(0, .3, .5), (0, 0, .54), (0, -.26, .56), (0, -.4, .68)], [.06, .05, .06, .06], BONE); s.e((0, .28, .46), (.13, .12, .1), BONE); s.e((0, -.5, .76), (.2, .22, .17), BONE); s.e((0, -.68, .68), (.12, .18, .09), BONE)
    [s.cut((q * .1, -.66, .81), (.065, .08, .07), 0x2a1c30) for q in (-1, 1)]; tail(s, [(0, .34, .52), (0, .52, .66), (0, .56, .86)], [.04, .03, .012], BONE, .5); [s.p([(q * .12, -.42, .9), (q * .2, -.36, 1.08)], [.05, .015], BONE) for q in (-1, 1)]; s.go(850)
    [m.ring(.135, .022, 0, y, .47, BONE, 12, 5, rx=pi / 2 + .1) for y in (-.18, -.07, .04, .15)]; [(m.ball(.048, q * .1, -.625, .81, 0x58c8ff, glow=2, vary=0), m.cyl(.018, .001, .07, q * .06, -.8, .59, 0xfffaf0, 4, rx=pi)) for q in (-1, 1)]; m.ball(.035, 0, -.85, .72, INK, sub=1); m.ring(.13, .03, 0, -.33, .62, 0xc03048, 12, 5, rx=.7); m.ball(.045, 0, -.44, .55, GOLD, sub=1)
@K
def archer(m):
    s = Sculpt(m, .04); legs(s, BONE, BONE, .11, .32, .042, .085); ribs(s, m); arms(s, BONE, BONE, (.24, .02, .8), r=.04, hr=.075); h_skull(s, m, 0, 0, 1.16, .31, eye=0x80ff90); s.go(950); h = Sculpt(m, .06); g = 0x4a7a5a
    h.e((0, .07, 1.22), (.37, .36, .35), g); h.p([(0, .2, 1.5), (0, .4, 1.5), (.03, .52, 1.36)], [.13, .08, .02], g); h.cut((0, -.34, 1.12), (.3, .3, .3), 0x2a4a38); h.e((0, .05, .86), (.28, .22, .1), g); h.go(420); quiver(m); m.box(.4, .26, .15, 0, .02, .26, g, .04, taper=.85)
    with hand(m, 1, rx=0): bow(m)
@K
def caster(m): # bone mage
    s = Sculpt(m); robe(s, PURP, GOLD, skin=BONE); h_skull(s, m, 0, -.02, 1.12, .29, eye=0xc070ff); s.go(1000); witchhat(m, 0, .02, 1.3, .28, 0x5a3a88, GOLD); [m.skull(q * .24, -.06, .82, .075) for q in (-1, 1)]; m.ring(.2, .035, 0, 0, .82, BONE, 12, 5)
    with hand(m, 1, (.43, -.18, .55), rx=0): staff(m, 0xc070ff, 0x6a5048); m.skull(0, -.06, .72, .1)
    [m.ball(.045, cos(a) * .5, sin(a) * .5, .9 + .1 * sin(a * 2), 0xc070ff, sub=1, glow=1) for a in (2.4, 3.6, .3)]
@K
def brute(m): # bone golem
    s = Sculpt(m, .08); legs(s, BONE, 0xd8c8a4, .28, .42, .13, .19); s.e((0, .04, .92), (.56, .42, .5), BONE); s.e((0, .06, 1.2), (.62, .4, .28), 0xe0d0ac); arms(s, BONE, BONE, (.58, 0, 1.22), (.86, -.22, .62), .14, .27, bend=(.86, .05, .95)); h_skull(s, m, 0, -.3, 1.42, .26); s.go(1500)
    [m.ring(.5 - i * .03, .05, 0, -.02, .72 + i * .16, 0xfff4dc, 18, 5, rx=.15, arc=1) for i in range(3)]; [m.skull(x, -.4, z, .13, rz=r) for x, z, r in ((-.24, .62, .3), (.05, .55, 0), (.3, .64, -.3))]; pauldron(m, .62, 1.38, .2, 0x8a94ac, BONE); m.box(.95, .7, .2, 0, .03, .4, PURP, .06, taper=.9)
@K
def swarmer(m): # a skull that grew legs
    s = Sculpt(m, .03); h_skull(s, m, 0, 0, .34, .25); spiderlegs(s, m, 0xd8c8a4, BONE, .24, .4, .36, .03, 3); s.go(650)
@K
def bomber(m): # corpse bloat
    s = Sculpt(m); g = 0xa8b878; legs(s, g, 0x6a5048, .16, .2, .08, .11); s.e((0, 0, .58), (.44, .42, .43), g); s.e((.2, -.24, .4), .14, 0xc8d088); s.e((-.25, -.2, .74), .1, 0xc8d088); arms(s, g, g, (.38, 0, .62), (.52, -.1, .5), .05, .07); s.go(800)
    eyes(m, 0, -.37, .7, .12, .15, 0x7a4a9a, brow=0x5a6a3a, tilt=-.35); mouth(m, 0, -.41, .47, .2, .5, 2, False); [m.box(.02, .03, .1, .28 + i * .04, -.3, .52 + i * .03, 0x3a2a40, 0, ry=.7) for i in range(3)]; fuse(m, .04, 1.03); m.skull(0, -.43, .3, .06)
@K
def charger(m): # death knight on a bone steed
    s = Sculpt(m, .06); quad(s, BONE, 0x4a3a58, .38, .2, r=.06, h=.5, fr=.1); s.e((0, .02, .68), (.28, .52, .26), 0x5a4a80); s.p([(0, -.4, .78), (0, -.56, 1.02)], [.15, .12], BONE); s.e((0, -.72, 1.04), (.15, .27, .15), BONE); [s.cut((q * .13, -.72, 1.12), (.05, .08, .06), 0x2a1c30) for q in (-1, 1)]; tail(s, [(0, .5, .76), (0, .7, .6), (0, .72, .3)], [.06, .08, .02], PURP, .4); s.go(1000)
    s = Sculpt(m, .05); s.c((0, .08, .9), (0, .06, 1.22), .2, .17, 0x5a6480); [s.p([(q * .18, .05, .9), (q * .32, -.12, .66)], [.09, .07], 0x5a6480) for q in (-1, 1)]; s.p([(.2, .05, 1.2), (.38, -.12, 1.05)], [.07, .06], 0x5a6480); s.p([(-.2, .05, 1.2), (-.34, -.18, 1.02)], [.07, .06], 0x5a6480); s.e((0, .03, 1.46), .2, 0x5a6480); s.go(600)
    m.box(.26, .05, .05, 0, -.17, 1.44, 0x58c8ff, .01, glow=2); [m.tube([(q * .17, .03, 1.55), (q * .34, .03, 1.62), (q * .36, .0, 1.82)], [.06, .05, .01], BONE, 6) for q in (-1, 1)]; [m.ball(.04, q * .13, -.76, 1.12, 0xff5060, glow=2, vary=0) for q in (-1, 1)]; [m.tube([(q * .1, -.6, 1.16), (q * .2, -.62, 1.36)], [.04, .005], 0x4a3a58, 5) for q in (-1, 1)]
    m.cyl(.05, .015, 1.3, .4, -.25, .98, WOOD, 7, rx=1.45); m.cyl(.09, .004, .32, .4, -1.05, .92, STEEL, 6, rx=1.45); cape(m, 0x9a2a48, .5, .7, 1.3, .24)
@K
def boss(m): # the Bone King
    s = Sculpt(m, .05); legs(s, BONE, 0xd8c8a4, .2, .46, .085, .15); s.p([(0, .08, .5), (0, .1, 1.0)], .09, BONE); s.e((0, .04, .5), (.3, .2, .13), BONE); arms(s, BONE, BONE, (.44, .02, 1.06), (.66, -.2, .56), .075, .14, bend=(.66, .08, .84)); h_skull(s, m, 0, -.08, 1.48, .4, eye=0xff5a50); s.go(1700)
    [m.ring(.33 - abs(i - 1.5) * .035, .04, 0, .02, .64 + i * .13, BONE, 18, 6, rx=.12) for i in range(4)]; m.ball(.12, 0, -.02, .82, 0xff4a60, glow=1); crown(m, 0, -.04, 1.76, .32); pauldron(m, .5, 1.16, .2, GOLD, BONE); cape(m, 0x8a1c3c, 1.2, 1.25, 1.24, .26); m.box(.62, .44, .28, 0, .04, .34, 0x8a1c3c, .07, taper=.85); m.skull(0, -.24, .52, .11, GOLD)
    with hand(m, 1, (.66, -.2, .56), 1.06, rx=.35): m.box(.17, .05, 1.15, 0, 0, .12, 0xa8b4cc, .02, taper=.5); m.box(.5, .1, .1, 0, 0, .08, GOLD, .03); m.skull(0, -.05, .14, .1, GOLD); [m.box(.03, .055, .1, 0, 0, .35 + i * .2, 0xff5a50, 0, glow=1) for i in range(4)]
    b = Sculpt(m, .05); b.e((0, -.4, 1.12), (.2, .12, .22), 0xf4f0f8); b.p([(0, -.42, 1.0), (.03, -.44, .78)], [.13, .02], 0xf4f0f8); b.go(200)

# ================= CAVES =================
K = cast('caves'); GOB, GOB2, LEA, TEAL = 0x7cc046, 0x5a9a3a, 0xa86a3a, 0x3ac8b0
def gob(m, tunic=LEA, r=.3, crouch=0, **k):
    s = Sculpt(m); legs(s, GOB2, 0x6a4428, .13, .3, .075, .1); s.e((0, crouch * -.08, .54), (.27, .22, .27), tunic); s.e((0, -.06 - crouch * .08, .46), (.24, .2, .16), tunic); arms(s, GOB, GOB, (.25, 0, .68), **k); h_goblin(s, m, 0, -.06 - crouch * .16, 1.02 - crouch * .14, r); s.go(1200); m.ring(.27, .035, 0, -.02, .4, 0x5a3a20, 14, 5); m.box(.1, .05, .1, 0, -.28, .35, GOLD, .02)
@K
def grunt(m):
    gob(m); m.lathe([(.29, 0), (.31, .03), (.25, .17), (.08, .24)], 0, .02, 1.2, 0xb87838, 10, rx=.1); [m.tube([(q * .22, .02, 1.3), (q * .4, .02, 1.36), (q * .42, 0, 1.52)], [.055, .04, .006], BONE, 6) for q in (-1, 1)]; m.box(.13, .03, .11, .13, -.24, .56, 0xd8a040, .01, ry=.3)
    with hand(m): m.lathe([(.035, -.1), (.04, .1), (.1, .42), (.12, .56), (.05, .66)], 0, 0, 0, WOOD, 8); [m.cyl(.03, .002, .11, cos(a) * .1, sin(a) * .1, z - .05, STEEL, 4, rx=-sin(a) * 1.5, ry=cos(a) * 1.5) for a, z in ((0, .4), (2.1, .48), (4.2, .42), (1, .56), (3.1, .56), (5.2, .54))]
@K
def runner(m): # sneak: crouched, masked, two knives
    gob(m, 0x6a5078, .27, 1, sw=-1); m.box(.44, .1, .11, 0, -.36, .9, 0x3a2c48, .03, rx=0); [m.ball(.055, q * .1, -.44, .955, 0xffe860, sy=.4, glow=2, vary=0) for q in (-1, 1)]; [m.tube([(.05 * q, .16, .95), (.1 * q, .34, 1.02), (.16 * q, .5, .94)], [.045, .04, .01], 0x3a2c48, 5) for q in (-1, 1)]
    for q in (-1, 1):
        with hand(m, q, sw=-1, rx=1.2): m.box(.055, .02, .32, 0, 0, .04, STEEL, .008, taper=.3); m.box(.12, .04, .04, 0, 0, .03, GOLD, .01)
@K
def archer(m): # slinger
    gob(m, 0xc89048); m.lathe([(.32, 0), (.33, .05), (.26, .1), (.2, .3), (.05, .36)], 0, 0, 1.17, TEAL, 10, ry=.15); m.tube([(.2, 0, 1.4), (.34, .06, 1.62)], [.05, .01], 0xff6a50, 5); m.box(.26, .16, .22, .28, .18, .3, 0x7a4a28, .05); [m.rock(.05, .28 + x, .18 + x, .53, 0x9a9088, sub=1) for x in (-.05, .05)]
    with hand(m, 1, rx=.1): m.tube([(0, 0, -.12), (0, 0, .14)], .03, WOOD, 6); [m.tube([(0, 0, .12), (q * .1, 0, .22), (q * .13, 0, .36)], [.03, .028, .022], WOOD, 6) for q in (-1, 1)]; m.tube([(-.13, 0, .34), (0, .12, .3), (.13, 0, .34)], .012, 0xe04a4a, 4)
@K
def caster(m): # shaman
    s = Sculpt(m); robe(s, 0x9a5a34, 0xe0b050, .9, skin=GOB); h_goblin(s, m, 0, -.06, 1.06, .29); s.go(1200); m.skull(0, .0, 1.42, .17, rx=.1); [m.tube([(q * .14, .04, 1.48), (q * .34, .06, 1.62), (q * .32, .04, 1.84)], [.05, .035, .005], WOOD, 5) for q in (-1, 1)]; [m.plate([(x - .035, 0), (x + .035, 0), (x + .02, .26), (x, .32), (x - .02, .26)], .16, .18, c) for x, c in ()]
    [m.ball(.04, sin(a) * .22, -cos(a) * .24, .78, c, sub=1) for a, c in ((-1, BONE), (-.6, 0xff6a50), (-.2, BONE), (.2, TEAL), (.6, BONE), (1, 0xff6a50))]
    with hand(m, 1, (.43, -.18, .55), rx=0): staff(m, 0xffa040, WOOD); [m.box(.05, .015, .18, .1 * q, 0, .42, c, .005, ry=q * .4) for q, c in ((-1, 0xff6a50), (1, TEAL))]
@K
def brute(m): # cave troll
    s = Sculpt(m, .1); T = 0x6a9a78; legs(s, T, 0x54805e, .3, .42, .16, .22); s.e((0, .02, .86), (.6, .5, .52), T); s.e((0, -.24, .74), (.44, .34, .4), 0xa8c890); s.e((0, .1, 1.22), (.6, .38, .28), T); arms(s, T, T, (.58, 0, 1.22), (.88, -.25, .56), .16, .26, bend=(.9, .06, .94)); s.e((0, -.34, 1.38), (.3, .28, .27), T); s.e((0, -.44, 1.24), (.24, .22, .15), T); s.p([(0, -.58, 1.38), (0, -.74, 1.28)], [.09, .13], 0x86b48c); [s.p([(q * .26, -.3, 1.42), (q * .48, -.24, 1.5)], [.09, .03], T) for q in (-1, 1)]; s.go(1600)
    eyes(m, 0, -.58, 1.48, .065, .12, 0xd04040, 0xfff0b0, brow=0x3a5a44); [m.cyl(.045, .006, .2, q * .13, -.62, 1.2, BONE, 6) for q in (-1, 1)]; m.box(1.05, .85, .26, 0, 0, .36, LEA, .08, taper=.92); m.skull(0, -.46, .5, .11); [m.tube([(x, .1, 1.62), (x * 1.5, .16, 1.86)], [.05, .006], 0x3a5a44, 5) for x in (-.14, 0, .14)]; m.rock(.16, .5, .1, 1.44, 0x8a8078, sub=1); m.mushroom(-.46, .1, .16, .1, 0xff6a50, z=1.42)
    with hand(m, 1, (.88, -.25, .56), 1.22, rx=.4): m.lathe([(.06, -.2), (.08, .2), (.2, .75), (.24, 1.0), (.1, 1.14)], 0, 0, 0, WOOD, 9, jit=.015); m.ring(.2, .035, 0, 0, .8, 0x6a6474, 10, 4)
@K
def swarmer(m): # gremlin
    s = Sculpt(m, .05); legs(s, TEAL, 0x2a9a88, .09, .14, .045, .07); s.e((0, 0, .3), (.21, .2, .2), TEAL); [s.p([(q * .12, .02, .42), (q * .28, .06, .62), (q * .34, .08, .84)], [.08, .1, .02], TEAL) for q in (-1, 1)]; arms(s, TEAL, TEAL, (.18, 0, .32), (.28, -.1, .24), .03, .045); s.go(600); eyes(m, 0, -.17, .38, .095, .1, 0xff8020); mouth(m, 0, -.2, .22, .19, .5, 4); m.ball(.05, 0, -.21, .3, 0x2a9a88, sub=1)
@K
def bomber(m): # sapper hugging a bomb far too big for him
    s = Sculpt(m); legs(s, GOB2, 0x6a4428, .13, .24, .07, .1); s.e((0, .1, .46), (.24, .2, .24), 0xe05a3a); [s.p([(q * .22, .06, .56), (q * .38, -.16, .48), (q * .28, -.4, .46)], [.07, .06, .07], GOB) for q in (-1, 1)]; h_goblin(s, m, 0, .08, .94, .25); s.go(1000)
    m.ball(.32, 0, -.34, .4, 0x2e2a3e, sub=3); m.ball(.07, -.12, -.56, .54, 0x7a7898, sy=.5, sub=1); m.skull(0, -.63, .38, .085, WHITE)
    with m.at(0, -.34, -.34): fuse(m, .04, 1.1)
    m.lathe([(.27, 0), (.24, .14), (.1, .2)], 0, .1, 1.1, 0xf0c040, 10); m.ball(.06, 0, -.12, 1.2, 0xfff0a0, glow=1)
@K
def charger(m): # warg rider
    s = Sculpt(m, .07); W = 0x8a7a88; quad(s, W, 0x5a4c5c, .36, .19, r=.08, h=.44, fr=.1); s.e((0, .06, .62), (.28, .5, .25), W); s.e((0, -.26, .72), (.32, .28, .28), 0xa898a4); s.e((0, -.62, .82), (.23, .24, .2), W); s.e((0, -.84, .74), (.13, .2, .1), 0xa898a4); [s.p([(q * .13, -.55, .96), (q * .19, -.5, 1.18)], [.075, .02], W) for q in (-1, 1)]; tail(s, [(0, .5, .68), (0, .76, .82), (0, .9, 1.02)], [.08, .13, .03], W, .5); s.go(1100)
    eyes(m, 0, -.8, .9, .055, .1, 0xff9020, 0xfff0a0, brow=0x3a3040); m.ball(.045, 0, -1.03, .78, INK, sub=1); [m.cyl(.02, .001, .1, q * .06, -.95, .62, WHITE, 4, rx=pi) for q in (-1, 1)]; m.box(.5, .4, .08, 0, .12, .84, 0xd04a3a, .03)
    s = Sculpt(m, .06); s.e((0, .12, 1.06), (.17, .15, .19), LEA); [s.p([(q * .12, .1, .96), (q * .28, -.04, .78)], [.07, .05], GOB2) for q in (-1, 1)]; [s.p([(q * .15, .1, 1.14), (q * .24, -.18, 1.06)], [.05, .05], GOB) for q in (-1, 1)]; h_goblin(s, m, 0, .06, 1.4, .2); s.go(700); m.cyl(.03, .02, 1.1, .26, -.3, 1.0, WOOD, 6, rx=1.4); m.cyl(.06, .003, .24, .26, -.98, 1.12, STEEL, 5, rx=1.4); m.tube([(-.2, -.2, 1.05), (-.1, -.6, .84)], .014, 0x5a3a20, 4)
@K
def boss(m): # Grubnak
    s = Sculpt(m, .1); legs(s, GOB2, 0x6a4428, .3, .4, .16, .22); s.e((0, 0, .84), (.64, .54, .52), GOB); s.e((0, -.26, .74), (.48, .36, .4), 0xb0d870); s.e((0, .06, 1.16), (.6, .38, .26), GOB); arms(s, GOB, GOB, (.6, 0, 1.18), (.88, -.25, .58), .17, .25, bend=(.9, .08, .92)); h_goblin(s, m, 0, -.28, 1.5, .4); s.go(2000)
    crown(m, 0, -.2, 1.78, .3, 0x50ff80); cape(m, 0xc83a3a, 1.2, 1.15, 1.26, .42, 0xf0dcc0); m.box(1.12, .92, .28, 0, 0, .34, LEA, .08, taper=.92); m.cyl(.16, .16, .06, 0, -.5, .42, GOLD, 10, rx=pi / 2); m.skull(0, -.56, .46, .1); pauldron(m, .62, 1.3, .22, 0x8a5a38, BONE); [m.cyl(.055, .006, .26, q * .18, -.62, 1.22, BONE, 6) for q in (-1, 1)]
    with hand(m, 1, (.88, -.25, .58), 1.18, rx=.35): m.cyl(.05, .05, 1.2, 0, 0, -.3, WOOD, 7); m.box(.34, .3, .34, 0, 0, .8, 0x7a7488, .05); [m.cyl(.06, .004, .2, x, y, .92, STEEL, 5, ry=r, rx=q) for x, y, r, q in ((.2, 0, 1.57, 0), (-.2, 0, -1.57, 0), (0, -.2, 0, 1.57), (0, 0, 0, 0))]

# ================= NEST =================
K = cast('nest'); SP, SP2, PINK, SILK = 0x6a58a0, 0x483a70, 0xff5a9a, 0xf0ecf8
def spots(col, k=.6): return lambda v, c, n: (c * .3 + lin(col) * .7) if n[2] > .35 and noise.noise(Vector(v) * 4.2) > k * .5 else c
@K
def grunt(m):
    s = Sculpt(m, .06); s.e((0, .3, .56), (.36, .42, .34), SP); s.e((0, -.06, .46), (.22, .22, .18), SP2); h_spider(s, m, 0, -.32, .5, .25, SP); spiderlegs(s, m, SP2, PINK); s.go(1200, paint=spots(PINK)); m.ball(.05, 0, .72, .5, 0xf0ecf8, sub=1)
@K
def runner(m): # skitterling: all leg
    s = Sculpt(m, .05); c = 0xe08a3a; s.e((0, .16, .74), (.17, .26, .16), c); h_spider(s, m, 0, -.16, .76, .19, c, worried=False); spiderlegs(s, m, 0x8a4a28, 0xffd060, .74, .7, 1.15, .038, 4); s.go(950, paint=lambda v, c, n: c * (.45 if sin(v[1] * 26) > .35 and v[1] > .02 and v[2] > .6 else 1))
@K
def archer(m): # web spitter, abdomen curled over like a scorpion
    s = Sculpt(m, .06); c = 0x4aa890; s.e((0, .1, .5), (.24, .26, .2), c); s.p([(0, .3, .58), (0, .5, .82), (0, .36, 1.12)], [.18, .22, .24], c); s.p([(0, .34, 1.14), (0, .1, 1.24)], [.18, .07], 0x78d0b0); h_spider(s, m, 0, -.24, .54, .23, c); spiderlegs(s, m, 0x2a6a64, SILK, .46); s.go(1200); m.ball(.09, 0, .0, 1.25, SILK, glow=1); [m.tube([(0, .02, 1.25), (cos(a) * .14, -.08, 1.25 + sin(a) * .14)], .012, SILK, 3) for a in (0, 1.2, 2.5, 3.8, 5)]
@K
def caster(m): # brood witch: spider below, sorceress above
    s = Sculpt(m, .07); s.e((0, .3, .46), (.36, .42, .32), SP2); spiderlegs(s, m, SP2, PINK, .42, .68, .66); s.c((0, -.04, .52), (0, -.06, .96), .2, .14, 0xa04a90); [s.p([(q * .14, -.05, .94), (q * .34, -.12, .84), (q * .44, -.18, .74)], [.065, .055, .06], 0xc8b0e8) for q in (-1, 1)]; s.e((0, -.08, 1.24), (.25, .24, .25), 0xc8b0e8); s.p([(0, .06, 1.42), (0, .26, 1.2), (.04, .28, .88)], [.18, .17, .04], 0x2e2448); s.go(1400, paint=spots(PINK, .8))
    eyes(m, 0, -.27, 1.27, .068, .095, 0xe02a70, brow=0x2e2448); [m.ball(.024, q * x, -.29, z, 0xff3a5a, sub=1, glow=2, vary=0) for q in (-1, 1) for x, z in ((.05, 1.39), (.12, 1.4))]; smile(m, 0, -.32, 1.12, .1, 0x7a1a48); [m.cyl(.012, .001, .05, q * .035, -.32, 1.06, WHITE, 4, rx=pi) for q in (-1, 1)]; crown(m, 0, -.06, 1.44, .15, PINK)
    with m.at(.44, -.2, .72): staff(m, 0xb8ff60, 0x5a3a68)
@K
def brute(m): # giant tarantula
    s = Sculpt(m, .09); c = 0x8a5a48; s.e((0, .5, .86), (.6, .66, .54), c); s.e((0, -.12, .7), (.38, .38, .3), 0x5a3a38); h_spider(s, m, 0, -.52, .78, .36, c); spiderlegs(s, m, 0x5a3a38, 0xf0a060, .64, 1.08, 1.12, .1); s.go(1700, paint=lambda v, c, n: (c * .3 + lin(0xf0a060) * .7) if v[1] > .05 and sin(v[1] * 11 + 1) > .55 and n[2] > 0 else c)
    for i in range(34): a, t = m.r.uniform(0, 6.28), m.r.uniform(.1, 1.2); p = (cos(a) * sin(t) * .6, .5 + sin(a) * sin(t) * .66, .86 + cos(t) * .54); m.tube([p, (p[0] * 1.14, .5 + (p[1] - .5) * 1.14, .86 + (p[2] - .86) * 1.24)], [.018, .002], 0xd89a78, 3)
@K
def swarmer(m):
    s = Sculpt(m, .04); s.e((0, .12, .24), (.17, .19, .16), PINK); h_spider(s, m, 0, -.12, .24, .15, SP, worried=True); spiderlegs(s, m, SP2, 0xffd060, .2, .34, .32, .024, 4); s.go(650)
@K
def bomber(m): # egg sac on tiptoe
    s = Sculpt(m); c = 0xe8f0b8; legs(s, SP2, SP2, .13, .22, .045, .08); s.e((0, 0, .62), (.4, .38, .48), c); [s.e((cos(a) * .3, sin(a) * .28, .5 + b), .13, 0xc8e060) for a, b in ((-1.2, .0), (-2.4, .3), (.3, .3), (2.2, 0), (-1.9, -.12))]; s.go(850); eyes(m, 0, -.35, .74, .11, .14, 0x6a3aa0, brow=0x8a9a50, tilt=-.35); m.ball(.05, 0, -.4, .52, 0x4a2050, sz=1.3, vary=0); [m.ring(.37, .014, 0, 0, z, SILK, 18, 3, rx=x) for z, x in ((.5, .25), (.72, -.2), (.88, .1))]; fuse(m, .02, 1.12)
@K
def charger(m): # hunting spider with horns
    s = Sculpt(m, .07); c = 0xb83a5a; s.e((0, .34, .62), (.34, .48, .34), c); s.e((0, -.1, .56), (.28, .3, .24), 0x6a2440); h_spider(s, m, 0, -.42, .62, .28, c); spiderlegs(s, m, 0x6a2440, GOLD, .52, .8, .84, .07); s.go(1300, paint=lambda v, c, n: (lin(GOLD) * .9) if abs(v[0]) < .07 and v[1] > .05 and n[2] > .3 else c); [m.tube([(q * .16, -.5, .82), (q * .34, -.72, 1.0), (q * .3, -1.02, 1.0)], [.08, .06, .006], BONE, 7) for q in (-1, 1)]
@K
def boss(m): # Broodmother Xil
    s = Sculpt(m, .09); s.e((0, .62, 1.0), (.72, .8, .66), SP); s.e((0, -.1, .8), (.42, .4, .34), SP2); s.c((0, -.2, .9), (0, -.32, 1.3), .28, .2, 0xa03a7a); h_spider(s, m, 0, -.42, 1.56, .34, 0x9a88d0); [s.p([(q * .2, -.3, 1.26), (q * .52, -.44, 1.12), (q * .5, -.74, 1.02)], [.09, .07, .08], 0x9a88d0) for q in (-1, 1)]; spiderlegs(s, m, SP2, PINK, .74, 1.2, 1.3, .1); s.go(2100, paint=lambda v, c, n: (c * .2 + lin(PINK) * .8) if v[1] > .2 and noise.noise(Vector((abs(v[0]), v[1], v[2])) * 3.4) > .22 else c)
    crown(m, 0, -.38, 1.82, .22, 0xb8ff60); [m.ball(.13, x, .7 + y, 1.62 + z, 0xc8ff70, sz=1.3, glow=1) for x, y, z in ((-.2, 0, 0), (.12, .16, -.02), (.05, -.2, .02), (.34, 0, -.1))]; [m.tube([(q * .5, -.74, 1.0), (q * .46, -.94, .96), (q * .36, -1.0, .8)], [.05, .035, .004], BONE, 5) for q in (-1, 1)]

# ================= FROZEN =================
K = cast('frozen'); SN, RED, BLU, ICE = 0xf6fbff, 0xe0404e, 0x3a78c8, 0x90e4ff
def scarf(m, z, r, col=RED): m.ring(r, r * .28, 0, 0, z, col, 14, 6); m.box(.13, .06, .3, .14, -r * 1.05, z - .32, col, .02, ry=-.1); m.box(.14, .07, .05, .14, -r * 1.06, z - .32, WHITE, .01, ry=-.1)
def snowbody(s, m, col=SN, buttons=True):
    legs(s, 0x4a5a80, 0x3a3048, .13, .2, .07, .11); s.e((0, 0, .5), (.35, .33, .32), col); [m.ball(.036, 0, -.325 + abs(i - 1) * .012, .4 + i * .11, INK, sub=1) for i in range(3)] if buttons else None
def twigs(m, out=(.42, -.12, .56)):
    for q in (-1, 1):
        m.limb = (q * -.8, .6, 0); m.tube([(q * .3, 0, .6), (q * .4, -.08, .6), (q * out[0], out[1], out[2])], [.03, .028, .022], 0x7a4a30, 5); m.ball(.075, q * out[0], out[1], out[2], RED); m.limb = (0, 0, 0)
@K
def grunt(m): s = Sculpt(m); snowbody(s, m); h_snow(s, m, 0, 0, 1.02, .28); s.go(850); scarf(m, .8, .22); twigs(m); h = hand(m, 1, (.42, -.12, .56), .6); h.__enter__(); m.crystal(0, 0, .0, .72, .07, ICE, glow=True); m.cyl(.04, .04, .14, 0, 0, -.08, WOOD, 6); h.__exit__()
@K
def runner(m): # ice wolf
    s = Sculpt(m, .06); c = 0xb8dcf4; quad(s, c, SN, .27, .14, r=.055, h=.36, fr=.075); s.e((0, .06, .5), (.2, .38, .2), c); s.e((0, -.2, .58), (.25, .22, .24), SN); s.e((0, -.46, .74), (.2, .2, .18), c); s.e((0, -.64, .68), (.1, .16, .08), SN); [s.p([(q * .12, -.4, .86), (q * .17, -.36, 1.06)], [.065, .015], c) for q in (-1, 1)]; tail(s, [(0, .4, .54), (0, .62, .7), (0, .68, .92)], [.07, .12, .02], SN, .5); s.go(950)
    eyes(m, 0, -.6, .8, .05, .085, 0x2090ff, brow=0x5a88b0); m.ball(.035, 0, -.8, .71, INK, sub=1); [m.crystal(x, y, .64, h, .05, ICE, rx=.4, glow=True) for x, y, h in ((0, 0, .3), (0, .16, .24), (.08, -.12, .24), (-.08, -.12, .24))]; [m.cyl(.014, .001, .07, q * .05, -.74, .58, WHITE, 4, rx=pi) for q in (-1, 1)]
@K
def archer(m): s = Sculpt(m); snowbody(s, m); h_snow(s, m, 0, 0, 1.02, .28, hat=False); s.go(850); scarf(m, .8, .22, BLU); twigs(m); m.lathe([(.3, 0), (.32, .06), (.27, .2), (.1, .34)], 0, .02, 1.14, BLU, 12); m.ring(.3, .05, 0, .02, 1.16, SN, 14, 5); m.ball(.08, 0, .02, 1.5, SN); quiver(m, BLU, ICE); h = hand(m, 1, (.42, -.12, .56), .6, rx=0); h.__enter__(); bow(m, 0x70c8f0); h.__exit__()
@K
def caster(m): # frost witch
    s = Sculpt(m); robe(s, 0x3a68b8, SN, .95, skin=0xc8e4ff); s.e((0, -.02, 1.12), (.28, .27, .28), 0xc8e4ff); s.p([(0, .1, 1.24), (-.2, .16, 1.0), (-.24, .1, .7)], [.18, .15, .04], SN); s.p([(0, .1, 1.24), (.2, .16, 1.0), (.24, .1, .7)], [.18, .15, .04], SN); s.p([(0, -.26, 1.12), (0, -.36, 1.06)], [.05, .035], 0xa8d0f8); s.go(1100); eyes(m, 0, -.24, 1.16, .075, .1, 0x30a0ff, brow=0x7aa8d8); smile(m, 0, -.27, .98, .13, 0x3a5a98); witchhat(m, 0, .02, 1.3, .28, 0x3a68b8, SN, ICE)
    with hand(m, 1, (.43, -.18, .55), rx=0): staff(m, ICE, 0x7a98c0); [m.crystal(cos(a) * .05, sin(a) * .05, .74, .3, .05, ICE, rx=sin(a) * .6, ry=cos(a) * .6, glow=True) for a in (0, 2.1, 4.2)]
@K
def brute(m): # yeti
    s = Sculpt(m, .1); F = 0xe8f2fc; sk = 0x7ab0dc; legs(s, F, sk, .28, .4, .17, .22); s.e((0, .02, .9), (.6, .48, .54), F); s.e((0, .08, 1.22), (.64, .4, .3), F); arms(s, F, sk, (.6, 0, 1.24), (.9, -.24, .56), .19, .24, bend=(.92, .06, .92)); s.e((0, -.28, 1.42), (.34, .3, .32), F); s.e((0, -.46, 1.38), (.23, .16, .22), sk); s.p([(0, -.6, 1.36), (0, -.66, 1.33)], .055, 0x5a90c0); s.go(1700)
    eyes(m, 0, -.58, 1.46, .06, .1, 0x2050a0, brow=0xd0e4f8); mouth(m, 0, -.58, 1.24, .28, .45, 4); [m.tube([(q * .26, -.2, 1.62), (q * .5, -.18, 1.72), (q * .52, -.26, 1.98)], [.08, .06, .006], 0x5a88b0, 7) for q in (-1, 1)]
    for i in range(46): a = m.r.uniform(0, 6.28); z = m.r.uniform(.6, 1.3); R = .56 * math.sqrt(max(.1, 1 - ((z - .95) / .7) ** 2)); m.tube([(cos(a) * R, sin(a) * R * .82, z), (cos(a) * R * 1.12, sin(a) * R * .95, z - .16)], [.07, .004], F, 4)
    m.box(.2, .03, .07, .26, -.5, .92, 0xf0b0a0, .01, ry=.7); m.box(.2, .03, .07, .26, -.505, .92, 0xf0b0a0, .01, ry=-.7)
@K
def swarmer(m): # ice mite: a snowball with opinions
    s = Sculpt(m, .04); s.e((0, 0, .27), .22, SN); legs(s, SN, BLU, .1, .1, .035, .07); s.go(420); eyes(m, 0, -.18, .32, .08, .09, 0x2090ff, brow=0x5a88b0); m.tube([(0, -.2, .26), (.02, -.36, .27)], [.035, .004], 0xff8a28, 6); [m.crystal(x, .02, .42, h, .045, ICE, ry=x * 3, glow=True) for x, h in ((-.09, .18), (0, .26), (.09, .18))]
@K
def bomber(m): s = Sculpt(m); legs(s, 0x4a80b0, 0x3a5a80, .16, .2, .07, .11); s.e((0, 0, .58), (.42, .4, .42), 0x9adcf8); s.e((0, 0, .9), (.3, .28, .14), SN); s.go(700); eyes(m, 0, -.35, .66, .12, .16, 0x2060c0, brow=0x4a80b0, tilt=-.35); mouth(m, 0, -.4, .44, .2, .5, 2, False); blush(m, 0, -.36, .5, .26); [m.crystal(cos(a) * .32, sin(a) * .3, .5, .42, .06, ICE, rx=-sin(a) * 1.1, ry=cos(a) * 1.1, glow=True) for a in (.3, 1.3, 2.2, 3.0, 4.1, 5.3)]; fuse(m, .04, 1.08)
@K
def charger(m): # glacial ram
    s = Sculpt(m, .08); W = 0xf0f6fc; sk = 0x6a88b0; quad(s, sk, 0x3a4a68, .32, .2, r=.07, h=.36, fr=.09); [s.e((x, y, z), r, W) for x, y, z, r in ((0, .05, .7, .4), (.2, .3, .7, .26), (-.2, .3, .7, .26), (.22, -.15, .74, .26), (-.22, -.15, .74, .26), (0, .1, .95, .26), (0, .42, .72, .24))]; s.e((0, -.52, .86), (.22, .26, .22), sk); s.e((0, -.72, .76), (.15, .15, .12), 0x8aa8cc); s.go(1200); eyes(m, 0, -.7, .94, .058, .1, 0xffa020, brow=0x3a4a68)
    for q in (-1, 1): m.tube([(q * (.16 + .22 * math.sqrt(i / 9)), -.46 + .17 * cos(i * .62), .98 + .17 * sin(i * .62) - i * .012) for i in range(10)], [.1 - i * .0095 for i in range(10)], ICE, 7, smooth=False); m.ball(.022, q * .05, -.87, .78, INK, sub=1)
@K
def boss(m): # Frost Lich Vaelith
    s = Sculpt(m, .07); s.c((0, .02, .24), (0, 0, 1.1), .58, .28, 0x2e5aa8); s.e((0, .02, .1), (.68, .62, .13), 0xa8d8f8); [s.p([(q * .28, 0, 1.12), (q * .56, -.06, .96), (q * .66, -.24, .84)], [.13, .14, .2], 0x2e5aa8) for q in (-1, 1)]; [s.e((q * .67, -.32, .82), .1, BONE) for q in (-1, 1)]; h_skull(s, m, 0, -.06, 1.5, .35, eye=ICE); s.go(1700)
    for i in range(9): a = (i - 4) / 4; m.crystal(a * .32, .04, 1.7 - abs(a) * .1, .62 - abs(a) * .3, .075, ICE, ry=a * .6, glow=True)
    m.lathe([(.36, 0), (.38, .12)], 0, -.02, 1.64, 0xd8ecfc, 14); pauldron(m, .42, 1.2, .2, 0xd8ecfc); [m.crystal(q * .46, 0, 1.28, .42, .07, ICE, ry=q * .5, glow=True) for q in (-1, 1)]; b = Sculpt(m, .05); b.p([(0, -.36, 1.24), (.02, -.44, .96), (0, -.44, .7)], [.15, .13, .02], SN); b.go(220); cape(m, 0x6ab0e8, 1.1, 1.1, 1.24, .36, SN)
    with m.at(.67, -.36, .8): staff(m, ICE, 0xa8c8e8, 1.6); [m.crystal(cos(a) * .08, sin(a) * .08, 1.06, .5, .07, ICE, rx=-sin(a) * .5, ry=cos(a) * .5, glow=True) for a in (0, 1.57, 3.14, 4.71)]

# ================= HELL =================
K = cast('hell'); IMP, IMP2, CH, LAV = 0xe8483a, 0xb02a30, 0x43303c, 0xffa020
def fork(m, h=.9): m.cyl(.025, .025, h, 0, 0, -.35, 0x5a3a30, 6); m.tube([(-.14, 0, h - .22), (-.13, 0, h - .34), (0, 0, h - .38), (.13, 0, h - .34), (.14, 0, h - .22)], .024, GOLD, 5); [m.cyl(.03, .002, .2, x, 0, h - .26, GOLD, 5) for x in (-.14, 0, .14)]
def wings(m, z, s, col, y=.2, bone=0x5a1a24):
    for q in (-1, 1): m.plate([(q * .08, z), (q * .5 * s, z + .5 * s), (q * .92 * s, z + .34 * s), (q * .76 * s, z + .06 * s), (q * .54 * s, z + .08 * s), (q * .42 * s, z - .16 * s), (q * .24 * s, z - .04 * s)], y, y + .025, col); m.tube([(q * .08, y, z), (q * .5 * s, y, z + .5 * s), (q * .92 * s, y, z + .34 * s)], [.045 * s, .04 * s, .008], bone, 5); m.tube([(q * .5 * s, y, z + .5 * s), (q * .76 * s, y, z + .06 * s)], [.025 * s, .005], bone, 4); m.tube([(q * .5 * s, y, z + .5 * s), (q * .42 * s, y, z - .16 * s)], [.025 * s, .005], bone, 4)
def soldier(m, r=.29, armor=CH):
    s = Sculpt(m); legs(s, IMP, IMP2, .13, .3, .075, .1); s.e((0, 0, .54), (.26, .21, .26), IMP); arms(s, IMP, IMP, (.24, 0, .7)); h_imp(s, m, 0, -.03, 1.04, r); tail(s, [(0, .2, .42), (0, .44, .36), (.05, .6, .56)], [.05, .035, .02], IMP, .4); s.go(1150); m.plate([(-.03, .52), (.14, .5), (.05, .72)], .58, .61, IMP2); m.box(.42, .34, .2, 0, 0, .28, armor, .05, taper=.85)
@K
def grunt(m):
    soldier(m); m.box(.4, .32, .26, 0, 0, .5, 0x8a4a3a, .06); m.box(.12, .04, .12, 0, -.17, .58, GOLD, .02); pauldron(m, .27, .74, .1, 0x8a4a3a, GOLD)
    with hand(m, rx=.15): fork(m)
@K
def runner(m): # hellhound
    s = Sculpt(m, .06); c = 0x5a3038; quad(s, c, 0x2c1a24, .28, .15, r=.06, h=.36, fr=.08); s.e((0, .04, .52), (.21, .4, .2), c); s.e((0, -.22, .58), (.25, .22, .23), c); s.e((0, -.48, .72), (.21, .21, .18), c); s.e((0, -.67, .66), (.12, .16, .09), 0x7a4048); [s.p([(q * .13, -.4, .84), (q * .24, -.3, 1.0)], [.06, .015], c) for q in (-1, 1)]; tail(s, [(0, .42, .56), (0, .62, .7), (0, .64, .86)], [.05, .035, .02], c, .5); s.go(950, paint=lambda v, k, n: lin(LAV) * 1.1 if abs(noise.noise(Vector(v) * 4)) < .035 and v[2] > .3 else k)
    eyes(m, 0, -.63, .78, .052, .09, glow=0xffc030); m.ball(.036, 0, -.84, .68, INK, sub=1); mouth(m, 0, -.76, .57, .16, .4, 3); [m.cyl(.07, .002, .26 - i * .02, 0, -.3 + i * .15, .76 - i * .02, LAV if i % 2 else 0xff5a18, 5, rx=-.5, glow=1) for i in range(5)]; m.cyl(.06, .002, .22, 0, .66, .84, LAV, 5, glow=1)
@K
def archer(m): # flame spitter, cheeks full of fire
    s = Sculpt(m); c = 0xf07a30; legs(s, c, 0x9a3a20, .13, .26, .075, .11); s.e((0, .02, .5), (.27, .24, .27), c); s.e((0, -.1, .44), (.2, .17, .2), 0xffd080); arms(s, c, c, (.25, 0, .62), (.36, -.12, .44)); s.e((0, -.04, .98), (.31, .29, .26), c); [s.e((q * .2, -.18, .88), .16, 0xffa050) for q in (-1, 1)]; s.p([(0, -.28, .9), (0, -.4, .92)], [.1, .09], 0xb84a28); tail(s, [(0, .24, .4), (0, .5, .32), (0, .7, .4)], [.1, .07, .02], c, .4); s.go(1150)
    eyes(m, 0, -.24, 1.1, .078, .13, 0xa02010, 0xfff0a0, brow=0x9a3a20); m.ball(.06, 0, -.47, .92, 0xffd860, sub=2, glow=1); m.cyl(.05, .004, .18, 0, -.5, .83, 0xff7a20, 6, rx=pi / 2, glow=1); [m.cyl(.045, .002, .2, 0, .02 + i * .1, 1.2 - i * .1, 0x9a3a20, 5, rx=-.4 - i * .3) for i in range(4)]
@K
def caster(m): # pyre cultist
    s = Sculpt(m); robe(s, 0x7a1c30, GOLD, skin=IMP); s.e((0, .02, 1.12), (.32, .31, .34), 0x7a1c30); s.p([(0, .12, 1.36), (0, .28, 1.4), (0, .36, 1.24)], [.14, .08, .02], 0x7a1c30); s.cut((0, -.34, 1.08), (.23, .24, .24), 0x1a0a14); s.go(950); eyes(m, 0, -.17, 1.1, .055, .09, glow=0xffb030); [m.tube([(q * .2, 0, 1.36), (q * .4, 0, 1.46), (q * .42, -.06, 1.68)], [.055, .04, .005], BONE, 6) for q in (-1, 1)]; m.cyl(.09, .09, .03, 0, -.27, .72, GOLD, 5, rx=pi / 2); th.fire(m, -.43, -.16, .6, .42)
    with hand(m, 1, (.43, -.18, .55), rx=0): staff(m, 0xff8020, 0x4a2a2a); th.fire(m, 0, 0, .82, .4)
@K
def brute(m): # pit fiend
    s = Sculpt(m, .1); legs(s, IMP2, CH, .28, .46, .15, .19); s.e((0, .02, .92), (.5, .4, .5), IMP); s.e((0, -.04, 1.24), (.62, .4, .28), IMP); arms(s, IMP, IMP, (.6, 0, 1.28), (.86, -.24, .62), .16, .24, bend=(.9, .06, .98)); h_imp(s, m, 0, -.26, 1.54, .28); tail(s, [(0, .36, .7), (0, .7, .5), (.1, .9, .7)], [.12, .08, .03], IMP, .4); s.go(1700); wings(m, 1.2, 1.15, 0xff8a40, .34); m.box(.86, .7, .26, 0, 0, .44, CH, .07, taper=.9); m.cyl(.13, .13, .05, 0, -.36, .55, GOLD, 10, rx=pi / 2); [m.ring(.18, .045, q * .87, -.2, .76, GOLD, 12, 5, rx=.3) for q in (-1, 1)]
    [m.tube([(q * .06, -.4, .9 + i * .1), (q * .2, -.37, .92 + i * .1)], .018, LAV, 4, glow=1) for q in (-1, 1) for i in range(3)]
@K
def swarmer(m): # ember imp
    s = Sculpt(m, .05); c = 0xff7a30; legs(s, c, 0xc04018, .08, .13, .04, .06); s.e((0, 0, .32), (.2, .19, .2), c); arms(s, c, c, (.17, 0, .32), (.27, -.08, .26), .03, .045); s.go(480); eyes(m, 0, -.15, .38, .085, .09, 0xb02010, 0xfff0a0, brow=0xa03010); mouth(m, 0, -.18, .24, .16, .5, 3); [m.tube([(q * .1, 0, .46), (q * .18, 0, .58)], [.04, .004], CH, 5) for q in (-1, 1)]; [m.cyl(.055, .002, h, x, .04, .46, k, 5, glow=1) for x, h, k in ((0, .28, LAV), (.07, .18, 0xff5a18), (-.07, .18, 0xff5a18))]; wings(m, .36, .4, 0xffb060, .14)
@K
def bomber(m): # magma bloat
    s = Sculpt(m); legs(s, CH, CH, .16, .2, .08, .12); s.e((0, 0, .58), (.44, .42, .43), 0x5a3844); s.go(900, paint=lambda v, k, n: lin(0xff8a20) * 1.15 if abs(noise.noise(Vector(v) * 3.2)) < .06 and v[2] > .25 else k); eyes(m, 0, -.37, .68, .12, .16, 0xc03010, 0xfff0b0, brow=0x2c1a24, tilt=-.35); mouth(m, 0, -.4, .44, .24, .55, 3, dark=0xff9a20); fuse(m, .04, 1.03); [m.tube([(q * .3, 0, .86), (q * .42, 0, 1.02)], [.07, .006], CH, 6) for q in (-1, 1)]
@K
def charger(m): # infernal bull
    s = Sculpt(m, .09); c = 0x8a2c34; quad(s, c, 0x2c1a24, .36, .24, r=.09, h=.4, fr=.11); s.e((0, .12, .72), (.38, .54, .36), c); s.e((0, -.22, .86), (.42, .36, .38), 0xa83a3a); s.e((0, -.62, .86), (.27, .27, .25), c); s.e((0, -.86, .74), (.2, .14, .15), 0xd87a60); tail(s, [(0, .62, .8), (0, .84, .66), (0, .86, .42)], [.04, .03, .05], c, .5); s.go(1250, paint=lambda v, k, n: lin(LAV) if abs(noise.noise(Vector(v) * 3.4)) < .03 and v[1] > -.4 else k)
    eyes(m, 0, -.82, .96, .062, .13, glow=0xffc030, brow=0x3a141c); [(m.tube([(q * .22, -.6, 1.02), (q * .5, -.62, 1.1), (q * .56, -.86, 1.3)], [.095, .08, .008], BONE, 7), m.ball(.03, q * .08, -1.0, .77, INK, sub=1)) for q in (-1, 1)]; m.ring(.08, .02, 0, -1.02, .66, GOLD, 12, 5, rx=pi / 2 - .3); [m.cyl(.09, .003, .32 - i * .03, 0, -.34 + i * .16, 1.16 - i * .07, LAV if i % 2 else 0xff5a18, 5, rx=-.5, glow=1) for i in range(5)]
@K
def boss(m): # Azgaroth
    s = Sculpt(m, .1); c = 0x6a2838; legs(s, c, 0x2c1a24, .3, .5, .17, .2); s.e((0, .02, .98), (.54, .42, .52), c); s.e((0, -.04, 1.32), (.7, .42, .3), c); arms(s, c, c, (.68, 0, 1.36), (.96, -.26, .66), .19, .25, bend=(1.0, .06, 1.04)); h_imp(s, m, 0, -.28, 1.68, .33, 0xa03038); tail(s, [(0, .4, .74), (0, .82, .5), (.1, 1.06, .78)], [.15, .1, .03], c, .4); s.go(2000, paint=lambda v, k, n: lin(0xff8a20) * 1.15 if abs(noise.noise(Vector(v) * 3)) < .032 else k)
    wings(m, 1.32, 1.6, 0xff7a30, .38, 0x3a141c); pauldron(m, .68, 1.5, .24, GOLD, BONE); m.box(.96, .78, .3, 0, 0, .46, CH, .08, taper=.9); th.face(m, GOLD, 0x3a1410, 0xff8020, .22, False, -.44, .46); [th.fire(m, x, .05, 1.92 - abs(x) * .3, .55 - abs(x)) for x in (0, -.16, .16)]; m.ball(.15, 0, -.42, 1.12, LAV, sy=.5, glow=1)
    with hand(m, 1, (.96, -.26, .66), 1.36, rx=.35): m.cyl(.055, .055, 1.25, 0, 0, -.35, 0x4a2a2a, 7); [m.plate([(q * .04, .62), (q * .5, .46), (q * .56, .8), (q * .46, 1.1), (q * .04, .92)], -.03, .03, STEEL) for q in (-1, 1)]; [m.tube([(q * .5, 0, .48), (q * .56, 0, .8), (q * .46, 0, 1.08)], .025, LAV, 4, glow=1) for q in (-1, 1)]

# ================= STORM =================
K = cast('storm'); CR, BR, NV, CYN = 0xe0d0a8, 0xd08848, 0x4a5c88, 0x60f0ff
def botlegs(m, w=.14, h=.3, col=NV):
    for q in (-1, 1): m.limb = (q, h, 0); m.cyl(.06, .055, h - .06, q * w, 0, .08, 0x8a94a8, 8); m.ball(.075, q * w, 0, h, BR); m.box(.19, .27, .11, q * w, -.04, 0, col, .035); m.limb = (0, 0, 0)
def botarms(m, sh=(.3, 0, .72), out=(.42, -.12, .44), r=.045, claw=True):
    for q in (-1, 1): m.limb = (q * -.8, sh[2], 0); m.ball(r * 1.9, q * sh[0], 0, sh[2], BR); m.tube([(q * sh[0], 0, sh[2]), (q * (out[0] + .02), .02, (sh[2] + out[2]) / 2), (q * out[0], out[1], out[2])], r, 0x8a94a8, 8); m.ball(r * 1.8, q * out[0], out[1], out[2], CR); m.limb = (0, 0, 0)
@K
def grunt(m): # clockwork guard
    s = None; botlegs(m); m.lathe([(.2, .28), (.29, .36), (.3, .62), (.22, .78)], 0, 0, 0, CR, 12, bev=0); m.ring(.295, .03, 0, 0, .46, BR, 16, 5); th.dial(m, 0, -.28, .6, .12); botarms(m); h_robot(s, m, 0, 0, 1.08, .25, CR); m.lathe([(.29, 0), (.3, .05), (.12, .2), (.03, .24)], 0, 0, 1.24, NV, 12); th.gear(m, .13, .05, BR, 0, .36, .6, pi / 2, 0, 8); m.box(.04, .12, .04, 0, .3, .58, 0x8a94a8, 0)
    with hand(m): m.box(.075, .05, .5, 0, 0, -.05, 0xb8c2d4, .015); m.ring(.11, .04, 0, 0, .54, 0xb8c2d4, 10, 5, rx=pi / 2, rz=0, arc=.8)
@K
def runner(m): # spark drone
    m.ball(.27, 0, 0, .78, CR, sz=.85, sub=3); m.ring(.27, .035, 0, 0, .78, BR, 18, 6); m.ball(.15, 0, -.19, .8, 0x1c2840, sy=.5); m.ball(.1, 0, -.25, .8, CYN, sy=.4, glow=2, vary=0); m.ball(.03, -.03, -.29, .84, WHITE, sub=1, glow=2, vary=0); m.cyl(.03, .03, .16, 0, 0, .98, 0x8a94a8, 6)
    for i in range(4): a = i * pi / 2 + .4; m.box(.36, .085, .02, cos(a) * .24, sin(a) * .24, 1.14, 0xb8c2d4, .005, rz=a, rx=.2)
    m.ball(.05, 0, 0, 1.17, BR); [m.tube([(q * .16, 0, .62), (q * .22, -.06, .46), (q * .12, -.1, .38)], [.03, .025, .01], 0x8a94a8, 5) for q in (-1, 1)]; m.tube([(-.1, -.1, .4), (-.02, -.1, .46), (.03, -.1, .36), (.1, -.1, .4)], .013, CYN, 3, glow=1)
@K
def archer(m): # tesla turret on three legs
    for i in range(3): a = i * 2.094 + pi / 2; m.limb = ((-1) ** i * .6, .42, 0); m.tube([(cos(a) * .12, sin(a) * .12, .42), (cos(a) * .34, sin(a) * .34, .36), (cos(a) * .4, sin(a) * .4, .04)], [.05, .045, .03], 0x8a94a8, 6); m.ball(.065, cos(a) * .4, sin(a) * .4, .05, BR); m.limb = (0, 0, 0)
    m.lathe([(.14, .34), (.27, .42), (.28, .66), (.16, .76)], 0, 0, 0, NV, 12); m.ring(.28, .03, 0, 0, .54, BR, 16, 5); [m.ball(.07, q * .12, -.24, .56, CYN, sy=.4, sz=1.3, glow=2, vary=0) for q in (-1, 1)]; m.box(.3, .05, .05, 0, -.26, .66, 0x2c3858, .01); m.cyl(.07, .06, .5, 0, 0, .74, NV, 8); [m.ring(.105, .026, 0, 0, .82 + i * .075, BR, 12, 5) for i in range(6)]; m.ring(.15, .06, 0, 0, 1.3, 0xc8d0e0, 14, 7); m.ball(.13, 0, 0, 1.42, CYN, glow=1); [m.tube([(0, 0, 1.42), (cos(a) * .12, sin(a) * .1, 1.55), (cos(a) * .2, sin(a) * .1, 1.48), (cos(a) * .28, sin(a) * .1, 1.58)], [.018, .015, .012, .002], CYN, 3, glow=1) for a in (.3, 2.6, 4.6)]
@K
def caster(m): # storm mage: a coil in a robe
    s = Sculpt(m); robe(s, 0x4058a8, BR, skin=CR); s.go(650); h_robot(None, m, 0, -.02, 1.1, .23, CR); witchhat(m, 0, .02, 1.28, .27, 0x4058a8, BR, CYN); [m.box(.05, .03, .16, 0 + x, -.36 + abs(x) * .3, .5 + y, YE_, .005, ry=.5 * r, glow=1) for x, y, r in ((.03, .1, 1), (-.02, 0, -1), (.03, -.1, 1))]
    with hand(m, 1, (.43, -.18, .55), rx=0): m.cyl(.03, .03, 1.2, 0, 0, -.55, 0x8a94a8, 7); [m.ring(.08, .02, 0, 0, .5 + i * .07, BR, 10, 4) for i in range(4)]; m.ball(.11, 0, 0, .84, CYN, glow=1)
YE_ = 0xffe050
@K
def brute(m): # iron colossus with a furnace for a belly
    for q in (-1, 1): m.limb = (q, .44, 0); m.cyl(.13, .12, .36, q * .28, 0, .12, 0x8a94a8, 9); m.box(.34, .46, .18, q * .29, -.05, 0, NV, .05); m.limb = (0, 0, 0)
    m.lathe([(.36, .4), (.58, .54), (.62, .94), (.5, 1.22), (.3, 1.32)], 0, 0, 0, CR, 16); [m.ring(R, .045, 0, 0, z, BR, 20, 6) for R, z in ((.6, .58), (.62, .98))]; m.cyl(.28, .28, .1, 0, -.6, .74, BR, 14, rx=pi / 2); m.cyl(.22, .22, .12, 0, -.61, .74, 0xff8a28, 14, rx=pi / 2, glow=1); [m.box(.03, .05, .42, x, -.68, .55, 0x3a3040, .005) for x in (-.12, 0, .12)]; [m.ball(.035, cos(a) * .61, sin(a) * .61, .78, BR, sub=1) for a in [i * .5 for i in range(13)]]
    for q in (-1, 1): m.limb = (q * -.7, 1.18, 0); m.ball(.22, q * .64, 0, 1.18, NV); m.ring(.21, .04, q * .66, 0, 1.18, BR, 14, 5, ry=pi / 2); m.tube([(q * .72, 0, 1.12), (q * .92, .04, .88), (q * .9, -.2, .62)], [.1, .1, .1], 0x8a94a8, 9); m.ball(.25, q * .9, -.24, .54, CR); m.ring(.22, .05, q * .9, -.22, .66, BR, 14, 5); m.limb = (0, 0, 0)
    h_robot(None, m, 0, -.24, 1.46, .24, CR); [m.lathe([(.07, 0), (.06, .3), (.1, .36)], q * .3, .3, 1.16, NV, 8) for q in (-1, 1)]
@K
def swarmer(m): m.ball(.18, 0, 0, .27, BR, sub=2); m.ring(.18, .028, 0, 0, .27, CR, 14, 5); m.ball(.12, 0, -.12, .3, 0x1c2840, sy=.6); m.ball(.075, 0, -.18, .3, CYN, sy=.4, glow=2, vary=0); [(setattr(m, 'limb', (q * (-1) ** i, .22, 0)), m.tube([(q * .12, (i - 1) * .1, .22), (q * .3, (i - 1) * .16, .3), (q * .36, (i - 1) * .2, .01)], [.024, .02, .008], 0x8a94a8, 5), setattr(m, 'limb', (0, 0, 0))) for q in (-1, 1) for i in range(3)]; [m.tube([(q * .06, 0, .42), (q * .12, -.04, .56)], .012, 0x8a94a8, 4) for q in (-1, 1)]; [m.ball(.035, q * .12, -.04, .58, YE_, sub=1, glow=1) for q in (-1, 1)]
@K
def bomber(m): # overloaded core
    botlegs(m, .16, .22); m.ball(.38, 0, 0, .6, CYN, sub=3, glow=1); [m.ring(.4, .045, 0, 0, .6, BR, 22, 6, rx=a, ry=b) for a, b in ((0, 0), (pi / 2, 0), (pi / 2, pi / 2))]; m.box(.5, .1, .3, 0, -.38, .5, CR, .05); eyes(m, 0, -.42, .7, .1, .13, 0x2060c0, brow=BR, tilt=-.35); [m.box(.05, .03, .08, -.12 + i * .08, -.44, .5 + .02 * (i % 2), 0x4a4050, 0) for i in range(4)]; m.box(.16, .16, .1, 0, 0, .98, BR, .03); fuse(m, .03, 1.08)
@K
def charger(m): # thunder rhino
    for i, (qx, qy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): m.limb = (qx * qy, .4, qy * .36); m.cyl(.09, .08, .3, qx * .24, qy * .36, .1, 0x8a94a8, 8); m.box(.2, .24, .11, qx * .24, qy * .36 - .02, 0, NV, .03); m.limb = (0, 0, 0)
    m.box(.66, 1.05, .52, 0, .08, .4, CR, .14); m.box(.7, .1, .56, 0, -.2, .38, BR, .04); m.box(.7, .1, .56, 0, .36, .38, BR, .04); m.box(.46, .44, .42, 0, -.64, .48, CR, .1); m.box(.4, .06, .14, 0, -.86, .68, 0x1c2840, .03); [m.ball(.05, q * .11, -.89, .75, 0xff6040, sy=.5, sz=1.2, glow=2, vary=0) for q in (-1, 1)]; m.lathe([(.12, 0), (.09, .2), (.005, .55)], 0, -.82, .6, BR, 9, rx=.9); m.lathe([(.07, 0), (.005, .26)], 0, -.72, .88, BR, 8, rx=.5); [m.cyl(.045, .045, .3, q * .2, .48, .9, NV, 8) for q in (-1, 1)]; [th.coil(m, 0, y, .9, .3) for y in (-.02, .22)]; [m.cyl(.16, .16, .05, q * .36, .08, .6, 0xb8c2d4, 10, ry=pi / 2) for q in (-1, 1)]
@K
def boss(m): # the Storm Engine
    for q in (-1, 1): m.limb = (q, .5, 0); m.cyl(.15, .14, .42, q * .32, 0, .14, 0x8a94a8, 10); m.box(.4, .54, .2, q * .33, -.06, 0, NV, .06); m.ring(.16, .045, q * .32, 0, .44, BR, 14, 5); m.limb = (0, 0, 0)
    m.lathe([(.4, .46), (.66, .62), (.72, 1.06), (.6, 1.36), (.34, 1.46)], 0, 0, 0, NV, 18); [m.ring(R, .05, 0, 0, z, BR, 24, 6) for R, z in ((.68, .66), (.73, 1.08))]; m.ball(.3, 0, -.52, .88, CYN, sub=3, glow=1); m.ring(.31, .06, 0, -.62, .88, BR, 20, 6, rx=pi / 2); [m.tube([(0, -.8, .88), (cos(a) * .14, -.84, .88 + sin(a) * .14), (cos(a + .4) * .27, -.74, .88 + sin(a + .4) * .27)], .014, WHITE, 3, glow=1) for a in (0, 1.6, 3, 4.6)]
    for q in (-1, 1): m.limb = (q * -.7, 1.3, 0); m.ball(.26, q * .76, 0, 1.3, CR); m.ring(.25, .05, q * .78, 0, 1.3, BR, 16, 5, ry=pi / 2); m.tube([(q * .86, 0, 1.24), (q * 1.08, .04, .98), (q * 1.04, -.22, .68)], .12, 0x8a94a8, 9); m.ball(.28, q * 1.04, -.26, .6, CR); m.ring(.25, .055, q * 1.04, -.24, .74, BR, 16, 5); m.limb = (0, 0, 0); th.coil(m, q * .42, .26, 1.32, .62)
    h_robot(None, m, 0, -.26, 1.66, .3, CR); crown(m, 0, -.22, 1.9, .26, CYN); th.gear(m, .42, .1, BR, 0, .62, 1.0, pi / 2, 0, 12)

# ================= SWAMP =================
K = cast('swamp'); ZOM, ZOM2, MUD, TOX = 0x9cc0a0, 0x6a8a78, 0x7a5a48, 0xd0f050
@K
def grunt(m): # plague zombie, arms out
    s = Sculpt(m); legs(s, 0x5a6a90, 0x5a4a48, .13, .3, .08, .11); s.e((0, .02, .56), (.27, .22, .28), 0xb85a6a); s.e((.06, -.1, .42), (.18, .14, .14), ZOM)
    for q in (-1, 1): s.limb = (q * -.35, .74, 0); s.p([(q * .25, 0, .74), (q * .3, -.24, .74 + q * .03), (q * .27, -.46, .72 + q * .04)], [.08, .065, .06], ZOM); s.e((q * .27, -.54, .7 + q * .04), (.075, .09, .06), ZOM)
    s.limb = (0, 0, 0); h_zombie(s, m, 0, -.04, 1.06, .3); s.go(1200); [m.box(.05, .03, .1, x, -.2, z, 0x7a2a40, 0) for x, z in ((-.14, .3), (.0, .28), (.13, .31))]; m.box(.1, .03, .1, -.13, -.2, .6, 0x5a6a90, .01, ry=.2)
@K
def runner(m): # rot rat
    s = Sculpt(m, .06); c = 0x9a8488; quad(s, c, 0xf0a0a8, .24, .13, r=.045, h=.26, fr=.065); s.e((0, .1, .42), (.22, .36, .22), c); s.e((0, -.28, .46), (.18, .22, .16), c); s.p([(0, -.42, .44), (0, -.64, .38)], [.1, .045], c); [s.e((q * .15, -.2, .64), (.11, .05, .12), 0xf0a0a8) for q in (-1, 1)]; tail(s, [(0, .42, .4), (.06, .66, .3), (-.05, .88, .38), (0, 1.06, .56)], [.05, .035, .025, .01], 0xf0a0a8, .5); s.go(950, paint=lambda v, k, n: lin(0xb8d870) * .9 if noise.noise(Vector(v) * 4.6) > .34 else k); eyes(m, 0, -.44, .54, .052, .08, glow=0xd0ff40); m.ball(.04, 0, -.7, .38, 0xff7a90, sub=1); [m.box(.03, .02, .08, q * .02, -.64, .27, WHITE, .004) for q in (-1, 1)]; [m.tube([(q * .04, -.62, .38), (q * .22, -.66, .38 + k)], .005, 0x4a3a40, 3) for q in (-1, 1) for k in (-.04, .04)]
@K
def archer(m): # bile spitter: a very sick toad
    s = Sculpt(m, .07); c = 0x8ab050; [s.e((q * .27, .08, .26), (.16, .22, .2), c) for q in (-1, 1)]; [(setattr(s, 'limb', (q, .3, 0)), s.e((q * .3, -.16, .06), (.12, .17, .06), 0x6a8a3a)) for q in (-1, 1)]; s.limb = (0, 0, 0); s.e((0, .04, .46), (.34, .34, .32), c); s.e((0, -.16, .4), (.28, .22, .24), 0xe8e8a0); s.e((0, -.08, .74), (.34, .28, .2), c); [s.e((q * .2, -.1, .94), .12, c) for q in (-1, 1)]; s.go(1100, paint=spots(0xc86ac8, .75)); [(m.ball(.095, q * .2, -.17, .96, TOX, sy=.7, glow=2, vary=0), m.box(.12, .02, .03, q * .2, -.24, .95, INK, .005, glow=2)) for q in (-1, 1)]; m.ball(.2, 0, -.3, .7, 0x3a2430, sy=.35, sz=.4, vary=0); m.ball(.07, 0, -.37, .68, TOX, sub=2, glow=1); m.tube([(.04, -.38, .66), (.05, -.42, .5), (.05, -.4, .4)], [.03, .022, .01], TOX, 5, glow=1)
@K
def caster(m): # plague doctor
    s = Sculpt(m); robe(s, 0x3e3450, 0x8a5a48, 1.0, skin=0x6a4a40); s.e((0, 0, 1.12), (.27, .27, .28), 0x4a3e60); s.go(800); m.ball(.25, 0, -.05, 1.12, 0xf0e0c0, sy=.95); m.tube([(0, -.24, 1.1), (0, -.44, 1.05), (0, -.62, .92)], [.12, .08, .012], 0xf0e0c0, 8); [(m.cyl(.09, .09, .05, q * .11, -.28, 1.16, GOLD, 12, rx=pi / 2, rz=q * .3), m.ball(.07, q * .115, -.3, 1.18, TOX, sy=.5, glow=2, vary=0)) for q in (-1, 1)]
    m.lathe([(.44, 0), (.46, .03), (.27, .06), (.26, .34), (.22, .36)], 0, .02, 1.3, 0x2c2438, 16); m.lathe([(.275, .06), (.27, .14)], 0, .02, 1.3, 0xa83a48, 16); m.box(.16, .12, .16, -.3, -.12, .26, 0x8a5a38, .03); m.cyl(.05, .05, .14, -.43, -.18, .56, TOX, 7, glow=1)
    with hand(m, 1, (.43, -.18, .55), rx=0): staff(m, TOX, 0x5a4438); [m.tube([(cos(i * .7) * .06, sin(i * .7) * .06, .05 + i * .06), (cos(i * .7 + .7) * .06, sin(i * .7 + .7) * .06, .11 + i * .06)], .02, 0x5a9a48, 4) for i in range(9)]
@K
def brute(m): # abomination: two heads, one opinion
    s = Sculpt(m, .1); legs(s, 0x5a6a90, 0x4a4048, .28, .4, .16, .2); s.e((0, .02, .86), (.62, .5, .52), ZOM); s.e((.2, -.26, .7), (.36, .3, .34), 0xc0d0a8); s.e((0, .06, 1.18), (.62, .38, .26), 0xd0a0a8); arms(s, ZOM, 0xd0a0a8, (.6, 0, 1.18), (.88, -.26, .56), .16, .25, bend=(.92, .06, .9)); h_zombie(s, m, -.22, -.24, 1.46, .27); h_zombie(s, m, .3, -.2, 1.38, .2, 0xd0a0a8); s.go(1900)
    for i in range(7): a = -.9 + i * .28; m.box(.03, .04, .13, sin(a) * .58, -cos(a) * .46 - .02, .98 + .1 * sin(a * 2), 0x4a2a40, 0, ry=.2)
    m.box(1.05, .86, .24, 0, 0, .36, 0x7a5a48, .07, taper=.92); [m.cyl(.09, .09, .16, q * .34, -.08, 1.36, 0x8a94a8, 6, ry=pi / 2) for q in ()]
    with hand(m, 1, (.88, -.26, .56), 1.18, rx=.5): m.cyl(.045, .045, .5, 0, 0, -.15, WOOD, 6); m.box(.5, .06, .34, .1, 0, .34, 0xb0b8c0, .02); m.cyl(.04, .04, .07, .26, 0, .56, INK, 6, rx=pi / 2)
@K
def swarmer(m): # maggot
    s = Sculpt(m, .04); [setattr(s, 'limb', (0, 0, 0)) or s.e((0, -.2 + i * .13, .15 + (.09 if i == 0 else 0) + .02 * sin(i * 2)), (.16 - abs(i - 1.2) * .018, .11, .15 - abs(i - 1.2) * .015), 0xf4ecc0 if i % 2 else 0xe0d490) for i in range(5)]; s.go(600); eyes(m, 0, -.29, .3, .07, .075, 0x5a8a20); mouth(m, 0, -.31, .18, .11, .6, 2); [m.ball(.022, q * .13, -.05 + i * .13, .04, 0xc8a860, sub=1) for q in (-1, 1) for i in range(3)]; m.box(.1, .03, .02, .06, .12, .3, 0xf8b0b0, .004)
@K
def bomber(m): # pus bloat
    s = Sculpt(m); c = 0xb8c860; legs(s, c, 0x6a5a40, .16, .2, .08, .11); s.e((0, 0, .58), (.44, .42, .42), c); [s.e((cos(a) * .36 * cos(b), sin(a) * .35 * cos(b), .58 + sin(b) * .36), r, 0xffe880) for a, b, r in ((-2.3, .4, .11), (-.7, .1, .13), (.6, .6, .1), (2.4, .2, .13), (-1.3, -.55, .1), (1.5, .3, .1), (-2.6, -.3, .08))]; s.go(950); eyes(m, 0, -.38, .7, .115, .15, 0x7a4a9a, brow=0x7a8a30, tilt=-.35, odd=.75); mouth(m, 0, -.42, .47, .19, .5, 2, False); fuse(m, .04, 1.02); m.ball(.045, .1, -.45, .34, TOX, sz=1.6, glow=1)
@K
def charger(m): # bog croc
    s = Sculpt(m, .07); c = 0x5a8a50; quad(s, c, 0x3a6038, .34, .27, r=.08, h=.26, fr=.11); s.e((0, .1, .42), (.34, .6, .26), c); s.e((0, .06, .3), (.27, .55, .18), 0xd8dc98); s.e((0, -.5, .56), (.27, .27, .2), c); s.e((0, -.86, .54), (.18, .32, .09), c); s.e((0, -.82, .4), (.16, .3, .06), 0xc8cc88); [s.e((q * .15, -.5, .76), .095, c) for q in (-1, 1)]; tail(s, [(0, .6, .42), (.08, .95, .34), (-.05, 1.3, .3)], [.2, .12, .02], c, .4); s.go(1250)
    [(m.ball(.07, q * .15, -.56, .79, TOX, sy=.7, glow=2, vary=0), m.box(.02, .02, .09, q * .15, -.61, .745, INK, 0, glow=2), m.ball(.03, q * .07, -1.13, .6, INK, sub=1)) for q in (-1, 1)]; [m.cyl(.025, .002, .1, q * .15, -.68 - i * .1, .4, WHITE, 4, rx=pi if i % 2 else 0) for q in (-1, 1) for i in range(5)]; [m.cyl(.07, .004, .15 - abs(i - 3) * .012, x, -.24 + i * .15, .62 - max(0, i - 4) * .06, 0x3a6038, 4) for i in range(8) for x in ((-.12, .12) if i < 5 else (0,))]; m.mushroom(.2, .1, .1, .09, 0xc860d8, z=.62)
@K
def boss(m): # Mortis the Plaguebearer
    s = Sculpt(m, .09); c = 0x3e3450; s.c((0, .02, .3), (0, .04, 1.1), .72, .44, c); s.e((0, .02, .12), (.84, .76, .15), 0x8a5a48); s.e((0, .1, 1.26), (.62, .44, .3), c); [s.p([(q * .5, 0, 1.24), (q * .78, -.06, 1.0), (q * .84, -.28, .84)], [.18, .18, .22], c) for q in (-1, 1)]; [s.e((q * .85, -.38, .8), .14, ZOM) for q in (-1, 1)]; s.e((0, -.12, 1.62), (.36, .36, .36), 0x4a3e60); s.go(1500)
    m.ball(.34, 0, -.2, 1.62, 0xf4e4c4, sy=.95, sub=3); m.tube([(0, -.46, 1.58), (0, -.76, 1.5), (0, -1.02, 1.28)], [.17, .11, .014], 0xf4e4c4, 9); [(m.cyl(.125, .125, .06, q * .15, -.5, 1.68, GOLD, 14, rx=pi / 2, rz=q * .3), m.ball(.1, q * .155, -.54, 1.71, TOX, sy=.5, glow=2, vary=0)) for q in (-1, 1)]; m.lathe([(.62, 0), (.64, .04), (.37, .08), (.35, .5), (.3, .53)], 0, -.08, 1.88, 0x2c2438, 18); m.lathe([(.38, .08), (.37, .2)], 0, -.08, 1.88, 0xa83a48, 18); m.skull(0, -.48, 2.0, .09, GOLD)
    [m.cyl(.055, .055, .2, x, -.6 + abs(x) * .2, .62, k, 8, glow=1) for x, k in ((-.36, TOX), (-.12, 0xff70b0), (.12, 0x70e0ff), (.36, TOX))]; m.tube([(-.62, -.3, .86), (0, -.62, .74), (.62, -.3, .86)], .04, 0x8a5a38, 6); [m.mushroom(x, y, .16, r, k, z=1.42) for x, y, r, k in ((-.44, .1, .13, 0xc860d8), (.48, .06, .1, TOX), (-.28, .24, .09, 0xc860d8))]
    with m.at(.85, -.42, .8): m.tube([(0, 0, -.8), (.03, 0, 0), (0, 0, 1.0)], .045, 0x5a4438, 7); m.tube([(0, 0, 1.0), (-.1, -.1, 1.22), (-.36, -.24, 1.24), (-.62, -.34, 1.02)], [.05, .09, .08, .005], 0xb0b8c0, 6)

# ================= ABYSS =================
K = cast('abyss'); VO, VO2, MAG, TL, STAR = 0xa070e0, 0x7448b8, 0xff50d8, 0x50ffe0, 0xffe8ff
@K
def grunt(m): # void stalker
    s = Sculpt(m); legs(s, VO2, 0x4a2c80, .13, .3, .08, .11); s.e((0, 0, .54), (.27, .23, .28), VO2); arms(s, VO, VO, (.25, 0, .7)); h_cyclops(s, m, 0, 0, 1.08, .32, VO); s.go(1200); m.box(.42, .32, .18, 0, 0, .3, 0x2c2458, .05, taper=.85); m.ring(.27, .03, 0, 0, .46, TL, 16, 4, glow=1); pauldron(m, .28, .74, .11, 0x3a3070, TL)
    with hand(m): m.plate([(-.04, 0), (.05, 0), (.1, .3), (.02, .68), (-.07, .34)], -.015, .015, MAG, glow=1); m.box(.2, .06, .05, 0, 0, -.02, GOLD, .015)
@K
def runner(m): # shade: a wisp with claws
    s = Sculpt(m, .08); s.e((0, -.1, .78), (.26, .26, .26), VO2); s.p([(0, 0, .7), (0, .26, .52), (.06, .52, .42), (-.04, .8, .5)], [.24, .19, .12, .01], VO2); s.p([(.1, .1, .6), (.18, .4, .3), (.12, .66, .2)], [.13, .08, .01], VO); s.p([(-.1, .1, .6), (-.2, .36, .34), (-.14, .6, .28)], [.13, .08, .01], VO); [(setattr(s, 'limb', (q * .7, .7, 0)), s.p([(q * .2, -.1, .68), (q * .36, -.3, .6), (q * .3, -.5, .62)], [.07, .055, .07], VO)) for q in (-1, 1)]; s.limb = (0, 0, 0); [s.p([(q * .14, -.06, .96), (q * .22, .06, 1.2)], [.07, .01], VO2) for q in (-1, 1)]; s.go(1000)
    eyes(m, 0, -.31, .84, .07, .1, glow=MAG); mouth(m, 0, -.33, .68, .2, .4, 4, dark=0xff50d8); [m.cyl(.018, .001, .13, q * (.3 + k * .04), -.57, .6 + k * .01, STAR, 4, rx=pi / 2 + .3) for q in (-1, 1) for k in (-1, 0, 1)]
@K
def archer(m): # void seer: floating eye with a fringe
    s = Sculpt(m, .06); s.e((0, 0, .92), (.36, .35, .35), VO); s.e((0, -.12, 1.12), (.3, .26, .12), VO2)
    for i in range(7): a = i * .898; s.limb = ((-1) ** i * .5, .7, 0); s.p([(cos(a) * .2, sin(a) * .2, .68), (cos(a) * .28, sin(a) * .28, .42), (cos(a + .5) * .2, sin(a + .5) * .2, .16)], [.08, .055, .012], VO2)
    s.limb = (0, 0, 0); s.go(1100); m.ball(.27, 0, -.17, .92, 0xfff8ff, sub=3, glow=2, vary=0); m.ball(.17, 0, -.36, .92, TL, sy=.45, sub=2, glow=2, vary=0); m.ball(.085, 0, -.42, .92, INK, sy=.35, sz=1.5, glow=2, vary=0); m.ball(.045, -.08, -.43, 1.0, WHITE, sub=1, glow=2, vary=0); [(m.tube([(cos(a) * .24, .04, 1.2), (cos(a) * .4, .02, 1.42)], [.035, .025], VO2, 5), m.ball(.065, cos(a) * .41, 0, 1.46, 0xfff8ff, glow=2, vary=0), m.ball(.035, cos(a) * .41, -.05, 1.46, MAG, sy=.5, sub=1, glow=2, vary=0)) for a in (.5, 1.57, 2.64)]
@K
def caster(m): # abyssal priest
    s = Sculpt(m); robe(s, 0x30285e, TL, skin=VO); h_cyclops(s, m, 0, -.02, 1.14, .28, VO); s.go(1300); m.ring(.44, .025, 0, .14, 1.24, GOLD, 26, 5, rx=pi / 2); [m.cyl(.03, .002, .14, cos(a) * .47, .14, 1.24 + sin(a) * .47 - .07, GOLD, 4, ry=pi / 2 - a) for a in [i * .785 for i in range(8)]]; m.box(.12, .03, .5, 0, -.33, .22, GOLD, .01, rx=-.14); [m.box(.05, .02, .05, 0, -.37 + i * .02, .3 + i * .13, MAG, 0, ry=.78, glow=1) for i in range(3)]
    with hand(m, 1, (.43, -.18, .55), rx=0): m.cyl(.028, .028, 1.25, 0, 0, -.55, GOLD, 7); m.ring(.14, .025, 0, 0, .86, GOLD, 16, 5, rx=pi / 2); m.ball(.08, 0, 0, .86, MAG, glow=1)
    with m.at(-.45, -.22, .6, .3): m.box(.26, .2, .06, 0, 0, 0, 0xa03a8a, .015); m.box(.22, .18, .02, 0, 0, .06, 0xfff4e0, 0)
@K
def brute(m): # void behemoth
    s = Sculpt(m, .1); legs(s, VO2, 0x4a2c80, .28, .4, .17, .21); s.e((0, .02, .9), (.6, .48, .54), VO); s.e((0, -.28, .8), (.4, .26, .36), 0xd0a8ff); arms(s, VO, VO2, (.6, 0, 1.2), (.9, -.24, .56), .16, .26, bend=(.92, .06, .92)); h_cyclops(s, m, 0, -.18, 1.46, .36, VO); s.go(1800); [m.crystal(x, .3, 1.0 + z, h, .1, MAG, rx=-.6, ry=x, glow=True) for x, z, h in ((-.3, .1, .5), (0, .25, .62), (.3, .1, .5), (-.18, -.2, .4), (.2, -.2, .4))]; m.box(1.0, .82, .22, 0, 0, .38, 0x2c2458, .06, taper=.92); [m.ring(.19, .04, q * .9, -.2, .74, TL, 14, 5, rx=.3, glow=1) for q in (-1, 1)]; [m.ball(.06, x, -.5 + abs(x) * .2, z, STAR, sub=1, glow=1) for x, z in ((-.2, .92), (.14, .7), (.22, .98), (-.08, .62))]
@K
def swarmer(m): # mindling: a brain with ideas
    s = Sculpt(m, .025); [s.e((x, y, .32 + z), r, 0xff9ac8) for x, y, z, r in ((-.09, -.06, 0, .12), (.09, -.06, 0, .12), (-.1, .08, .01, .12), (.1, .08, .01, .12), (-.06, 0, .09, .1), (.06, 0, .09, .1))]; [(setattr(s, 'limb', ((-1) ** i, .24, 0)), s.p([(cos(a) * .1, sin(a) * .1, .22), (cos(a) * .22, sin(a) * .22, .12), (cos(a) * .24, sin(a) * .24, .01)], [.04, .03, .012], VO)) for i, a in enumerate([k * 1.047 for k in range(6)])]; s.limb = (0, 0, 0); s.go(750); m.ball(.1, 0, -.15, .32, 0xfff8ff, sy=.7, glow=2, vary=0); m.ball(.055, 0, -.215, .32, TL, sy=.5, glow=2, vary=0); m.ball(.028, 0, -.24, .32, INK, sy=.4, sub=1, glow=2, vary=0)
@K
def bomber(m): # rift bloat
    s = Sculpt(m); legs(s, VO2, 0x4a2c80, .16, .2, .08, .11); s.e((0, 0, .58), (.43, .41, .43), 0x5a3aa0); s.go(700, paint=lambda v, k, n: lin(STAR) if noise.noise(Vector(v) * 11) > .52 else k); m.ring(.44, .03, 0, 0, .58, MAG, 24, 5, rx=.35, glow=1); eyes(m, 0, -.36, .7, .12, .16, 0xc030b0, brow=0x3a2468, tilt=-.35); m.ball(.09, 0, -.42, .46, MAG, sz=1.2, sy=.4, glow=1); fuse(m, .04, 1.03)
@K
def charger(m): # nightmare
    s = Sculpt(m, .07); c = 0x5a3e9a; quad(s, c, MAG, .36, .19, r=.06, h=.5, fr=.085); s.e((0, .08, .74), (.27, .48, .26), c); s.e((0, -.26, .8), (.26, .24, .27), c); s.p([(0, -.36, .9), (0, -.54, 1.18)], [.18, .13], c); s.e((0, -.66, 1.24), (.14, .22, .15), c); s.e((0, -.84, 1.14), (.1, .13, .1), 0x7a5ac0); [s.p([(q * .09, -.54, 1.36), (q * .12, -.5, 1.52)], [.045, .01], c) for q in (-1, 1)]; s.go(1200, paint=lambda v, k, n: lin(STAR) if noise.noise(Vector(v) * 10) > .56 else k); eyes(m, 0, -.76, 1.28, .055, .09, glow=MAG); m.lathe([(.05, 0), (.004, .42)], 0, -.72, 1.38, TL, 6, rx=.6, glow=1)
    [m.tube([(0, -.5 + i * .09, 1.4 - i * .1), (.03 * (-1) ** i, -.34 + i * .1, 1.52 - i * .09), (.06 * (-1) ** i, -.16 + i * .1, 1.44 - i * .1)], [.08, .07, .006], MAG if i % 2 else 0xc060ff, 5, glow=1) for i in range(5)]; m.limb = (.4, .8, .5); [m.tube([(x * .3, .52, .84), (x, .76, .8), (x * 1.2, .94, .5)], [.07, .08, .006], k, 5, glow=1) for x, k in ((0, MAG), (.08, 0xc060ff), (-.08, 0xc060ff))]
@K
def boss(m): # Herald of the Void
    s = Sculpt(m, .08); s.c((0, .04, .5), (0, .02, 1.16), .42, .36, 0x30285e); s.e((0, .06, 1.24), (.52, .36, .24), 0x30285e)
    for i in range(8): a = i * .785; s.limb = ((-1) ** i * .4, .6, 0); s.p([(cos(a) * .3, sin(a) * .3, .56), (cos(a) * .56, sin(a) * .54, .3), (cos(a + .3) * .74, sin(a + .3) * .7, .06), (cos(a + .5) * .92, sin(a + .5) * .86, .14)], [.16, .12, .08, .012], VO2)
    s.limb = (0, 0, 0); [s.p([(q * .46, 0, 1.24), (q * .82, -.04, 1.12), (q * .92, -.3, .98)], [.13, .1, .12], VO) for q in (-1, 1)]; h_cyclops(s, m, 0, -.06, 1.72, .44, VO); s.go(2200); m.ring(.7, .035, 0, .22, 1.72, GOLD, 34, 6, rx=pi / 2); [m.cyl(.045, .003, .26, cos(a) * .76, .22, 1.72 + sin(a) * .76 - .13, GOLD, 5, ry=pi / 2 - a) for a in [i * .5236 for i in range(12)]]; [m.ball(.07, cos(a) * .7, .2, 1.72 + sin(a) * .7, TL if i % 2 else MAG, glow=1) for i, a in enumerate([k * 1.047 + .26 for k in range(6)])]
    pauldron(m, .5, 1.36, .19, 0x3a3070, TL); m.ball(.13, 0, -.38, 1.12, MAG, sy=.5, glow=1); m.ring(.15, .03, 0, -.38, 1.12, GOLD, 16, 5, rx=pi / 2); cape(m, 0x7a2a9a, 1.1, .95, 1.34, .4, GOLD); [(m.lathe([(.005, 0), (.09, .16), (.005, .34)], q * .92, -.32, 1.14, MAG, 5, glow=1)) for q in (-1, 1)]

# ================= FRIENDS, FOWL AND OTHER REGULARS =================
K = cast('common')
@K
def wolf(m):
    s = Sculpt(m, .06); c = 0xa8b4c8; quad(s, c, 0x6a7488, .27, .14, r=.055, h=.36, fr=.075); s.e((0, .06, .5), (.2, .38, .2), c); s.e((0, -.2, .58), (.25, .22, .24), 0xe0e8f0); s.e((0, -.46, .74), (.2, .2, .18), c); s.e((0, -.64, .68), (.1, .16, .08), 0xe0e8f0); [s.p([(q * .12, -.4, .86), (q * .17, -.36, 1.06)], [.065, .015], c) for q in (-1, 1)]; tail(s, [(0, .4, .54), (0, .62, .7), (0, .68, .92)], [.07, .12, .02], c, .5); s.go(950); eyes(m, 0, -.6, .8, .052, .085, 0x20c0a0); m.ball(.035, 0, -.8, .71, INK, sub=1); m.ring(.18, .045, 0, -.32, .66, 0x40d080, 14, 6, rx=.7); m.ball(.05, 0, -.48, .54, GOLD, sub=1); m.box(.07, .16, .02, .03, -.76, .58, 0xff7a90, .005, rx=.4)
@K
def imp(m):
    s = Sculpt(m, .05); c = 0xffa040; s.e((0, 0, .72), (.2, .18, .22), c); arms(s, c, c, (.18, 0, .78), (.28, -.1, .64), .035, .055); [s.p([(q * .08, 0, .58), (q * .1, .03, .42)], [.05, .04], c) for q in (-1, 1)]; h_imp(s, m, 0, 0, 1.06, .22, c); s.go(850); wings(m, .8, .62, 0xc84a28, .16)
    with hand(m, 1, (.28, -.1, .64), .78, rx=.2): m.limb = m.limb; fork(m, .6)
@K
def skeleton(m): # your skeletons: spectral green, bow tie
    global BONE; old = BONE; BONE = 0x9cf0c0; s = Sculpt(m, .04); legs(s, BONE, BONE, .11, .32, .042, .085); ribs(s, m); arms(s, BONE, BONE, (.24, .02, .8), r=.04, hr=.075); h_skull(s, m, 0, 0, 1.16, .31, eye=0x40ff80); s.go(950); BONE = old
    [m.plate([(0, .82), (q * .13, .9), (q * .13, .74)], -.2, -.15, RED) for q in (-1, 1)]; m.ball(.035, 0, -.19, .82, RED, sub=1); m.lathe([(.2, 0), (.21, .02), (.13, .03), (.13, .24), (.12, .25)], .06, 0, 1.44, 0x1f5a40, 12, ry=.2)
    with hand(m): m.box(.075, .025, .62, 0, 0, .1, 0xc8ffe0, .01, taper=.55); m.box(.26, .07, .055, 0, 0, .07, GOLD, .015)
def bird(m, body, wing, royal):
    s = Sculpt(m, .07); s.e((0, .04, .42), (.27, .34, .26), body); s.p([(0, -.14, .54), (0, -.24, .84)], [.2, .15], body); [s.e((q * .26, .06, .45), (.07, .24, .16), wing) for q in (-1, 1)]; [s.p([(x, .3, .5), (x * 1.6, .52, .72), (x * 1.8, .56, .9)], [.09, .07, .02], wing) for x in (-.08, 0, .08)]; s.go(700)
    for q in (-1, 1): m.limb = (q, .2, 0); m.tube([(q * .1, 0, .22), (q * .1, 0, .04)], .024, 0xffa028, 5); [m.tube([(q * .1, 0, .03), (q * .1 + k * .06, -.13, .015)], [.022, .01], 0xffa028, 4) for k in (-1, 0, 1)]; m.limb = (0, 0, 0)
    [m.ball(r, 0, y, z, 0xe83a3a, sy=1.1, sx=.5) for r, y, z in ((.06, -.3, 1.0), (.07, -.21, 1.04), (.055, -.12, 1.01))]; m.lathe([(.07, 0), (.004, .19)], 0, -.38, .84, 0xffa028, 7, rx=pi / 2); m.ball(.05, 0, -.4, .72, 0xe83a3a, sz=1.4, sx=.7); eyes(m, 0, -.35, .92, .055, .08, 0x201008, brow=wing if royal else None)
@K
def chicken(m): bird(m, 0xfffaf0, 0xf0e4cc, False)
@K
def rooster(m): bird(m, 0xe8a050, 0x2a8a70, True); crown(m, 0, -.2, 1.04, .13); m.plate([(-.22, .74), (.22, .74), (.34, .2), (0, .26), (-.34, .2)], .36, .4, 0x8a2aa8); [m.tube([(q * .1, .02, .1), (q * .14, .16, .14)], [.025, .003], BONE, 4) for q in (-1, 1)]; m.ring(.07, .012, .08, -.42, .92, GOLD, 12, 4, rx=pi / 2)
@K
def lootgoblin(m):
    s = Sculpt(m); c = 0x5ac0b0; legs(s, c, 0x6a4428, .11, .26, .06, .09); s.e((0, 0, .46), (.22, .2, .22), 0xb04a7a); arms(s, c, c, (.2, 0, .56), (.3, .12, .8), .05, .07, bend=(.36, .06, .66)); h_goblin(s, m, 0, -.08, .84, .24, col=c); s.e((0, .36, .72), (.36, .34, .4), 0xc89858); s.p([(0, .26, 1.06), (0, .2, 1.22)], [.13, .16], 0xc89858); s.go(1300); m.ring(.13, .03, 0, .24, 1.1, 0xa03838, 12, 5, rx=.3); [m.ball(.075, x, .2 + y, 1.3 + z, k, sub=2, glow=g) for x, y, z, k, g in ((0, 0, .02, GOLD, 0), (.09, .04, 0, 0xff4a70, 1), (-.09, .03, 0, 0x50d0ff, 1), (.02, .1, .02, GOLD, 0))]; [m.cyl(.06, .06, .02, x, y, z, GOLD, 10, rx=1.2, rz=a) for x, y, z, a in ((.24, .1, .92, .4), (-.26, .12, .84, -.4), (.3, .3, .5, 1))]; m.box(.12, .02, .12, .1, .7, .7, 0xe0b070, .005, ry=.3)
@K
def dragon(m):
    s = Sculpt(m, .05); c = 0xf05a40; s.e((0, .06, .44), (.2, .28, .2), c); s.e((0, -.02, .38), (.15, .22, .16), 0xffd890); [(s.c((q * .13, y, .34), (q * .14, y - .02, .2), .06, .045, c)) for q in (-1, 1) for y in (-.08, .2)]; s.p([(0, -.14, .54), (0, -.28, .76)], [.13, .11], c); s.e((0, -.36, .84), (.19, .2, .17), c); s.e((0, -.54, .78), (.12, .13, .09), 0xff8060); tail(s, [(0, .3, .42), (.08, .56, .4), (0, .78, .56)], [.11, .07, .015], c, .5); s.go(950); eyes(m, 0, -.5, .92, .062, .09, 0x20a060); [(m.tube([(q * .1, -.3, .98), (q * .16, -.16, 1.14)], [.04, .005], BONE, 5), m.ball(.018, q * .04, -.66, .81, INK, sub=1)) for q in (-1, 1)]; [m.cyl(.045, .002, .1, 0, y, z, 0xffc040, 4, rx=-.3) for y, z in ((-.16, .86), (-.04, .68), (.1, .62), (.24, .58))]; wings(m, .56, .75, 0xffb050, .1, 0xb03a2a)
@K
def phantom(m): # it follows
    s = Sculpt(m, .1); c = 0x2a1c4a; s.e((0, 0, 1.3), (.6, .5, .62), c); s.c((0, .04, 1.1), (0, .1, .5), .54, .36, c); [s.p([(x, .05, .6), (x * 1.3, .12 + abs(x) * .2, .3), (x * 1.1, .3, .06)], [.18, .11, .01], c) for x in (-.36, -.12, .14, .38)]; [s.p([(q * .5, -.1, 1.1), (q * .8, -.42, 1.1), (q * .6, -.76, 1.0)], [.14, .1, .12], c) for q in (-1, 1)]; s.go(1300); m.ball(.44, 0, -.26, 1.36, 0xf4ecff, sy=.6, sub=3); [m.ball(.13, q * .16, -.5, 1.42, INK, sy=.35, sz=1.35, vary=0) for q in (-1, 1)]; [m.ball(.045, q * .16, -.55, 1.42, MAG, sy=.5, sub=1, glow=2, vary=0) for q in (-1, 1)]; m.tube([(-.24, -.45, 1.2), (-.1, -.52, 1.1), (.1, -.52, 1.1), (.24, -.45, 1.2)], [.02, .04, .04, .02], INK, 6); [m.cyl(.03, .002, .2, q * (.6 + k * .07), -.86, .98, STAR, 4, rx=pi / 2 + .3) for q in (-1, 1) for k in (-1, 0, 1)]

# ================= TITLE: heads on the wrong bodies =================
K = cast('title')
@K
def gobspider(m): s = Sculpt(m, .06); s.e((0, .3, .56), (.36, .42, .34), SP); s.e((0, -.06, .46), (.22, .22, .18), SP2); h_goblin(s, m, 0, -.32, .58, .27); spiderlegs(s, m, SP2, PINK); s.go(1500, paint=lambda v, c, n: spots(PINK)(v, c, n) if v[1] > .1 else c)
@K
def snowhound(m): s = Sculpt(m, .06); c = 0x9a5a3a; quad(s, c, 0x5a3424, .27, .14, r=.06, h=.34, fr=.08); s.e((0, .06, .48), (.22, .38, .21), c); s.e((0, -.2, .54), (.24, .2, .22), c); tail(s, [(0, .4, .5), (0, .6, .66), (.06, .66, .9)], [.06, .05, .012], c, .5); h_snow(s, m, 0, -.46, .82, .24); s.go(1200)
@K
def putto(m): s = Sculpt(m); sk = 0xffc8b0; legs(s, sk, sk, .13, .28, .1, .1); s.e((0, 0, .54), (.27, .24, .27), sk); s.e((0, -.08, .48), (.22, .2, .18), sk); arms(s, sk, sk, (.24, 0, .68), (.4, -.1, .84), .075, .085, bend=(.4, 0, .68)); h_cyclops(s, m, 0, 0, 1.04, .32, VO); s.go(1300); m.box(.6, .4, .14, 0, 0, .28, 0xf4ecff, .05, ry=.1)
@K
def botballoon(m): s = Sculpt(m); s.e((0, 0, .58), (.45, .43, .46), IMP); s.go(500); h_robot(None, m, 0, -.2, .62, .24, CR); fuse(m, .04, 1.06); [m.ball(.1, q * .16, -.02, .06, 0x8a2a28, sy=1.4, sz=.6) for q in (-1, 1)]
@K
def impfrog(m): s = Sculpt(m, .05); c = 0x8ab050; [s.e((q * .24, .06, .16), (.13, .18, .14), c) for q in (-1, 1)]; [s.e((q * .2, -.18, .04), (.09, .13, .04), 0x6a8a3a) for q in (-1, 1)]; s.e((0, .04, .26), (.24, .24, .2), c); h_imp(s, m, 0, -.08, .5, .2); s.go(1000)
@K
def mascaron(m): # keystone face; the eye is its own bucket so it can follow your finger
    s = Sculpt(m, .09); c = 0xd8a040; m.ground = False; s.e((0, 0, 0), (.86, .5, .84), c); s.e((0, -.3, .56), (.68, .34, .2), c); [s.e((q * .56, -.24, -.24), (.28, .26, .26), 0xe8b050) for q in (-1, 1)]; s.e((0, -.44, -.2), (.2, .24, .16), 0xe8b050); [s.p([(q * .5, 0, .62), (q * .9, 0, .86), (q * .96, -.1, 1.3)], [.22, .17, .02], 0xf0dcb0) for q in (-1, 1)]; s.cut((0, -.5, -.52), (.36, .3, .16), 0x3a1410); s.go(2200); m.ball(.34, 0, -.36, .14, 0xfff8e8, sy=.6, sub=3, glow=2, vary=0); m.ball(.19, 0, -.54, .13, 0xe04a30, sy=.4, glow=2, vary=0); m.ball(.09, 0, -.6, .13, INK, sy=.4, sz=1.3, glow=2, vary=0); m.ball(.045, -.08, -.6, .22, WHITE, sub=1, glow=2, vary=0); [m.cyl(.05, .003, .16, x, -.42, -.42, 0xfff4e0, 5, rx=pi) for x in (-.2, -.07, .07, .2)]
