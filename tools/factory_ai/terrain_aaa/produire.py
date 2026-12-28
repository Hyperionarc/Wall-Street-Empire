#!/usr/bin/env python3
"""Produit toutes les tuiles du terrain AAA (?terrain=aaa) : python3 tools/factory_ai/terrain_aaa/produire.py <dossier_sortie> [samples] [filtre]
Bpy en module (Blender 5.3.1), Cycles CPU + OIDN. Une session, une tuile à la fois. Écrit <dossier>/ta_<nom>.webp et manifest.json."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rendu, routes, sols
from PIL import Image

ROAD_SPR = ['route_isolee', 'route_bout_se', 'route_bout_nw', 'route_droite_nw', 'route_bout_sw', 'route_coude_se_sw', 'route_coude_sw_nw', 'route_t_ne',
            'route_bout_ne', 'route_coude_ne_se', 'route_coude_ne_nw', 'route_t_sw', 'route_droite_ne', 'route_t_nw', 'route_t_se', 'route_croix']
NV = {3: 6, 12: 6, 15: 3, 0: 2}
LISTE = []
for m, n in enumerate(ROAD_SPR):
    nv = NV.get(m, 3 if n.startswith(('route_t_', 'route_coude')) else 2)
    for v in range(nv): LISTE.append((n, v, lambda m=m, v=v: routes.road_tile(m, v)))
for nom, f, nv in [('herbe', sols.herbe_tile, 6), ('terre', sols.terre_tile, 4), ('gravier', sols.gravier_tile, 4), ('beton', sols.beton_tile, 5), ('pave', sols.pave_tile, 5), ('asphalte', sols.asphalte_tile, 3)]:
    for v in range(nv): LISTE.append((nom, v, lambda f=f, v=v: f(v)))

out = sys.argv[1]; samples = int(sys.argv[2]) if len(sys.argv) > 2 else 64; filtre = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(out, exist_ok=True)
rendu.init(samples=samples)
man = {}; t00 = time.time()
for (nom, v, mk) in LISTE:
    cle = 'ta_%s_%d' % (nom, v)
    if filtre and filtre not in cle: continue
    dest = os.path.join(out, cle + '.webp')
    if os.path.exists(dest) and not os.environ.get('FORCE'): man.setdefault(nom, []).append(v); continue
    t0 = time.time(); T = mk()
    png = os.path.join(os.environ.get('TMPDIR', '/dev/shm'), cle + '.png'); rendu.rendre(T, png)
    Image.open(png).save(dest, 'WEBP', quality=90, alpha_quality=100, method=6); os.remove(png)
    man.setdefault(nom, []).append(v)
    print('%-28s %5.1fs  %5.1f Ko  (total %.0fs)' % (cle, time.time() - t0, os.path.getsize(dest) / 1024, time.time() - t00), flush=True)
json.dump({k: sorted(set(v)) for k, v in man.items()}, open(os.path.join(out, 'manifest.json'), 'w'))
print('FINI', time.time() - t00)
