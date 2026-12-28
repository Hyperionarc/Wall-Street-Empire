#!/usr/bin/env python3
"""Produit les tuiles du terrain AAA (?terrain=aaa). Bpy en module (Blender 5.3.1), Cycles + OIDN, une session, une tuile à la fois.

Rendu lourd déportable (Mac, autre machine) : même script, seules les tuiles PNG reviennent.
  python3 tools/factory_ai/terrain_aaa/produire.py <dossier_png> --png --samples 192 --taille 1584 [--lot 1/4] [--filtre ta_herbe]
  python3 tools/factory_ai/terrain_aaa/convertir.py <dossier_png> wall-street-empire/assets/terrain_aaa     # PNG -> WebP + manifest.json
Dépendances : bpy (pip install bpy), numpy, scipy, Pillow. Le résultat est déterministe (graines fixes) : un lot rendu ailleurs se raccorde aux autres.
Options : --taille = largeur finale de la tuile en px (792 par défaut, 1584 pour du x2 ; la caméra est celle du jeu à cette échelle), --gain = multiplicateur d'albédo."""
import os, sys, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rendu, routes, sols
from PIL import Image

ROAD_SPR = ['route_isolee', 'route_bout_se', 'route_bout_nw', 'route_droite_nw', 'route_bout_sw', 'route_coude_se_sw', 'route_coude_sw_nw', 'route_t_ne',
            'route_bout_ne', 'route_coude_ne_se', 'route_coude_ne_nw', 'route_t_sw', 'route_droite_ne', 'route_t_nw', 'route_t_se', 'route_croix']
NV = {3: 6, 12: 6, 15: 3, 0: 2}
SOLS = [('herbe', sols.herbe_tile, 6), ('terre', sols.terre_tile, 4), ('gravier', sols.gravier_tile, 4), ('beton', sols.beton_tile, 9), ('pave', sols.pave_tile, 9), ('asphalte', sols.asphalte_tile, 6)]


def liste():
    L = []
    for m, n in enumerate(ROAD_SPR):
        nv = NV.get(m, 3 if n.startswith(('route_t_', 'route_coude')) else 2)
        for v in range(nv): L.append((n, v, lambda m=m, v=v: routes.road_tile(m, v)))
    for nom, f, nv in SOLS:
        for v in range(nv): L.append((nom, v, lambda f=f, v=v: f(v)))
    return L


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--samples', type=int, default=48); ap.add_argument('--taille', type=int, default=792)
    ap.add_argument('--filtre', default=''); ap.add_argument('--lot', default='1/1'); ap.add_argument('--png', action='store_true'); ap.add_argument('--gain', type=float, default=float(os.environ.get('TER_GAIN', '1.0')))
    ap.add_argument('--force', action='store_true'); a = ap.parse_args()
    k, n = [int(x) for x in a.lot.split('/')]
    os.makedirs(a.out, exist_ok=True)
    rendu.init(samples=a.samples, ppc=a.taille)
    man = {}; t00 = time.time()
    for i, (nom, v, mk) in enumerate(liste()):
        cle = 'ta_%s_%d' % (nom, v)
        if a.filtre and a.filtre not in cle: continue
        if i % n != k - 1: continue
        dest = os.path.join(a.out, cle + ('.png' if a.png else '.webp'))
        if os.path.exists(dest) and not a.force: continue
        t0 = time.time(); T = mk()
        png = dest if a.png else os.path.join(os.environ.get('TMPDIR', '/dev/shm'), cle + '.png')
        rendu.rendre(T, png, taille=a.taille, gain=a.gain)
        if not a.png: Image.open(png).save(dest, 'WEBP', quality=84, alpha_quality=100, method=5); os.remove(png)
        print('%-28s %5.1fs  %6.1f Ko  (total %.0fs)' % (cle, time.time() - t0, os.path.getsize(dest) / 1024, time.time() - t00), flush=True)
    print('FINI', time.time() - t00)
