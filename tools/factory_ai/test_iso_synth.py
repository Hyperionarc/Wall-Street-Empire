#!/usr/bin/env python3
"""Preuve du correctif iso v2 sur vérité terrain : on fabrique des volumes (boîtes pleines ou à moitié, tours centrales) rendus en projection orthographique à la pente source p
(0,60 à 0,78 : celles des sprites du jeu), et le MÊME volume rendu à la pente cible 0,5 (la vérité). On compare à la vérité, par IoU de silhouette et erreur moyenne d'ombrage :
  (a) le traitement actuel du build : écrasement uniforme sy = 0,5 / p ;
  (b) iso v2 : sy sous le centre de dalle, su (iso_geom.su_formule) au-dessus.
Usage : python3 tools/factory_ai/test_iso_synth.py [--json]   -> code de sortie 1 si v2 n'est pas nettement meilleur. Utilisé par wall-street-empire/tools/tests/t146_iso_v2.js."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import iso_geom as G

W, H, A, YC = 1600, 1500, 300.0, 1000


def rendre(p, phi, hz, tour=False):
    e = math.asin(p); ce = math.cos(e)
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    def P(u, v, z): return (W / 2 + (u - v) / 2 * A, YC + (u + v) / 2 * A * p - z * A * ce)
    boites = [(phi, hz)] if not tour else [(0.9, 0.25), (0.18, hz)]
    for f, h in boites:
        for pts, c in (([(-f, -f, h), (f, -f, h), (f, f, h), (-f, f, h)], 200), ([(-f, f, 0), (f, f, 0), (f, f, h), (-f, f, h)], 150), ([(f, -f, 0), (f, f, 0), (f, f, h), (f, -f, h)], 100)):
            d.polygon([P(*q) for q in pts], fill=c)
    return np.array(im).astype(float)


def remapper(src, sy, su):
    out = np.zeros_like(src)
    top = int(math.ceil(YC * su)); ycp = float(top)
    for yo in range(src.shape[0]):
        dd = yo - ycp
        ys = YC + dd / (su if dd < 0 else sy)
        yi = int(round(ys))
        if 0 <= yi < src.shape[0]:
            out[yo] = src[yi]
    # recaler : le centre de dalle de la sortie est à ycp, la vérité l'a à YC
    sh = int(round(ycp - YC))
    return np.roll(out, -sh, axis=0) if sh else out


def score(a, b):
    ia, ib = a > 0, b > 0
    return (ia & ib).sum() / max(1, (ia | ib).sum()), float(np.abs(a - b).mean())


def lancer(hors_calibrage=False):
    """hors_calibrage : pentes, largeurs de volume et hauteurs que la formule n'a jamais vues (phi = 0,55 a été réglé sur le premier jeu)."""
    cas = []
    for p in ((0.64, 0.72) if hors_calibrage else (0.60, 0.68, 0.78)):
        for tour in (False, True):
            for phi in (((0.35, 0.8) if not tour else (1.0,)) if hors_calibrage else ((1.0, 0.6) if not tour else (1.0,))):
                for hz in ((0.6, 1.2, 2.2) if hors_calibrage else (0.4, 0.8, 1.5, 3.0)):
                    src = rendre(p, phi, hz, tour); vrai = rendre(0.5, phi, hz, tour)
                    ys = np.where(src.max(1) > 0)[0]; R = (YC - ys.min()) / A
                    sy = 0.5 / p; su = G.su_formule(p, R)
                    iou_a, err_a = score(remapper(src, sy, sy), vrai)
                    iou_b, err_b = score(remapper(src, sy, su), vrai)
                    cas.append(dict(p=p, tour=tour, phi=phi, hz=hz, su=round(su, 3), iou_actuel=round(iou_a, 3), iou_v2=round(iou_b, 3), err_actuel=round(err_a, 2), err_v2=round(err_b, 2)))
    return cas


def bilan(cas):
    m = lambda k: float(np.mean([c[k] for c in cas]))
    return dict(n=len(cas), iou_actuel=round(m('iou_actuel'), 3), iou_v2=round(m('iou_v2'), 3), err_actuel=round(m('err_actuel'), 2), err_v2=round(m('err_v2'), 2),
               pires_v2=min(c['iou_v2'] for c in cas), cas_ou_v2_pire=sum(1 for c in cas if c['iou_v2'] < c['iou_actuel'] - 0.005), cas=cas)


if __name__ == '__main__':
    res = bilan(lancer()); hc = bilan(lancer(True)); res['hors_calibrage'] = {k: v for k, v in hc.items() if k != 'cas'}; cas = res['cas']
    if '--json' in sys.argv:
        print(json.dumps(res))
    else:
        for c in cas:
            print(c)
        print({k: v for k, v in res.items() if k != 'cas'})
    ok = res['iou_v2'] > res['iou_actuel'] + 0.10 and res['err_v2'] < res['err_actuel'] * 0.6 and res['cas_ou_v2_pire'] == 0 and hc['iou_v2'] > hc['iou_actuel'] + 0.08 and hc['cas_ou_v2_pire'] == 0
    sys.exit(0 if ok else 1)
