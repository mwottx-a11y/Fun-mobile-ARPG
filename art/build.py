"""python build.py [kits|tex] [theme...]   (needs: pip install bpy numpy pillow)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import themes, time
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'kits')
def kits(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or themes.KITS:
        t = time.time(); setup(); K = themes.KITS[n]; out = {}
        for name, fn in K['models'].items():
            m = Model(n + name); fn(m); out[name] = finish(m, K['top'] if name not in ('snowman',) else None)
        pack(out, os.path.join(OUT, n + '.js')); print(n, round(time.time() - t, 1), 's', sorted(((sum(len(b[0]) for b in o.values()) // 3, k) for k, o in out.items()), reverse=True)[:6])
if __name__ == '__main__':
    what, *names = sys.argv[1:] or ['kits']
    if what == 'kits': kits(names)
    elif what in ('mobs', 'gear'):
        src = __import__(what); sets = src.MOBS if what == 'mobs' else src.SETS
        for n in names or sets:
            t = time.time(); setup(); out = {}
            for name, fn in sets[n].items(): m = Model(n + '.' + name); fn(m); out[name] = finish(m)
            pack(out, os.path.join(OUT, ('mob_' if what == 'mobs' else 'gear_') + n + '.js')); print(n, round(time.time() - t, 1), 's', {k: sum(len(b[0]) for b in o.values()) // 3 for k, o in out.items()})
    else: import floors; floors.build(names)
