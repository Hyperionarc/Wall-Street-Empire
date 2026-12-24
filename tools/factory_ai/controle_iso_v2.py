#!/usr/bin/env python3
"""Contrôle de livraison d'un sprite v2 (banque, éolienne) : reproduit la détection du build (wall-street-empire/tools/build.py : _diamond = rangée la plus large, alpha > 40)
et compare au losange attendu (centre de dalle, largeur = ppc), puis lance asset_qa.analyse (pente 0,50, flanc, coupe, centrage).
Usage : python3 tools/factory_ai/controle_iso_v2.py <png> --ppc 792 --yc 497
Code de sortie 1 si la rangée la plus large n'est pas celle de la dalle (le jeu caserait le sprite de travers) ou si l'image est coupée."""
import sys, os, argparse
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def diamond(im):
    a = np.array(im.getchannel('A')) > 40; h, w = a.shape; ext = []
    for y in range(h):
        xs = np.where(a[y, ::2])[0] * 2
        ext.append((xs.min(), xs.max()) if len(xs) else None)
    mw = max(e[1] - e[0] for e in ext if e); ys = [y for y, e in enumerate(ext) if e and (e[1] - e[0]) >= mw - 3]
    return min(ext[y][0] for y in ys), max(ext[y][1] for y in ys), sum(ys) / len(ys), (min(ys), max(ys)), mw


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('png'); ap.add_argument('--ppc', type=int, required=True); ap.add_argument('--yc', type=float, required=True); a = ap.parse_args()
    im = Image.open(a.png).convert('RGBA'); w, h = im.size
    xl, xr, ym, (y0, y1), mw = diamond(im)
    bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    ok = True; msg = []
    if abs((xr - xl) - a.ppc) > 0.02 * a.ppc: ok = False; msg.append('largeur du losange %d px (attendu %d)' % (xr - xl, a.ppc))
    if abs(ym - a.yc) > 0.012 * a.ppc: ok = False; msg.append('rangée du centre %.1f (attendu %.1f) : la rangée la plus large n\'est pas celle de la dalle' % (ym, a.yc))
    marge = 6
    if bb[0] < marge or bb[1] < marge or bb[2] > w - marge or bb[3] > h - marge: ok = False; msg.append('contenu au bord de l\'image : bbox %s dans %dx%d' % (bb, w, h))
    print('taille', (w, h), 'bbox alpha>40', bb, 'rangée la plus large', round(ym, 1), '[%d-%d]' % (y0, y1), 'largeur', xr - xl, 'centre x', (xl + xr) / 2, 'centre image', w / 2)
    try:
        import asset_qa; print('asset_qa', asset_qa.analyse(a.png))
    except Exception as e: print('asset_qa indisponible', e)
    print('OK' if ok else 'ECHEC : ' + ' ; '.join(msg)); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
