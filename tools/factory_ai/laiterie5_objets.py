#!/usr/bin/env python3
"""Détourage des sprites d'ouvriers v5/v6 (brut FLUX travail/v5/out/<nom>_<seed>.png) -> assets/phase2_hd_cloud/pilote/laiterie_v5/<nom>_<seed>.png + .json.   laiterie5_objets.py nom:seed ...
Détourage par couleur (fond gris uni + ombre au sol) : saturé = combinaison bleue / peau / bois ; très clair = casquette, bottes ; très sombre = lame, pneu. L'ombre au sol (gris plus sombre, peu saturé) est écartée.
On garde la plus grosse pièce + toutes celles qui la touchent (à ~14 px) : un ouvrier + son outil forment une seule silhouette, rien n'est rogné par le gabarit."""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_objets_laiterie5 as O5
import scenes_objets_laiterie3 as O
import laiterie3_objets as LO
SORTIE5 = os.path.join(LO.RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v5')


def decoupe(nom, seed):
    s = O.gabarit_objet(nom); cam = s.cam
    br = Image.open(os.path.join(ICI, 'travail', 'v5', 'out', f'{nom}_{seed}.png')).convert('RGB')
    if br.size != (cam.W, cam.H): br = br.resize((cam.W, cam.H), Image.LANCZOS)
    a = np.asarray(br).astype(int); H, W = a.shape[:2]
    bord = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]); bg = np.median(bord, axis=0); bl = float(bg @ [0.299, 0.587, 0.114])
    lum = a @ np.array([0.299, 0.587, 0.114]); sat = a.max(2) - a.min(2)
    fg = (sat > 30) | (lum > bl + 24) | (lum < bl - 75)
    tpl = np.asarray(s.masque_volumes()) > 40; dist = np.abs(a - bg).max(2); fg |= (dist > 22) & ndi.binary_dilation(tpl, iterations=int(os.environ.get('DIL', '9')))
    fg = ndi.binary_closing(fg, iterations=2); fg = ndi.binary_opening(fg, iterations=1)
    lab, n = ndi.label(fg)
    if n == 0: return None
    t = ndi.sum(fg, lab, range(1, n + 1)); big = 1 + int(np.argmax(t)); zone = ndi.binary_dilation(lab == big, iterations=16)
    keep = np.zeros_like(fg)
    for i in range(1, n + 1):
        if t[i - 1] >= 120 and (zone & (lab == i)).any(): keep |= (lab == i)
    fg = ndi.binary_fill_holes(ndi.binary_closing(keep, iterations=3))
    al = ndi.gaussian_filter(fg.astype(float), 0.8); ombre = (sat < 16) & (lum < bl - 12) & (lum > bl - 75) & ~ndi.binary_dilation(tpl, iterations=1); al = np.where(ombre, al * 0.28, al); ys, xs = np.nonzero(fg)
    box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(W, xs.max() + 5), min(H, ys.max() + 5))
    im = Image.fromarray(np.dstack([a, al * 255]).astype('uint8'), 'RGBA').crop(box); anc = (cam.ox - box[0], cam.oy - box[1])
    meta = dict(nom=nom, seed=seed, taille=list(im.size), ancre_sol=[round(anc[0], 1), round(anc[1], 1)], kx_gen=O.KX_GEN[nom], dims_m=list(O.DIMS[nom]), cap=O.OBJ[nom][4], gabarit_box=[int(x) for x in box])
    os.makedirs(SORTIE5, exist_ok=True); f = os.path.join(SORTIE5, f'{nom}_{seed}.png'); im.save(f); json.dump(meta, open(f[:-4] + '.json', 'w'), indent=1)
    return im, meta


if __name__ == '__main__':
    for it in sys.argv[1:]:
        nom, sd = it.split(':'); r = decoupe(nom, int(sd))
        print(nom, sd, r[0].size, 'pièces/bord/trous =', LO.controle(r[0])) if r else print(nom, sd, 'ÉCHEC')
