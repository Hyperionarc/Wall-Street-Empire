#!/usr/bin/env python3
"""Sprites d'objets du site porcin v3 : brut FLUX (fond gris) -> sprite détouré RGBA recadré + ancre au sol (copie de fermes_post.finalise_objet pour les gabarits de scenes_objets_v3.py).
Sortie : assets/phase2_hd_cloud/pilote/vehicules_v3/<nom>.png + .json (ancre_sol, kx_gen, dims_m). Contrôle de chaque sprite (opaque, une seule pièce, pas de bord coupé).
    /root/imggen/venv/bin/python porcs_v3_objets.py nom:seed [nom:seed ...]        (nom = nom du sprite ; le gabarit se déduit : voiture_a -> voiture)"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_objets_v3 as O3
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SORTIE = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'vehicules_v3')
T3 = os.path.join(ICI, 'travail', 'v3')
GAB = {'voiture_a': 'voiture', 'voiture_b': 'voiture', 'voiture_c': 'voiture', 'ouvrier_orange': 'ouvrier'}


def finalise_objet3(nom, seed, brut=None, sortie=SORTIE):
    g = GAB.get(nom, nom); s = O3.gabarit_objet3(g); cam = s.cam
    tpl = np.asarray(s.masque_volumes()) > 40
    br = Image.open(brut or os.path.join(T3, 'out', f'{nom}_{seed}.png')).convert('RGB')
    if br.size != (cam.W, cam.H): br = br.resize((cam.W, cam.H), Image.LANCZOS)
    a = np.asarray(br).astype(int)
    bordure = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]); bg = np.median(bordure, axis=0)
    dist = np.abs(a - bg).max(axis=2)
    fg = (dist > 22) & ndi.binary_dilation(tpl, iterations=14)
    lab, n = ndi.label(fg)
    if n == 0: return None
    tailles = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (1 + int(np.argmax(tailles)))
    fg = ndi.binary_fill_holes(fg); fg = ndi.binary_opening(fg, iterations=1)
    al = ndi.gaussian_filter(fg.astype(float), 0.8)
    ys, xs = np.nonzero(fg); box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(cam.W, xs.max() + 5), min(cam.H, ys.max() + 5))
    rgba = np.dstack([a, al * 255]).astype('uint8'); im = Image.fromarray(rgba, 'RGBA').crop(box)
    anc = (cam.ox - box[0], cam.oy - box[1])
    meta = dict(nom=nom, seed=seed, taille=list(im.size), ancre_sol=[round(anc[0], 1), round(anc[1], 1)], kx_gen=O3.KX_GEN3[g], px_par_m_gen=O3.KX_GEN3[g], dims_m=list(O3.DIMS3[g]), gabarit=g,
                gabarit_box=[int(x) for x in box])
    if sortie:
        os.makedirs(sortie, exist_ok=True); f = os.path.join(sortie, nom + '.png'); im.save(f); json.dump(meta, open(f[:-4] + '.json', 'w'), indent=1)
    return im, meta


def controle(im):
    """(pièces, bord coupé en px, trous semi-transparents) : un sprite d'objet doit être une seule pièce, non coupé, sans trou."""
    a = np.asarray(im.getchannel('A')); op = a > 128; lab, n = ndi.label(op)
    bord = int((a[0] > 0).sum() + (a[-1] > 0).sum() + (a[:, 0] > 0).sum() + (a[:, -1] > 0).sum())
    trous = int((ndi.binary_fill_holes(op) & ~op).sum())
    return n, bord, trous


if __name__ == '__main__':
    for it in sys.argv[1:]:
        nom, sd = it.split(':'); r = finalise_objet3(nom, int(sd))
        if r: print(nom, sd, r[0].size, 'pièces/bord/trous =', controle(r[0]))
        else: print(nom, sd, 'ÉCHEC')
