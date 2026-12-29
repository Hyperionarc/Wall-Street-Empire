#!/usr/bin/env python3
"""Retouches locales (alpha) des sprites vaches déjà détourés, décidées après audit visuel (AUDIT_VACHES_V3).
Les originaux sont gardés dans travail/avant_retouche/ ; idempotent (repart toujours de l'original). Écrit final_hd/ ET final/ (mêmes dimensions pour les vaches).
Types : 'gris' (supprime le panneau gris de gabarit non détouré), 'brun' (supprime les pixels brun sombre : ovale de jarret, dewclaw détaché), 'effacer' (boîte entière).
    python3 vaches/retouches.py [--travail travail]"""
import argparse, os, shutil, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

RETOUCHES = {
    'vache_broute_E': [('brun', (230, 412, 258, 462))],
    'vache_couchee_E': [('combler', (322, 570, 386, 596)), ('effacer', (176, 548, 236, 606))],      # panneau sous le pis ; 2e touffe de queue (la queue finit sur la touffe verticale)
    'vache_marchef0_E': [('brun', (203, 551, 222, 568)), ('brun', (371, 593, 389, 608)), ('brun', (693, 615, 709, 628))],
}


def appliquer(a, ops):
    al = a[..., 3] > 127; rgb = a[..., :3].astype(float); mx = rgb.max(-1) / 255; mn = rgb.min(-1) / 255; sat = (mx - mn) / (mx + 1e-9)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    sup = np.zeros(al.shape, bool); rempl = []
    for typ, (x0, y0, x1, y1) in ops:
        z = np.zeros(al.shape, bool); z[y0:y1, x0:x1] = True
        if typ == 'combler': rempl.append(z)
        elif typ == 'effacer': sup |= z
        elif typ == 'gris': sup |= z & (sat < 0.09) & (mx > 0.35) & (mx < 0.93)
        elif typ == 'brun': sup |= z & (r > b + 6) & (mx < 0.62) & (sat > 0.15)
    sup = ndi.binary_dilation(sup, iterations=1) & al
    # l'écart créé : on garde la plus grosse composante (pas d'îlot résiduel)
    nouveau = al & ~sup
    lab, n = ndi.label(nouveau)
    if n > 1:
        tailles = np.bincount(lab.ravel())[1:]; nouveau = lab == (1 + int(tailles.argmax()))
    a = a.copy()
    if rempl:                                    # 'combler' : le panneau est repeint par interpolation (Telea) avec la peau voisine, opaque
        zz = np.any(rempl, axis=0); ys, xs = np.nonzero(zz); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        haut = a[y0 - 3, x0:x1, :3].astype(float); bas = a[y1 + 3, x0:x1, :3].astype(float); t = np.linspace(0, 1, y1 - y0)[:, None, None]
        remp = haut[None] * (1 - t) + bas[None] * t; remp = ndi.gaussian_filter(remp, (1.5, 2.5, 0))
        a[y0:y1, x0:x1, :3] = remp.astype(np.uint8); nouveau = nouveau | (zz & ndi.binary_dilation(al, iterations=4))
    a[..., 3] = np.where(nouveau, 255, 0)
    return a, int(al.sum() - nouveau.sum())


def adoucir(a):
    """Bord doux sans halo (demande de Rémy, 29/12) : alpha érodé de 1 px puis flou gaussien 1 px, et couleur des pixels de bord remplacée par celle du pixel intérieur le plus proche (plus de liseré clair sous la mâchoire/gorge)."""
    al = a[..., 3] > 127; inter = ndi.binary_erosion(al, iterations=2)
    if inter.sum() < 1000: return a
    _, (iy, ix) = ndi.distance_transform_edt(~inter, return_indices=True)
    out = a.copy(); zone = ndi.binary_dilation(al, iterations=2) & ~inter
    for c in range(3): out[..., c] = np.where(zone, a[..., c][iy, ix], a[..., c])
    mou = ndi.gaussian_filter(ndi.binary_erosion(al, iterations=1).astype(float), 1.0)
    out[..., 3] = np.clip(mou * 255 * 1.15, 0, 255).astype(np.uint8)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--travail', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'travail')); T = ap.parse_args().travail
    sauv = os.path.join(T, 'avant_retouche'); os.makedirs(sauv, exist_ok=True); bilan = {}
    for jid, ops in RETOUCHES.items():
        p = os.path.join(T, 'final_hd', jid + '.png'); o = os.path.join(sauv, jid + '.png')
        if not os.path.exists(p): continue
        if not os.path.exists(o): shutil.copy(p, o)
        a, n = appliquer(np.asarray(Image.open(o).convert('RGBA')), ops); im = Image.fromarray(a, 'RGBA')
        for d in ('final_hd', 'final'):
            q = os.path.join(T, d, jid + '.png'); im.save(q + '.tmp.png', optimize=True); os.replace(q + '.tmp.png', q)
        bilan[jid] = n; print(jid, n, 'px retirés')
    json.dump(bilan, open(os.path.join(sauv, 'bilan.json'), 'w'))
    # adoucissement du détourage de toutes les vaches SAUF debout_E (référence de qualité validée par Rémy : intacte) ; marqueur = empreinte du fichier déjà adouci (idempotent)
    import hashlib, glob
    mf = os.path.join(sauv, 'adouci.json'); marq = json.load(open(mf)) if os.path.exists(mf) else {}
    for p in sorted(glob.glob(os.path.join(T, 'final_hd', 'vache_*.png'))):
        jid = os.path.basename(p)[:-4]
        if jid == 'vache_debout_E': continue
        h = hashlib.sha1(open(p, 'rb').read()).hexdigest()
        if marq.get(jid) == h: continue
        im = Image.fromarray(adoucir(np.asarray(Image.open(p).convert('RGBA'))), 'RGBA')
        for d in ('final_hd', 'final'):
            q = os.path.join(T, d, jid + '.png'); im.save(q + '.tmp.png', optimize=True); os.replace(q + '.tmp.png', q)
        marq[jid] = hashlib.sha1(open(p, 'rb').read()).hexdigest(); print('adouci', jid)
    json.dump(marq, open(mf, 'w'))


if __name__ == '__main__': main()
