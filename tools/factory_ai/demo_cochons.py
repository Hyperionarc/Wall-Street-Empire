#!/usr/bin/env python3
"""Pose le bétail PAR CODE sur la ferme 6x6 (version de démo) : porcs isolés (assets/phase2_hd_cloud/porc_1..4.png), échelle métrique tirée du contrat,
placés dans les enclos du gabarit (zones en mètres), distance mini en mètres (pas d'empilement), tri par profondeur. Écrit le PNG de démo + _meta/<nom>_porcs.json.
    /root/imggen/venv/bin/python demo_cochons.py fpig_6x6 [n_porcs]"""
import json, math, os, random, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
import scenes_pilote as SP
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud'); PIL_D = os.path.join(D, 'pilote')
POIDS = [0.40, 0.30, 0.20, 0.10]
LONG_PORC = K.OBJ['porc_long']


def dans(poly, u, v):
    n = len(poly); c = False
    for i in range(n):
        (a, b), (c2, d) = poly[i], poly[(i + 1) % n]
        if (b > v) != (d > v) and u < (c2 - a) * (v - b) / (d - b) + a:
            c = not c
    return c


def pose(nom, n=None, graine=11, dmin_m=2.7):
    sc, meta = SP.SCENES[nom]()
    cam = sc.cam
    zones = meta['zones']
    anc = json.load(open(os.path.join(D, 'ancres.json')))
    rnd = random.Random(graine)
    # effectif réparti : enclos 10 porcs, paddock 12, par défaut ; le total reste dans la fourchette 65-100 demandée
    quota = {k: (12 if k == 'paddock' else 10) for k in zones}
    pts = []
    for k, poly in zones.items():
        us = [p[0] for p in poly]; vs = [p[1] for p in poly]; got = []
        for _ in range(20000):
            if len(got) >= quota[k]: break
            u, v = rnd.uniform(min(us), max(us)), rnd.uniform(min(vs), max(vs))
            if dans(poly, u, v) and all(math.hypot(u - a, v - b) >= dmin_m for a, b in got + [(p[0], p[1]) for p in pts]):
                got.append((u, v))
        pts += [(u, v, k) for u, v in got]
    if n: pts = pts[:n]
    pts.sort(key=lambda p: p[0] + p[1])
    base = Image.open(os.path.join(PIL_D, nom + '_sans_porcs.png')).convert('RGBA')
    out = base.copy(); boites = []; larg = []
    echelle = cam.kz / (anc['porc_1.png']['echelle_px_par_m'])     # 1 m de porc = kz px de hauteur (convention du jeu : 8,09 px/m au zoom de base, FARM_M)
    for (u, v, k) in pts:
        pose_n = rnd.choices([1, 2, 3, 4], POIDS)[0]; key = f'porc_{pose_n}'
        s = Image.open(os.path.join(D, key + '.png')).convert('RGBA')
        sz = (max(1, round(s.width * echelle)), max(1, round(s.height * echelle)))
        flip = rnd.random() < 0.5
        x, y = cam.p(u, v)
        a = anc[key + '.png']; ax, ay = a['ancre_x'] * echelle, a['ancre_y'] * echelle
        for sub in ('ombres', ''):
            f = os.path.join(D, sub, key + '.png') if sub else os.path.join(D, key + '.png')
            if not os.path.exists(f): continue
            t = Image.open(f).convert('RGBA').resize(sz, Image.LANCZOS)
            if flip: t = t.transpose(Image.FLIP_LEFT_RIGHT)
            axx = sz[0] - ax if flip else ax
            out.alpha_composite(t, (round(x - axx), round(y - ay)))
        boites.append(dict(u=round(u, 2), v=round(v, 2), enclos=k, pose=pose_n, x=round(x - (sz[0] - ax if flip else ax)), y=round(y - ay), w=sz[0], h=sz[1]))
        larg.append(sz[0])
    out.quantize(colors=256, method=Image.FASTOCTREE, dither=Image.NONE).save(os.path.join(PIL_D, nom + '.png'), optimize=True)   # fpig_6x6.png = version de démo (porcs inclus)
    shutil.copy(os.path.join(PIL_D, '_meta', nom + '_sans_porcs.json'), os.path.join(PIL_D, '_meta', nom + '.json'))
    an = json.load(open(os.path.join(PIL_D, 'ancres.json'))); an[nom + '.png'] = an[nom + '_sans_porcs.png']; json.dump(an, open(os.path.join(PIL_D, 'ancres.json'), 'w'), indent=1)
    json.dump(dict(n=len(pts), dmin_m=dmin_m, echelle=echelle, largeur_moy_px=float(np.mean(larg)), porcs=boites, long_porc_m=LONG_PORC, kz=cam.kz),
              open(os.path.join(PIL_D, '_meta', nom + '_porcs.json'), 'w'), indent=1)
    return len(pts), float(np.mean(larg))


if __name__ == '__main__':
    print(pose(sys.argv[1] if len(sys.argv) > 1 else 'fpig_6x6', int(sys.argv[2]) if len(sys.argv) > 2 else None))
