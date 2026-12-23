"""Heroes (parts per race and per class, assembled on a rig in js/characters.js) and every item you can hold or find.
Glow bucket 3 is tinted with the item's rarity colour in the game."""
from mobs import *
from mobs import eyes as _eyes
SETS = {'heroes': {}, 'items': {}}
H, I = SETS['heroes'], SETS['items']
HY, HR = 1.12, .36
SKIN = dict(human=0xf0c09a, elf=0xf8dcc0, dwarf=0xe8a67c, orc=0x7cb454, halfling=0xf4cca4, gnome=0xf8d0b4, tiefling=0xd04c5a, dragonborn=0x3c98b0, undead=0x9cb4a4, goblin=0x8cc83c, celestial=0xfff0d8, lizard=0x58a848, minotaur=0x8a5e3c, fae=0xe0ccff, vampire=0xe8e0ec, golem=0xa09888)
HAIR = dict(human=0x7a4a28, elf=0xf4dc80, dwarf=0xd8682c, orc=0x2c2830, halfling=0x9a5a30, gnome=0xf8f8fc, tiefling=0x3a2038, undead=0x6a7a70, goblin=0x3a4a28, celestial=0xfff4d0, vampire=0x28202c, fae=0x9a60f0, minotaur=0x4a3020)
EYE = dict(human=0x4a90d0, elf=0x3ab070, dwarf=0x6a4a30, orc=0xc04030, halfling=0x5a9a40, gnome=0x4080d0, goblin=0xe0a020, lizard=0xf0c020, dragonborn=0xffa030, minotaur=0x5a3018, fae=0xc040e0, vampire=0xd02030, golem=0x50d0c0, tiefling=0xffc030)

def head(race):
    def f(m):
        s = Sculpt(m, .05); c = SKIN[race]; z = HY; r = HR
        if race == 'golem': s.e((0, 0, z), (r * 1.02, r * .98, r * .96), c, k=.02); s.e((0, -.2, z + .13), (.3, .16, .07), 0x8a8274); s.e((0, -.22, z - .2), (.24, .16, .1), 0x8a8274)
        elif race == 'minotaur': s.e((0, 0, z), (r * .95, r * .92, r * .92), c); s.e((0, -.27, z - .13), (.21, .19, .15), 0xe0b890)
        elif race in ('dragonborn', 'lizard'): s.e((0, .02, z), (r * .95, r * .92, r * .9), c); s.e((0, -.28, z - .1), (.22, .24, .13), c); s.e((0, -.26, z - .19), (.19, .2, .08), 0xf4e0a8 if race == 'lizard' else 0xb0e0e8)
        else: s.e((0, 0, z), (r, r * .94, r * .92), c); s.e((0, -.12, z - .17), (.24, .2, .14), c); s.e((0, -r * .96, z - .03), .045 if race not in ('dwarf', 'gnome', 'orc') else .075, c, k=.03)
        if race in ('elf', 'fae', 'vampire'): [s.p([(q * .32, .02, z), (q * .5, .08, z + .12), (q * .6, .12, z + .24)], [.075, .055, .01], c) for q in (-1, 1)]
        elif race == 'goblin': [s.p([(q * .32, .02, z), (q * .56, .08, z + .1), (q * .8, .12, z + .1)], [.11, .09, .012], c) for q in (-1, 1)]; s.p([(0, -.34, z), (0, -.5, z - .07)], [.06, .055], 0xa4d858)
        elif race == 'minotaur': [s.p([(q * .3, .04, z + .05), (q * .52, .06, z - .02)], [.08, .03], c) for q in (-1, 1)]
        elif race == 'orc': [s.p([(q * .32, .02, z), (q * .5, .08, z + .08)], [.08, .015], c) for q in (-1, 1)]; s.e((0, -.27, z + .13), (.22, .09, .05), 0x68a044); s.e((0, -.24, z - .2), (.21, .16, .1), c)
        elif race not in ('golem', 'dragonborn', 'lizard'): [s.e((q * r * .98, .0, z - .02), (.05, .07, .085), c) for q in (-1, 1)]
        paint = None
        if race == 'dragonborn': paint = lambda v, k, n: k * (.72 if noise.noise(Vector((v[0] * 9, v[1] * 9, v[2] * 14))) > .1 and n[1] > -.5 else 1)
        if race == 'golem': paint = lambda v, k, n: lin(0x50d0c0) if abs(noise.noise(Vector(v) * 4)) < .022 and v[2] < z + .2 else (lin(0x6a9a48) if n[2] > .6 and noise.noise(Vector(v) * 5) > 0 else k)
        s.go(900, paint=paint)
        ey = -.3 if race not in ('dragonborn', 'lizard') else -.27; ez = z + .04; glow = {'undead': 0x80ff90, 'celestial': 0xffd860}.get(race)
        _eyes(m, 0, ey, ez, .085, .135, EYE.get(race, 0x4a90d0), glow=glow, brow=None if race in ('golem', 'dragonborn', 'lizard') else HAIR.get(race, 0x4a3828), tilt=.28 if race in ('orc', 'tiefling', 'vampire', 'goblin') else -.02)
        if race in ('dragonborn', 'lizard'): smile(m, 0, -.5, z - .15, .2, 0x2a3a30); [m.ball(.018, q * .05, -.52, z - .05, INK, sub=1) for q in (-1, 1)]; [m.cyl(.055, .003, .2 - i * .02, 0, -.12 + i * .13, z + .3 - i * .05, 0xffb040 if race == 'dragonborn' else 0xe06a40, 4, rx=-.3 - i * .3) for i in range(4)]
        elif race == 'golem': smile(m, 0, -.38, z - .2, .16, 0x4a4238, .016)
        elif race == 'minotaur': smile(m, 0, -.44, z - .2, .14, 0x5a3018); [m.ball(.025, q * .07, -.45, z - .1, INK, sub=1) for q in (-1, 1)]; m.ring(.055, .014, 0, -.47, z - .17, GOLD, 12, 5, rx=pi / 2)
        else: smile(m, 0, -.335, z - .15, .14); blush(m, 0, -.29, z - .08, .23)
        if race == 'orc': [m.cyl(.03, .004, .13, q * .09, -.38, z - .2, 0xfff4dc, 6) for q in (-1, 1)]
        if race == 'vampire': [m.cyl(.014, .001, .06, q * .04, -.345, z - .21, WHITE, 4, rx=pi) for q in (-1, 1)]
        if race == 'undead': [m.box(.09, .012, .015, -.2, -.29, z + .17 + i * .03, 0x4a3a40, 0, ry=.2) for i in range(3)]; m.ball(.09, .2, -.26, z - .17, 0xe8dcc0, sy=.3, sz=.7, sub=2)
        if race == 'tiefling': [m.tube([(q * .2, -.08, z + .28), (q * .34, .02, z + .44), (q * .3, .16, z + .56), (q * .18, .2, z + .54)], [.075, .06, .035, .005], 0x3a2438, 7) for q in (-1, 1)]
        if race == 'minotaur': [m.tube([(q * .28, .02, z + .18), (q * .52, .0, z + .24), (q * .62, -.08, z + .46)], [.085, .07, .006], 0xfff0d0, 7) for q in (-1, 1)]
        if race == 'gnome': b = Sculpt(m, .05); b.e((0, -.24, z - .27), (.21, .13, .15), HAIR['gnome']); [b.p([(q * .05, -.37, z - .1), (q * .2, -.33, z - .13), (q * .27, -.3, z - .05)], [.045, .05, .015], HAIR['gnome']) for q in (-1, 1)]; b.go(260)
        if race == 'dwarf': b = Sculpt(m, .06); b.e((0, -.22, z - .27), (.29, .17, .22), HAIR['dwarf']); [b.p([(x, -.28, z - .38), (x * 1.1, -.3, z - .6)], [.1, .03], HAIR['dwarf']) for x in (-.13, 0, .13)]; [b.p([(q * .05, -.37, z - .1), (q * .19, -.35, z - .15), (q * .25, -.3, z - .24)], [.05, .055, .02], HAIR['dwarf']) for q in (-1, 1)]; b.go(420); [m.ring(.06, .02, x * 1.05, -.31, z - .5, GOLD, 10, 5) for x in (-.13, .13)]
    return f
def hair(race, hat=False):
    def f(m):
        s = Sculpt(m, .06); c = HAIR[race]; z = HY
        s.e((0, .07, z + .1), (.385, .36, .33), c); s.cut((0, -.36, z - .03), (.33, .3, .27), c)
        if hat: s.cut((0, 0, z + .56), (.8, .8, .42), c)
        else: [s.p([(x, -.2, z + .36), (x * 1.5 + .06, -.33, z + .24)], [.09, .035], c) for x in (-.18, -.05, .1, .22)]
        if race in ('elf', 'fae', 'celestial', 'tiefling'): [s.p([(q * .28, .12, z + .05), (q * .33, .14, z - .2), (q * .26, .16, z - .42)], [.13, .12, .03], c) for q in (-1, 1)]; s.p([(0, .3, z), (0, .32, z - .3)], [.2, .12], c)
        if race == 'orc' and not hat: s.p([(0, -.05, z + .4), (0, .12, z + .55), (0, .34, z + .42)], [.08, .1, .04], c)
        if race in ('human', 'halfling') and not hat: [s.e((cos(a) * .3, .06 + sin(a) * .26, z + .26), .11, c) for a in [i * .8 for i in range(8)]]
        if race == 'vampire' and not hat: s.p([(0, -.26, z + .27), (0, -.36, z + .14)], [.1, .02], c)
        s.go(520)
    return f
def limb(race):
    def f(m): s = Sculpt(m, .03); m.ground = False; c = SKIN[race]; s.c((0, 0, 0), (0, 0, -.22), .068, .055, c); s.e((0, -.01, -.29), (.08, .085, .08), c); s.p([(0, -.05, -.27), (.02, -.1, -.26)], [.035, .028], c); s.go(220)
    return f
for r in SKIN: H['head_' + r] = head(r); H['arm_' + r] = limb(r)
for r in HAIR:
    if r not in ('minotaur',): H['hair_' + r] = hair(r); H['under_' + r] = hair(r, True)  # what shows beneath a hat
def ex(name):
    def reg(fn): H['extra_' + name] = fn; return fn
    return reg
@ex('tiefling')
def _(m): s = Sculpt(m); s.p([(0, .2, .44), (0, .46, .3), (.06, .66, .42), (.02, .74, .6)], [.06, .045, .035, .02], SKIN['tiefling']); s.go(180); m.plate([(-.08, .58), (.12, .58), (.02, .8)], .72, .75, SKIN['tiefling'])
@ex('dragonborn')
def _(m): s = Sculpt(m); s.p([(0, .16, .42), (0, .46, .24), (.06, .76, .14), (.02, .98, .2)], [.16, .12, .07, .01], SKIN['dragonborn']); s.go(260); [m.cyl(.045, .003, .13, 0, .3 + i * .16, .42 - i * .1, 0xffb040, 4, rx=-.7) for i in range(4)]
@ex('lizard')
def _(m): s = Sculpt(m); s.p([(0, .16, .42), (0, .46, .24), (.08, .78, .14), (-.02, 1.05, .2)], [.15, .11, .065, .01], SKIN['lizard']); s.go(260, paint=lambda v, k, n: k * (.6 if sin(v[1] * 24) > .4 else 1))
@ex('minotaur')
def _(m): m.tube([(0, .2, .46), (0, .4, .4), (.04, .5, .24)], [.035, .025, .02], SKIN['minotaur'], 6); m.ball(.07, .05, .52, .18, 0x3a2418, sz=1.5)
@ex('fae')
def _(m):
    m.ground = False
    for q in (-1, 1): m.plate([(q * .06, .8), (q * .34, 1.24), (q * .66, 1.3), (q * .74, 1.08), (q * .5, .84), (q * .14, .74)], .24, .255, 0xc8a8ff, glow=1); m.plate([(q * .06, .72), (q * .44, .72), (q * .54, .5), (q * .36, .34), (q * .12, .5)], .25, .265, 0xff9ce0, glow=1); [m.tube([(q * .06, .235, .78), a], .011, WHITE, 3, glow=1) for a in ((q * .6, .235, 1.24), (q * .64, .235, 1.02), (q * .46, .245, .44))]
@ex('celestial')
def _(m): m.ground = False; m.ring(.24, .032, 0, .04, HY + .74, 0xffe070, 24, 6, rx=.12, glow=1)

# ---- classes: torso, sleeve, leg, hat, cape, companion
C = dict(warrior=0xc83a3a, rogue=0x6a4094, mage=0x3464d8, ranger=0x3a9a50, cleric=0xf0e8cc, necro=0x3c5a4c, paladin=0xe4c050, berserker=0x9a3028, storm=0x2ab4c4, monk=0xf08a28, warlock=0x7a30a8, druid=0x7a9a3c)
LEATH, DK = 0x8a5630, 0x3a2c3c
def part_(kind, cls):
    def reg(fn): H[f'{kind}_{cls}'] = fn; return fn
    return reg
def torso(m, col, skirt=None, belt=LEATH, buckle=GOLD, under=None, w=1):
    s = Sculpt(m, .06); s.e((0, 0, .62), (.27 * w, .22, .27), col); s.e((0, 0, .5), (.255 * w, .215, .14), under or col)
    s.go(520)
    if skirt: m.lathe([(.28 * w, .27), (.29 * w, .31), (.215 * w, .5)], 0, 0, 0, skirt, 16, smooth=True, cull='d')
    m.ring(.255 * w, .04, 0, 0, .47, belt, 18, 6); m.box(.13, .05, .11, 0, -.26, .42, buckle, .02); m.box(.12, .1, .13, .22 * w, -.14, .36, belt, .03)
def plates(m, col, trim=GOLD): b = Sculpt(m, .04); b.e((0, -.03, .66), (.275, .22, .21), col); b.go(300); m.tube([(0, -.255, .84), (0, -.27, .66), (0, -.24, .5)], .02, trim, 5); m.ring(.17, .04, 0, 0, .86, trim, 16, 6)
def shoulders(m, r, col, trim=GOLD, z=.84, x=.31, spike=None): pauldron(m, x, z, r, col, spike)
@part_('torso', 'warrior')
def _(m): torso(m, C['warrior'], 0x8a2830); plates(m, STEEL); shoulders(m, .15, STEEL); [m.box(.13, .03, .2, x, -.27 + abs(x) * .25, .24, STEEL, .02, rx=-.12) for x in (-.13, 0, .13)]
@part_('torso', 'paladin')
def _(m): torso(m, 0xf4f0e8, 0x3458b8); plates(m, C['paladin'], WHITE); shoulders(m, .165, C['paladin'], WHITE); m.box(.2, .03, .28, 0, -.28, .2, 0xf4f0e8, .01, rx=-.1); m.box(.045, .02, .16, 0, -.305, .27, GOLD, 0); m.box(.12, .02, .045, 0, -.31, .35, GOLD, 0)
@part_('torso', 'rogue')
def _(m): torso(m, C['rogue'], 0x4a2c6c, 0x3a2438, STEEL); m.tube([(-.24, -.1, .82), (0, -.25, .64), (.24, -.12, .46)], .035, LEATH, 5); [m.box(.03, .03, .11, -.1 + i * .1, -.265 + abs(i - 1) * .02, .66 - i * .08, STEEL, .005) for i in range(3)]; s = Sculpt(m, .05); s.e((0, 0, .86), (.24, .21, .1), 0xe04a5a); s.p([(.1, .18, .86), (.2, .34, .7), (.18, .42, .5)], [.09, .07, .02], 0xe04a5a); s.go(240)
@part_('torso', 'mage')
def _(m): torso(m, C['mage'], 0x2848a8, 0x6a3a9a); m.lathe([(.315, .1), (.325, .14), (.27, .34), (.21, .5)], 0, 0, 0, C['mage'], 18, smooth=True, cull='d'); m.ring(.3, .025, 0, 0, .1, GOLD, 20, 5); m.ring(.19, .05, 0, 0, .87, GOLD, 16, 6); [m.box(.05, .02, .05, x, -.27 + abs(x) * .2, z, 0xffe060, 0, ry=.78, glow=1) for x, z in ((-.12, .2), (.1, .26), (0, .7), (.15, .62))]
@part_('torso', 'storm')
def _(m): torso(m, C['storm'], 0x1a7a94, 0xf0e8d0); m.lathe([(.315, .1), (.325, .14), (.27, .34), (.21, .5)], 0, 0, 0, C['storm'], 18, smooth=True, cull='d'); m.plate([(.02, .82), (.12, .82), (.04, .68), (.12, .68), (-.06, .5), (0, .63), (-.08, .63)], -.27, -.245, 0xffe850, glow=1); shoulders(m, .13, 0xe8f4fc, GOLD)
@part_('torso', 'ranger')
def _(m): torso(m, C['ranger'], 0x2a7040); m.tube([(.24, -.08, .82), (0, -.25, .64), (-.24, -.12, .46)], .035, LEATH, 5); quiver(m, LEATH, 0xff6a50); s = Sculpt(m, .05); s.e((0, .02, .85), (.29, .24, .1), 0x2a7040); s.go(160); m.ball(.045, 0, -.23, .84, GOLD, sub=1)
@part_('torso', 'cleric')
def _(m): torso(m, C['cleric'], C['cleric'], GOLD, WHITE); m.lathe([(.315, .1), (.325, .14), (.27, .34), (.21, .5)], 0, 0, 0, C['cleric'], 18, smooth=True, cull='d'); m.ring(.3, .025, 0, 0, .09, GOLD, 20, 5); m.box(.16, .03, .62, 0, -.275, .14, 0xd84a5a, .01, rx=-.08); m.box(.05, .03, .2, 0, -.3, .58, GOLD, 0); m.box(.15, .03, .05, 0, -.3, .68, GOLD, 0); s = Sculpt(m, .05); s.e((0, .01, .86), (.31, .26, .09), WHITE); s.go(150)
@part_('torso', 'necro')
def _(m): torso(m, C['necro'], 0x2a4038, 0xe8dcc0, 0x60ff90); m.lathe([(.315, .1), (.325, .14), (.27, .34), (.21, .5)], 0, 0, 0, C['necro'], 18, smooth=True, cull='d'); [m.skull(q * .3, -.02, .88, .1, rz=q * .3) for q in (-1, 1)]; [m.tube([(q * .03, -.26, .56 + i * .08), (q * .16, -.22, .58 + i * .08), (q * .2, -.12, .56 + i * .08)], .018, BONE, 4) for q in (-1, 1) for i in range(3)]; m.ball(.05, 0, -.27, .82, 0x60ff90, sub=1, glow=1)
@part_('torso', 'berserker')
def _(m): torso(m, 0xe0a880, C['berserker'], LEATH, BONE); s = Sculpt(m, .05); [s.e((cos(a) * .24, .02 + sin(a) * .19, .85), .1, 0xc8a070) for a in [i * .7 for i in range(9)]]; s.go(420); m.tube([(-.24, -.1, .82), (0, -.24, .64), (.24, -.12, .46)], .035, LEATH, 5); m.skull(0, -.26, .47, .07); [m.box(.03, .02, .2, x, -.235, .56, C['berserker'], 0, ry=.3) for x in (.08, .14)]
@part_('torso', 'monk')
def _(m): torso(m, C['monk'], 0xc8601c, 0xd83a30, 0xd83a30); m.plate([(-.18, .86), (0, .6), (.18, .86), (.1, .87), (0, .72), (-.1, .87)], -.26, -.2, 0xfff0d8); [m.ball(.045, cos(a) * .2, -.04 + sin(a) * .2, .87 + sin(a) * .04, 0x7a4424, sub=1) for a in [i * .628 for i in range(10)]]; [m.box(.07, .025, .26, -.1 + x, -.27, .2, 0xd83a30, .005, ry=x) for x in (-.03, .07)]
@part_('torso', 'warlock')
def _(m): torso(m, C['warlock'], 0x4a1a70, 0x2a1c34, 0xd060ff); m.lathe([(.315, .1), (.325, .14), (.27, .34), (.21, .5)], 0, 0, 0, 0x4a1a70, 18, smooth=True, cull='d'); pauldron(m, .3, .84, .13, 0x2a1c34, 0xd060ff); [m.box(.03, .02, .12, x, -.285, .16, 0xd060ff, 0, glow=1) for x in (-.12, 0, .12)]; m.ball(.055, 0, -.25, .74, 0xd060ff, sy=.6, glow=1)
@part_('torso', 'druid')
def _(m): torso(m, 0xa87a48, C['druid'], 0x5a7a30, 0xffb050); s = Sculpt(m, .04); [s.e((cos(a) * .25, sin(a) * .21, .84 + .02 * sin(a * 3)), (.1, .1, .055), 0x6ab03c if i % 2 else 0x4a8a30) for i, a in enumerate([k * .628 for k in range(10)])]; s.go(400); [m.plate([(x - .07, .4), (x + .07, .4), (x, .16)], -.29 + abs(x) * .4, -.27 + abs(x) * .4, 0x5a9a34 if i % 2 else 0x7ab848) for i, x in enumerate((-.2, -.1, 0, .1, .2))]; m.mushroom(.24, -.02, .1, .07, 0xff6a50, z=.88)
def sleeve(col, cuff, bare=False, big=0, plate=None):
    def f(m):
        m.ground = False
        if not bare: s = Sculpt(m, .03); s.c((0, 0, .01), (0, 0, -.17), .09, .085 + big, col); s.go(170)
        m.ring(.075 + big, .026, 0, 0, -.19, cuff, 12, 5)
        if plate: m.lathe([(.085, -.22), (.1, -.1)], 0, 0, 0, plate, 10); m.ring(.1, .015, 0, 0, -.1, GOLD, 10, 4)
    return f
def leg(col, boot, trim, tall=.14):
    def f(m): m.ground = False; s = Sculpt(m, .03); s.c((0, 0, 0), (0, 0, -.2), .1, .08, col); s.c((0, 0, -.36 + tall), (0, 0, -.29), .09, .085, boot); s.e((0, -.05, -.29), (.1, .155, .075), boot); s.go(300); m.ring(.092, .024, 0, 0, -.35 + tall, trim, 12, 5)
    return f
for k, sl, lg in (('warrior', (0x8a2830, STEEL, False, 0, STEEL), (DK, 0x9aa4b8, GOLD)), ('paladin', (0xf4f0e8, GOLD, False, 0, 0xe4c050), (0x3458b8, 0xe4c050, WHITE)), ('rogue', (0x4a2c6c, LEATH), (DK, 0x3a2438, STEEL)), ('mage', (C['mage'], GOLD, False, .04), (0x28305a, 0x6a3a9a, GOLD)), ('storm', (C['storm'], 0xe8f4fc, False, .03), (0x1a4a5a, 0xe8f4fc, GOLD)), ('ranger', (0xf0e0c0, LEATH), (0x6a5038, LEATH, 0xf0e0c0)), ('cleric', (C['cleric'], GOLD, False, .04), (0xd8ccb0, LEATH, GOLD)), ('necro', (C['necro'], BONE, False, .04), (0x20302c, 0x20302c, BONE)), ('berserker', (0, LEATH, True), (C['berserker'], LEATH, 0xc8a070)), ('monk', (0, 0xd83a30, True), (C['monk'], 0xfff0d8, 0xd83a30, .1)), ('warlock', (C['warlock'], 0xd060ff, False, .04), (0x2a1c34, 0x2a1c34, 0xd060ff)), ('druid', (0xa87a48, 0x5a9a34), (0x6a5038, 0x8a6a40, 0x5a9a34))): H['sleeve_' + k] = sleeve(*sl); H['leg_' + k] = leg(*lg)
def hood(m, col, inner, point=(0, .34, 1.52)): s = Sculpt(m, .07); s.e((0, .04, HY + .03), (.43, .41, .42), col); s.p([(0, .14, HY + .34), (0, .3, HY + .42), point], [.18, .12, .02], col); s.cut((0, -.4, HY - .02), (.335, .34, .32), inner); s.go(620)
def dome(m, col, z=.06, r=1.12, trim=GOLD): s = Sculpt(m, .05); s.e((0, .02, HY + z), (HR * r, HR * r, HR * 1.05), col); s.cut((0, -.34, HY - .08), (.34, .3, .24), col); s.cut((0, 0, HY - .3), (.6, .6, .3), col); s.go(520); m.ring(HR * r * 1.0, .03, 0, .02, HY + .12, trim, 24, 5)
@part_('hat', 'warrior')
def _(m): dome(m, STEEL); m.box(.06, .06, .24, 0, -.38, HY - .02, STEEL, .02); s = Sculpt(m, .05); [s.e((0, -.26 + i * .12, HY + .5 - abs(i - 2) * .04), (.06, .11, .13), 0xf03a3a) for i in range(6)]; s.go(300); m.box(.05, .5, .06, 0, .02, HY + .4, GOLD, .02)
@part_('hat', 'paladin')
def _(m): dome(m, C['paladin'], trim=WHITE); m.box(.05, .05, .2, 0, -.39, HY + .02, WHITE, .01); [[m.box(.05, .09, .3 - i * .06, q * (.42 + i * .02), .02 + i * .07, HY + .12 + i * .03, WHITE, .02, ry=q * (.35 + i * .2), taper=.6) for i in range(3)] for q in (-1, 1)]; m.ball(.05, 0, -.4, HY + .2, 0x50c0ff, sub=2, glow=1)
@part_('hat', 'berserker')
def _(m): dome(m, 0x9a7a60, trim=0x6a6474); [m.tube([(q * .34, .02, HY + .2), (q * .6, 0, HY + .26), (q * .7, -.1, HY + .54)], [.1, .085, .006], 0xfff0d0, 8) for q in (-1, 1)]; [m.ring(.1, .025, q * .4, .01, HY + .215, GOLD, 12, 5, ry=pi / 2) for q in (-1, 1)]; m.box(.06, .74, .05, 0, .02, HY + .37, 0x6a6474, .02)
@part_('hat', 'rogue')
def _(m): hood(m, C['rogue'], 0x2a1838); m.tube([(-.3, -.2, HY - .12), (-.12, -.36, HY - .16), (.12, -.36, HY - .16), (.3, -.2, HY - .12)], [.07, .1, .1, .07], 0xe04a5a, 7)
@part_('hat', 'necro')
def _(m): hood(m, C['necro'], 0x16241e, (0, .42, 1.62)); m.skull(0, -.3, HY + .36, .11, rx=-.3)
@part_('hat', 'warlock')
def _(m): hood(m, C['warlock'], 0x24103a, (0, .36, 1.4)); [m.tube([(q * .24, .02, HY + .3), (q * .42, .06, HY + .46), (q * .38, 0, HY + .72)], [.08, .06, .006], 0x2a1c34, 7) for q in (-1, 1)]; m.ball(.05, 0, -.34, HY + .3, 0xd060ff, sub=2, glow=1)
def wiz(m, col, band, star): witchhat(m, 0, .02, HY + .22, .4, col, band, star)
@part_('hat', 'mage')
def _(m): wiz(m, C['mage'], 0x6a3a9a, 0xffe060); [m.box(.07, .02, .07, x, y, z, 0xffe060, 0, ry=.78, glow=1) for x, y, z in ((-.12, -.24, HY + .42), (.1, -.2, HY + .54), (-.02, -.14, HY + .68))]
@part_('hat', 'storm')
def _(m): wiz(m, C['storm'], 0xe8f4fc, 0xffe850)
@part_('hat', 'ranger')
def _(m): s = Sculpt(m, .06); c = 0x2f8a48; s.e((0, .04, HY + .24), (.42, .42, .16), c); s.p([(0, -.22, HY + .3), (0, -.46, HY + .2), (0, -.56, HY + .16)], [.18, .12, .03], c); s.p([(0, .1, HY + .38), (0, .3, HY + .42)], [.2, .06], c); s.go(420); m.ring(.36, .03, 0, .04, HY + .27, LEATH, 20, 5, rx=.05); s = Sculpt(m, .03); s.p([(.3, .04, HY + .3), (.38, .2, HY + .56), (.34, .42, HY + .7)], [.03, .06, .01], 0xff5a48); s.go(100)
@part_('hat', 'cleric')
def _(m): m.lathe([(.35, 0), (.37, .05), (.33, .14)], 0, .03, HY + .2, GOLD, 18); [m.plate([(-.27, HY + .3), (.27, HY + .3), (.3, HY + .52), (0, HY + .86), (-.3, HY + .52)], y, y + .1, WHITE) for y in (-.17, .1)]; m.box(.06, .02, .42, 0, -.18, HY + .34, GOLD, 0); m.box(.22, .02, .06, 0, -.182, HY + .52, GOLD, 0); m.ball(.05, 0, -.36, HY + .26, 0xff4a6a, sub=2, glow=1)
@part_('hat', 'monk')
def _(m): m.ring(.355, .045, 0, .01, HY + .15, 0xd83a30, 24, 6, rx=-.06); m.ball(.07, 0, -.355, HY + .18, GOLD, sy=.5); s = Sculpt(m, .04); [s.p([(0, .34, HY + .13), (x, .48, HY), (x * 1.6, .56, HY - .22)], [.05, .05, .02], 0xd83a30) for x in (-.08, .09)]; s.go(170)
@part_('hat', 'druid')
def _(m): s = Sculpt(m, .04); [s.e((cos(a) * .35, .02 + sin(a) * .35, HY + .19), (.1, .1, .06), 0x6ab03c if i % 2 else 0x4a8a30) for i, a in enumerate([k * .4488 for k in range(14)])]; s.go(460); [m.tube(p, [.04, .035, .01], 0x9a6a3c, 6) for q in (-1, 1) for p in ([(q * .2, 0, HY + .24), (q * .36, .02, HY + .5), (q * .3, 0, HY + .82)], [(q * .33, .02, HY + .46), (q * .52, -.02, HY + .58), (q * .6, -.04, HY + .74)], [(q * .34, .02, HY + .62), (q * .18, -.02, HY + .72), (q * .16, -.04, HY + .8)])]; [m.ball(.05, x, -.33, HY + .23, k, sub=2) for x, k in ((-.12, 0xffe070), (0, 0xff7ab0), (.12, 0xffe070))]
def cape_(col, trim, w=.62, h=.66):
    def f(m):
        m.ground = False; s = Sculpt(m, .04)
        for i in range(5): x = (i - 2) / 2; s.p([(x * w * .32, 0, 0), (x * w * .46, .06, -h * .5), (x * w * .6, .1 + .03 * (i % 2), -h)], [.045, .05, .045], col)
        s.go(420); m.tube([(-w * .34, -.04, .02), (0, .03, .03), (w * .34, -.04, .02)], .05, trim, 6)
    return f
for k, c, t in (('warrior', 0xe04040, GOLD), ('paladin', 0x3a66d8, WHITE), ('mage', 0x2848a8, GOLD), ('ranger', 0x2a7040, 0x8a5630), ('cleric', 0xd84a5a, GOLD), ('necro', 0x20342c, BONE), ('warlock', 0x4a1a70, 0xd060ff), ('druid', 0x5a9a34, 0xffb050), ('berserker', 0xa87a50, 0xc8a070)): H['cape_' + k] = cape_(c, t)
@part_('float', 'storm')
def _(m): m.ground = False; s = Sculpt(m, .06); [s.e(p, r, 0xe8f0fc) for p, r in (((0, 0, .5), .17), ((.18, 0, .46), .12), ((-.18, 0, .46), .13), ((.06, .06, .56), .13), ((0, 0, .42), (.24, .12, .06)))]; s.go(320); m.plate([(.0, .4), (.07, .4), (.02, .3), (.08, .3), (-.04, .14), (0, .26), (-.05, .26)], -.02, .02, 0xffe850, glow=1)
@part_('float', 'necro')
def _(m): m.ground = False; m.skull(0, 0, 0, .13); [m.ball(.03, q * .05, -.13, .02, 0x60ff90, sub=1, glow=1) for q in (-1, 1)]; [m.cyl(.05, .003, .2, x, .04, .08, 0x60ff90, 5, glow=1) for x in (-.06, 0, .06)]
@part_('float', 'warlock')
def _(m): m.ground = False; m.box(.26, .08, .32, 0, 0, -.16, 0x5a2080, .02); m.box(.22, .07, .28, 0, 0, -.14, 0xfff0d8, 0) ; m.box(.27, .02, .33, 0, -.045, -.165, 0x7a30a8, .01); m.ball(.06, 0, -.06, 0, 0xd060ff, sy=.4, glow=1); m.ball(.025, 0, -.085, 0, INK, sub=1)
@part_('float', 'druid')
def _(m): # a small, loyal bluebird
    m.ground = False; s = Sculpt(m, .03); b = 0x50b8f0; s.e((0, 0, .02), (.08, .1, .08), b); s.e((0, -.07, .1), .065, b); s.p([(0, .08, .04), (0, .2, .08)], [.04, .015], 0x3088c8); s.go(200); m.lathe([(.022, 0), (.002, .06)], 0, -.13, .1, 0xffa028, 5, rx=pi / 2); [m.ball(.014, q * .04, -.12, .12, INK, sub=1) for q in (-1, 1)]; [m.plate([(q * .06, .06), (q * .22, .14), (q * .2, .04), (q * .08, 0)], 0, .015, 0x3088c8) for q in (-1, 1)]

# ---------------- items. Grip at the origin, business end up. ----------------
def item(fn): I[fn.__name__.strip('_')] = fn; return fn
BR = 0xc88a48; GEM = 3; MET, MET2 = 0xd4dcec, 0x98a4bc
def gem(m, r, x, y, z, **k): m.ball(r, x, y, z, WHITE, sub=1, glow=GEM, **k)
@item
def sword(m): m.plate([(-.075, .1), (.075, .1), (.085, .3), (.065, .86), (0, 1.06), (-.065, .86), (-.085, .3)], -.018, .018, MET); m.plate([(-.02, .12), (.02, .12), (.012, .84), (-.012, .84)], -.03, .03, WHITE, glow=GEM); m.tube([(-.24, 0, .13), (-.12, 0, .06), (.12, 0, .06), (.24, 0, .13)], [.03, .045, .045, .03], GOLD, 6); m.cyl(.035, .035, .2, 0, 0, -.14, 0x6a3a2a, 7); [m.ring(.036, .01, 0, 0, -.1 + i * .05, GOLD, 8, 3) for i in range(3)]; gem(m, .055, 0, 0, -.18)
@item
def axe(m):
    m.tube([(0, 0, -.25), (.015, 0, .2), (0, 0, .9)], .035, WOOD, 7)
    m.plate([(.02, .56), (.2, .5), (.36, .36), (.42, .62), (.36, .9), (.2, .76), (.02, .72)], -.03, .03, MET); m.plate([(.34, .42), (.38, .4), (.43, .62), (.38, .86), (.34, .84), (.38, .62)], -.036, .036, WHITE, glow=GEM); m.plate([(-.02, .58), (-.2, .64), (-.02, .7)], -.025, .025, MET2); m.ring(.045, .02, 0, 0, .55, GOLD, 8, 4); m.ring(.045, .02, 0, 0, .73, GOLD, 8, 4); m.cyl(.04, .03, .1, 0, 0, -.32, GOLD, 7)
@item
def mace(m): m.cyl(.035, .035, .8, 0, 0, -.22, 0x6a3a2a, 7); m.ball(.15, 0, 0, .7, MET, sub=2); [m.box(.05, .24, .26, cos(a) * .1, sin(a) * .1, .57, MET2, .02, rz=a + pi / 2) for a in (0, 1.05, 2.09)]; [m.cyl(.035, .003, .13, cos(a) * .18, sin(a) * .18, .64, MET, 4, rx=-sin(a) * 1.57, ry=cos(a) * 1.57) for a in [i * 1.05 for i in range(6)]]; m.ring(.12, .028, 0, 0, .54, WHITE, 12, 5, glow=GEM); m.cyl(.03, .004, .14, 0, 0, .84, MET, 5); gem(m, .05, 0, 0, -.26)
@item
def dagger(m): m.plate([(-.055, .08), (.055, .08), (.065, .28), (.02, .5), (0, .6), (-.05, .4)], -.015, .015, MET); m.plate([(-.012, .1), (.016, .1), (.008, .46)], -.022, .022, WHITE, glow=GEM); m.tube([(-.13, 0, .03), (0, 0, .07), (.13, 0, .03)], [.02, .035, .02], GOLD, 6); m.cyl(.03, .03, .16, 0, 0, -.11, 0x4a2a4a, 7); gem(m, .042, 0, 0, -.14)
@item
def staff(m): m.tube([(0, 0, -.6), (.03, 0, -.1), (-.02, 0, .5), (0, 0, 1.0)], [.028, .036, .034, .042], 0x8a5a34, 7); [m.tube([(cos(a) * .04, sin(a) * .04, .94), (cos(a) * .17, sin(a) * .17, 1.12), (cos(a) * .15, sin(a) * .15, 1.32), (cos(a) * .04, sin(a) * .04, 1.44)], [.035, .032, .024, .005], 0x8a5a34, 6) for a in (0, 2.09, 4.19)]; m.ball(.12, 0, 0, 1.2, WHITE, sub=2, glow=GEM); [m.ring(.045, .016, 0, 0, z, GOLD, 10, 4) for z in (.84, .9, -.05, .12)]
@item
def wand(m): m.tube([(0, 0, -.14), (.01, 0, .12), (0, 0, .46)], [.036, .028, .022], 0x7a4a3a, 7); m.tube([(cos(i * 1.1) * .035, sin(i * 1.1) * .035, .08 + i * .04) for i in range(9)], .011, GOLD, 4); m.lathe([(.005, 0), (.075, .1), (.005, .24)], 0, 0, .46, WHITE, 5, glow=GEM); m.ring(.05, .015, 0, 0, .47, GOLD, 10, 4); m.ball(.045, 0, 0, -.15, GOLD, sub=1)
@item
def bow(m): m.tube([(0, .03, .72), (0, .1, .62), (0, -.06, .4), (0, -.14, .14), (0, -.12, 0), (0, -.14, -.14), (0, -.06, -.4), (0, .1, -.62), (0, .03, -.72)], [.012, .024, .034, .04, .046, .04, .034, .024, .012], 0xa8683a, 7); m.tube([(0, .1, .62), (0, .1, -.62)], .008, WHITE, 4, glow=GEM); [m.ring(.05, .015, 0, -.12, z, GOLD, 8, 4) for z in (-.1, .1)]; [m.tube([(0, -.06, q * .4), (0, -.2, q * .52)], [.03, .004], GOLD, 5) for q in (-1, 1)]; gem(m, .045, 0, -.17, 0)
@item
def crossbow(m): m.box(.09, .72, .1, 0, -.18, .06, 0x9a6038, .025); m.tube([(-.42, -.3, .12), (-.24, -.47, .12), (0, -.52, .12), (.24, -.47, .12), (.42, -.3, .12)], [.016, .03, .038, .03, .016], MET2, 6); m.tube([(-.42, -.3, .13), (0, -.06, .15), (.42, -.3, .13)], .009, WHITE, 4, glow=GEM); m.box(.03, .5, .03, 0, -.28, .17, GOLD, .005); m.cyl(.035, .003, .12, 0, -.58, .13, MET, 4, rx=pi / 2); m.box(.05, .08, .16, 0, .06, -.08, 0x9a6038, .02); gem(m, .04, .06, -.05, .11); gem(m, .04, -.06, -.05, .11)
@item
def spear(m): m.cyl(.03, .03, 1.75, 0, 0, -.65, 0x9a6038, 7); m.plate([(-.03, 1.06), (-.12, 1.2), (0, 1.62), (.12, 1.2), (.03, 1.06)], -.022, .022, MET); m.plate([(-.018, 1.12), (.018, 1.12), (0, 1.5)], -.032, .032, WHITE, glow=GEM); m.ring(.045, .022, 0, 0, 1.06, GOLD, 9, 4); s = Sculpt(m, .02); [s.p([(cos(a) * .03, sin(a) * .03, 1.02), (cos(a) * .07, sin(a) * .07, .84)], [.03, .012], 0xe04a4a) for a in (0, 1.57, 3.14, 4.71)]; s.go(140)
@item
def scythe(m): m.tube([(0, 0, -.6), (.04, 0, 0), (-.03, 0, .7), (0, 0, 1.12)], .034, 0x5a4450, 7); m.plate([(-.04, 1.0), (-.02, 1.18), (.3, 1.2), (.58, 1.06), (.78, .74), (.5, .92), (.26, 1.0)], -.02, .02, MET); m.plate([(.26, .985), (.5, .905), (.78, .72), (.5, .95), (.26, 1.03)], -.028, .028, WHITE, glow=GEM); m.skull(0, -.02, 1.1, .1); m.tube([(.03, 0, .1), (.14, 0, .12)], .026, 0x5a4450, 6)
@item
def hammer(m): m.cyl(.04, .04, 1.25, 0, 0, -.35, 0x8a5630, 7); m.box(.62, .3, .3, 0, 0, .74, MET, .06); [m.box(.09, .36, .36, q * .3, 0, .71, MET2, .03) for q in (-1, 1)]; m.box(.24, .33, .33, 0, 0, .725, GOLD, .02); [gem(m, .075, 0, q * .165, .89, sy=.4) for q in (-1, 1)]; [m.ring(.05, .02, 0, 0, z, GOLD, 9, 4) for z in (-.32, .68)]
@item
def claws(m): m.box(.2, .12, .12, 0, 0, -.02, 0x6a3a4a, .04); m.box(.22, .05, .07, 0, -.06, .02, GOLD, .015); [m.tube([(x, -.05, .06), (x * 1.25, -.12, .26), (x * 1.35, -.04, .48)], [.036, .03, .003], MET, 5) for x in (-.075, 0, .075)]; gem(m, .04, 0, -.1, .05)
@item
def scepter(m): m.cyl(.034, .028, .76, 0, 0, -.2, GOLD, 8); [m.ring(.042, .014, 0, 0, z, WHITE if i % 2 else GOLD, 10, 4) for i, z in enumerate((-.16, -.02, .12, .4))]; m.lathe([(.03, 0), (.14, .1), (.15, .16), (.1, .14)], 0, 0, .5, GOLD, 12); m.ball(.105, 0, 0, .7, WHITE, sub=2, glow=GEM); [m.tube([(cos(a) * .13, sin(a) * .13, .64), (cos(a) * .15, sin(a) * .15, .78), (0, 0, .88)], [.02, .016, .012], GOLD, 5) for a in (0, 1.57, 3.14, 4.71)]; m.ball(.035, 0, 0, .9, GOLD, sub=1)
@item
def shield(m): m.plate([(-.3, .3), (0, .36), (.3, .3), (.31, 0), (.2, -.26), (0, -.42), (-.2, -.26), (-.31, 0)], -.05, .02, MET); m.plate([(-.24, .24), (0, .29), (.24, .24), (.25, 0), (.16, -.21), (0, -.33), (-.16, -.21), (-.25, 0)], -.075, -.04, WHITE, glow=GEM); m.box(.07, .03, .62, 0, -.08, -.33, GOLD, .01); m.box(.5, .03, .07, 0, -.08, .02, GOLD, .01); m.ball(.09, 0, -.09, .055, GOLD, sy=.6)
@item
def orb(m): m.ball(.17, 0, 0, .16, WHITE, sub=3, glow=GEM); [m.ring(.21, .016, 0, 0, .16, GOLD, 24, 5, rx=a, ry=b) for a, b in ((.4, 0), (1.3, .6), (-.7, 1.1))]
@item
def tome(m): m.box(.36, .13, .44, 0, 0, -.14, 0x8a3448, .02); m.box(.32, .1, .4, .02, 0, -.12, 0xfff0d4, .005); m.box(.37, .03, .45, 0, -.07, -.145, 0xa83e58, .015); m.box(.24, .02, .3, 0, -.09, -.07, GOLD, .01); gem(m, .075, 0, -.1, .08, sy=.5); [m.box(.07, .15, .07, q * .16, 0, z, GOLD, .015) for q in (-1, 1) for z in (-.14, .24)]
@item
def totem(m): m.cyl(.12, .1, .5, 0, 0, -.12, 0x9a6038, 8, jit=.008); [(m.ball(.036, q * .05, -.11, z + .04, WHITE, sub=1, glow=GEM), None) for q in (-1, 1) for z in (.0, .24)]; [m.box(.12, .04, .035, 0, -.115, z - .05, INK, 0) for z in (0, .24)]; m.box(.44, .04, .16, 0, 0, .2, 0xe07040, .02, taper=.7); m.cyl(.12, .003, .16, 0, 0, .38, 0x4aa880, 8)
@item
def quiver_(m): m.cyl(.1, .13, .48, 0, 0, -.16, 0x9a5a34, 10); [m.ring(.125, .022, 0, 0, z, GOLD, 12, 5) for z in (-.12, .3)]; [(m.cyl(.012, .012, .2, x, y, .28, 0xf0e0c0, 4), m.box(.012, .07, .13, x, y, .42, WHITE, 0, glow=GEM, rz=x * 20)) for x, y in ((-.06, 0), (.05, .03), (0, -.06), (.02, .06))]
I['quiver'] = I.pop('quiver')
@item
def helm(m): s = Sculpt(m, .04); s.e((0, 0, .22), (.27, .27, .27), MET); s.cut((0, -.24, .1), (.17, .2, .14), INK); s.cut((0, 0, -.1), (.5, .5, .14), MET); s.go(420); m.ring(.27, .026, 0, 0, .2, GOLD, 22, 5); m.box(.045, .06, .2, 0, -.27, .08, GOLD, .015); [m.tube([(q * .22, 0, .34), (q * .38, 0, .42), (q * .4, 0, .58)], [.05, .04, .004], 0xfff0d0, 6) for q in (-1, 1)]; gem(m, .055, 0, -.265, .32)
@item
def cap(m): s = Sculpt(m, .05); s.e((0, 0, .16), (.28, .28, .2), 0xa8683a); s.cut((0, 0, -.12), (.5, .5, .16), 0xa8683a); s.p([(0, -.2, .1), (0, -.38, .06)], [.14, .04], 0xa8683a); s.go(320); m.ring(.27, .03, 0, 0, .1, 0x6a3a24, 20, 5); s = Sculpt(m, .02); s.p([(.2, .02, .16), (.3, .14, .4), (.26, .3, .52)], [.02, .05, .008], 0xffffff); s.go(80); gem(m, .05, .24, -.08, .14)
@item
def circlet(m): m.ring(.25, .03, 0, 0, .12, GOLD, 26, 6); [m.lathe([(.035, 0), (.004, .12 + .1 * (i == 0))], cos(a) * .25, sin(a) * .25, .13, GOLD, 5) for i, a in enumerate((-1.57, -1.05, -2.09, -.52, -2.62))]; gem(m, .07, 0, -.27, .14); [gem(m, .036, q * .16, -.22, .14) for q in (-1, 1)]
@item
def plate(m): s = Sculpt(m, .05); s.e((0, 0, .34), (.3, .2, .24), MET); s.e((0, 0, .12), (.23, .17, .16), MET2); s.cut((0, 0, .62), (.14, .14, .1), INK); s.go(480); [m.ball(.13, q * .32, 0, .48, MET, sz=.75) for q in (-1, 1)]; [m.ring(.12, .02, q * .32, 0, .45, GOLD, 14, 4) for q in (-1, 1)]; m.tube([(0, -.2, .5), (0, -.21, .3), (0, -.17, .02)], .02, GOLD, 5); gem(m, .07, 0, -.21, .36, sy=.6); m.ring(.22, .03, 0, 0, .04, GOLD, 20, 5)
@item
def jerkin(m): s = Sculpt(m, .05); s.e((0, 0, .32), (.27, .18, .25), 0xa8683a); s.e((0, 0, .08), (.27, .18, .12), 0x8a5230); [s.c((q * .24, 0, .46), (q * .38, 0, .34), .09, .08, 0x8a5230) for q in (-1, 1)]; s.cut((0, 0, .6), (.12, .13, .1), INK); s.go(480); [m.tube([(-.05, -.19, .16 + i * .09), (.05, -.19, .21 + i * .09)], .012, 0xf0e0c0, 4) for i in range(3)]; m.ring(.235, .034, 0, 0, .16, 0x5a3020, 20, 5); gem(m, .055, 0, -.22, .16, sy=.6)
@item
def robe(m): s = Sculpt(m, .05); c = 0x5a78d8; s.c((0, 0, .5), (0, 0, .02), .15, .27, c); [s.p([(q * .12, 0, .5), (q * .32, 0, .34)], [.09, .12], c) for q in (-1, 1)]; s.cut((0, 0, .66), (.1, .11, .08), INK); s.go(480); m.ring(.27, .03, 0, 0, -.02, WHITE, 22, 5, glow=GEM); m.box(.08, .03, .44, 0, -.235, .02, GOLD, .01, rx=-.18); m.ring(.2, .026, 0, 0, .3, GOLD, 18, 5)
def pair(m, fn, gap=.17):
    for q in (-1, 1):
        with m.at(q * gap, 0, 0, q * -.15): fn(q)
@item
def gauntlets(m): pair(m, lambda q: (m.lathe([(.13, 0), (.09, .16), (.1, .2)], 0, 0, 0, MET, 10), m.box(.17, .13, .16, 0, 0, .2, MET, .05), [m.box(.036, .1, .12, x, -.01, .34, MET2, .012) for x in (-.06, -.02, .02, .06)], m.ring(.12, .02, 0, 0, .03, GOLD, 12, 4), gem(m, .045, 0, -.075, .28)))
@item
def grips(m): pair(m, lambda q: (m.lathe([(.11, 0), (.08, .16), (.09, .2)], 0, 0, 0, 0xa8683a, 10), m.box(.16, .12, .16, 0, 0, .2, 0xa8683a, .05), [m.box(.034, .09, .1, x, -.01, .34, 0xf0c09a, .012) for x in (-.06, -.02, .02, .06)], m.ring(.1, .02, 0, 0, .05, WHITE, 12, 4, glow=GEM)))
@item
def wraps(m): pair(m, lambda q: (m.box(.15, .12, .36, 0, 0, 0, 0xfff0d8, .05), [m.ring(.086, .02, 0, 0, .05 + i * .065, 0xf0dcb8, 12, 4, rx=.25 * (-1) ** i) for i in range(5)], m.ring(.09, .02, 0, 0, .37, WHITE, 12, 4, glow=GEM)))
def boot(m, col, trim, metal=False):
    def f(q): s = Sculpt(m, .04); s.c((0, .04, .36), (0, .04, .12), .1, .085, col); s.e((0, -.07, .07), (.095, .19, .085), col); s.go(230); m.ring(.105, .026, 0, .04, .38, trim, 14, 5); m.box(.17, .34, .035, 0, -.04, -.02, 0x3a2430, .01); gem(m, .042, 0, -.07, .24); metal and [m.ring(.098, .016, 0, .04, z, GOLD, 12, 4) for z in (.18, .28)]
    return f
@item
def greaves(m): pair(m, boot(m, MET, GOLD, True))
@item
def boots(m): pair(m, boot(m, 0xa8683a, 0xf0dcb8))
@item
def slippers(m): pair(m, lambda q: (lambda s: (s.e((0, .02, .08), (.09, .16, .08), 0xe05a9a), s.p([(0, -.1, .08), (0, -.26, .1), (0, -.3, .22)], [.07, .04, .02], 0xe05a9a), s.go(200)))(Sculpt(m, .04)) and (m.ring(.08, .025, 0, .06, .15, GOLD, 12, 5), gem(m, .045, 0, -.3, .25)))
def beltm(m, col, trim, wide=.12): m.lathe([(.27, 0), (.285, wide / 2), (.27, wide)], 0, 0, .1, col, 22); [m.ring(.275, .014, 0, 0, z, trim, 24, 4) for z in (.1, .1 + wide)]; m.box(.18, .05, .18, 0, -.29, .07, GOLD, .03); gem(m, .06, 0, -.32, .16, sy=.6)
@item
def girdle(m): beltm(m, MET2, GOLD, .16)
@item
def sash(m): beltm(m, 0xd84a70, 0xffd0e0, .1); [m.box(.09, .03, .26, x, -.29, -.16, 0xd84a70, .01, ry=x * 2) for x in (-.07, .07)]
@item
def cord(m): m.tube([(cos(i * .3) * .27, sin(i * .3) * .27, .14 + .02 * sin(i * 1.5)) for i in range(22)], .035, 0xc89858, 6); [m.tube([(x, -.27, .14), (x * 1.5, -.3, -.12)], [.03, .036], 0xc89858, 5) for x in (-.05, .06)]; gem(m, .06, 0, -.3, .15)
def neck(m, fn): m.tube([(sin(a) * .22, cos(a) * .05, .4 - cos(a) * .02 + cos(a) * .2) for a in [pi * 2 * i / 20 for i in range(21)]], .016, GOLD, 5); fn()
@item
def amulet(m): neck(m, lambda: (m.cyl(.13, .13, .05, 0, -.06, .06, GOLD, 14, rx=pi / 2), m.ball(.095, 0, -.09, .085, WHITE, sy=.55, sub=2, glow=GEM)))
@item
def pendant(m): neck(m, lambda: (m.lathe([(.005, 0), (.1, .14), (.005, .28)], 0, -.06, -.06, WHITE, 5, glow=GEM), m.ring(.06, .018, 0, -.06, .2, GOLD, 12, 4)))
@item
def talisman(m): neck(m, lambda: (m.skull(0, -.06, .1, .12, GOLD), [gem(m, .03, q * .048, -.17, .1) for q in (-1, 1)], [m.box(.04, .015, .14, x, -.06, -.12, 0xe04a4a, .005) for x in (-.05, .05)]))
def ringm(m, jewel): m.ring(.17, .04, 0, 0, .2, GOLD, 26, 8, rx=pi / 2); jewel()
@item
def ring(m): ringm(m, lambda: (m.lathe([(.05, 0), (.11, .05), (.09, .1)], 0, 0, .37, GOLD, 8), m.lathe([(.09, 0), (.12, .06), (.06, .14), (.03, .15)], 0, 0, .42, WHITE, 8, glow=GEM)))
@item
def band(m): m.ring(.17, .055, 0, 0, .2, GOLD, 26, 6, rx=pi / 2); [gem(m, .04, cos(a) * .17, -.05, .2 + sin(a) * .17) for a in [i * .785 for i in range(8)]]
@item
def signet(m): ringm(m, lambda: (m.box(.24, .2, .08, 0, 0, .36, GOLD, .03), m.box(.16, .13, .04, 0, 0, .43, WHITE, .015, glow=GEM)))
@item
def coins(m): [m.cyl(.13, .13, .035, x, y, z, 0xffcc3c if i % 3 else 0xffe070, 12, .008, rx=m.r.uniform(-.12, .12), rz=m.r.random()) for i, (x, y, z) in enumerate([(0, 0, .036 * k) for k in range(5)] + [(.24, .05, .036 * k) for k in range(3)] + [(-.2, .12, .036 * k) for k in range(4)] + [(.05, -.24, 0), (-.18, -.14, 0), (.2, -.16, 0)])]; m.cyl(.13, .13, .035, .14, -.1, .1, 0xffe070, 12, rx=1.1, rz=.5)
@item
def coin(m): m.cyl(.15, .15, .05, 0, 0, -.025, 0xffcc3c, 14, .012); m.cyl(.1, .1, .06, 0, 0, -.03, 0xffe88a, 12)
@item
def potion(m): m.lathe([(.05, 0), (.17, .06), (.2, .18), (.13, .3), (.06, .36), (.06, .44), (.08, .46)], 0, 0, 0, 0xff4a6a, 12, glow=1); m.cyl(.05, .045, .09, 0, 0, .45, 0xa87848, 8); m.ring(.065, .018, 0, 0, .37, GOLD, 12, 4); m.ball(.045, -.08, -.14, .24, 0xffd0dc, sz=1.6, glow=1)
