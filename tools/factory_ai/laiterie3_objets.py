#!/usr/bin/env python3
"""Sprites isolés de la laiterie v3 (vaches de face / de dos, ouvriers) : brut FLUX (fond gris) -> sprite détouré RGBA recadré + ancre au sol (méthode de porcs_v3_objets.finalise_objet3, gabarits de scenes_objets_laiterie3).
Sortie : assets/phase2_hd_cloud/pilote/laiterie_v3/<nom>_<seed>.png + .json (ancre_sol, kx_gen, dims_m, cap). Contrôle : une seule pièce, non coupé, sans trou, planche de contact pour la lecture à l'œil.
    /root/imggen/venv/bin/python laiterie3_objets.py nom:seed [...]        |   --planche nom1 nom2 ... (planche de contact)"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_objets_laiterie3 as O
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SORTIE = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v3')
T4 = os.path.join(ICI, 'travail', 'v4')


def finalise_objet(nom, seed, brut=None, sortie=SORTIE):
    s = O.gabarit_objet(nom); cam = s.cam; tpl = np.asarray(s.masque_volumes()) > 40
    br = Image.open(brut or os.path.join(T4, 'out', f'{nom}_{seed}.png')).convert('RGB')
    if br.size != (cam.W, cam.H): br = br.resize((cam.W, cam.H), Image.LANCZOS)
    a = np.asarray(br).astype(int)
    bordure = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]); bg = np.median(bordure, axis=0)
    dist = np.abs(a - bg).max(axis=2)
    fg = (dist > 22) & ndi.binary_dilation(tpl, iterations=18)
    lab, n = ndi.label(fg)
    if n == 0: return None
    tailles = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (1 + int(np.argmax(tailles)))
    fg = ndi.binary_fill_holes(fg); fg = ndi.binary_opening(fg, iterations=1)
    al = ndi.gaussian_filter(fg.astype(float), 0.8)
    ys, xs = np.nonzero(fg); box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(cam.W, xs.max() + 5), min(cam.H, ys.max() + 5))
    rgba = np.dstack([a, al * 255]).astype('uint8'); im = Image.fromarray(rgba, 'RGBA').crop(box)
    anc = (cam.ox - box[0], cam.oy - box[1])
    meta = dict(nom=nom, seed=seed, taille=list(im.size), ancre_sol=[round(anc[0], 1), round(anc[1], 1)], kx_gen=O.KX_GEN[nom], dims_m=list(O.DIMS[nom]), cap=O.OBJ[nom][4], gabarit_box=[int(x) for x in box])
    if sortie:
        os.makedirs(sortie, exist_ok=True); f = os.path.join(sortie, f'{nom}_{seed}.png'); im.save(f); json.dump(meta, open(f[:-4] + '.json', 'w'), indent=1)
    return im, meta


def controle(im):
    a = np.asarray(im.getchannel('A')); op = a > 128; lab, n = ndi.label(op)
    bord = int((a[0] > 0).sum() + (a[-1] > 0).sum() + (a[:, 0] > 0).sum() + (a[:, -1] > 0).sum()); trous = int((ndi.binary_fill_holes(op) & ~op).sum())
    return n, bord, trous


def planche(noms, sortie, h=420):
    ims = []
    for n in noms:
        f = os.path.join(SORTIE, n + '.png')
        if os.path.exists(f): ims.append((n, Image.open(f).convert('RGBA')))
    W = sum(int(i.width * h / i.height) + 10 for _, i in ims) + 10
    P = Image.new('RGB', (max(W, 100), h + 30), (210, 210, 210)); d = ImageDraw.Draw(P); x = 10
    for n, i in ims:
        j = i.resize((int(i.width * h / i.height), h), Image.LANCZOS); P.paste(j, (x, 22), j); d.text((x, 4), n, fill=(0, 0, 0)); x += j.width + 10
    P.save(sortie)


if __name__ == '__main__':
    if sys.argv[1] == '--planche': planche(sys.argv[3:], sys.argv[2]); sys.exit()
    for it in sys.argv[1:]:
        nom, sd = it.split(':'); r = finalise_objet(nom, int(sd))
        print(nom, sd, r[0].size, 'pièces/bord/trous =', controle(r[0])) if r else print(nom, sd, 'ÉCHEC')
