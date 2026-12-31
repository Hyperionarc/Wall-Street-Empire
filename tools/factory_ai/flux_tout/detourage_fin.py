#!/usr/bin/env python3
"""Détourage des bâtiments sur fond gris uni, avec les éléments fins (mâts, drapeaux, pylônes, antennes) et ce qui dépasse du toit (climatiseurs, garde-corps).
L'ancien détourage (vaches/declinaison.py:detourer) était borné au gabarit et ouvrait le masque : mâts coupés, climatiseurs rabotés, corniches crénelées (première cause de refus à l'audit du 30/12).
Principe : le fond est uni, donc l'opacité se lit dans l'écart au fond.
 - dans le gabarit : l'intérieur est plein, le bord suit l'écart au fond ;
 - au-dessus de la silhouette du gabarit (ciel : aucune ombre possible) : tout ce qui se détache du fond ET touche le bâtiment est gardé ;
 - sur les côtés et en bas (ombre au sol) : borné au gabarit + 3 px.
    python3 detourage_fin.py brut.png gabarit_alpha.png sortie.png"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def fond_local(rgb, ga):
    """Fond gris lissé (léger dégradé possible) : moyenne floue des pixels loin du bâtiment, prolongée dessous."""
    loin = ~ndi.binary_dilation(ga, iterations=30); med = np.median(rgb[loin], axis=0) if loin.any() else np.array([205.0] * 3)
    ok = loin & (np.abs(rgb - med).max(-1) < 14); w = ndi.gaussian_filter(ok.astype(float), 40)
    return np.dstack([(ndi.gaussian_filter(np.where(ok, rgb[..., c], 0.0), 40) + med[c] * 0.02) / (w + 0.02) for c in range(3)])


def detourer(brut, gab_rgba, haut=70, cote=3):
    ga = np.asarray(gab_rgba)[..., 3] > 127; rgb = np.asarray(brut.convert('RGB')).astype(float); H, W = ga.shape
    bg = fond_local(rgb, ga); d = np.abs(rgb - bg).max(-1); doux = np.clip((d - 7) / 20, 0, 1)
    plein = ndi.binary_erosion(ga, iterations=4)
    ciel = np.zeros_like(ga); sommet = np.where(ga.any(0), ga.argmax(0), H)                      # première ligne du gabarit par colonne
    gx = np.nonzero(ga.any(0))[0]; larg = max(1, gx[-1] - gx[0]) if len(gx) else 1
    yy = np.arange(H)[:, None]; bas_dalle = np.nonzero(ga.any(1))[0][-1] - 0.25 * larg - 6 if len(gx) else H   # la dalle (losange) occupe le bas : pas de débordement libre autour d'elle
    ciel = (yy < sommet[None, :]) & (yy >= sommet[None, :] - haut) & (yy < bas_dalle - 0.12 * larg) & ga.any(0)[None, :]
    fins = ga & ~ndi.binary_opening(ga, structure=np.ones((9, 9))); fins = ndi.binary_dilation(fins, iterations=6)
    zone = ndi.binary_dilation(ga, iterations=cote) | ciel | (fins & (yy < bas_dalle))
    haut_voisin = ndi.minimum_filter1d(sommet, 2 * int(0.15 * larg) + 1); pied = sommet > haut_voisin + 60 + 0.1 * larg                    # colonnes au pied d'un mur plus haut : c'est là que tombe l'ombre du bâtiment, jamais sur le toit principal
    g = rgb.mean(-1); ec = np.sqrt(np.maximum(0, ndi.uniform_filter(g * g, 9) - ndi.uniform_filter(g, 9) ** 2))
    portee = ndi.binary_dilation(ndi.binary_opening((g < 0.93 * bg.mean(-1)) & (ec < 4) & ~ga, iterations=3), iterations=8) & pied[None, :]   # grande plage lisse plus sombre que le fond = ombre portée
    voile = ciel & (portee | ~ndi.binary_dilation(d > 26, iterations=3)); doux = np.where(voile, 0, doux)        # ciel : une ombre ou un voile diffus peint sur le fond n'est pas un objet
    fort = plein | ((doux > 0.35) & zone); lab, n = ndi.label(fort, structure=np.ones((3, 3)))
    if n:                                                                                          # seulement ce qui touche le corps du bâtiment (plus de balise flottante ni de poussière)
        garde = np.unique(lab[plein]) if plein.any() else [1 + int(np.argmax(ndi.sum(fort, lab, range(1, n + 1))))]; fort = np.isin(lab, garde[garde > 0] if isinstance(garde, np.ndarray) else garde)
    fort = ndi.binary_fill_holes(fort) & (ga | (doux > 0.15)) | plein
    al = np.where(plein, 1.0, doux) * ndi.binary_dilation(fort, iterations=1) * zone
    # couronne hors gabarit sur les côtés et en bas : l'ombre au sol (grise, peu colorée) n'est pas du bâtiment
    ch = rgb.max(-1) - rgb.min(-1); ombre = zone & ~ga & ~ciel & ~fins & (ch < 22); al[ombre] = 0
    lisse = ndi.gaussian_filter(al, 0.6); al = np.where(plein, 1.0, np.where(fins | ciel, al, lisse)); al[al < 0.06] = 0
    creux, nc = ndi.label(al < 0.5); tc = np.bincount(creux.ravel()); petits = np.isin(creux, np.nonzero(tc < 260)[0]) & (creux > 0) & ndi.binary_fill_holes(al >= 0.5)      # petits trous du gris du fond dans un climatiseur ou une corniche
    al[petits] = 1.0; plein = plein | petits
    a = np.maximum(al, 0.25)[..., None]; net = np.where(plein[..., None], rgb, (rgb - (1 - a) * bg) / a)                    # couleur débarrassée du gris du fond
    return Image.fromarray(np.dstack([net.clip(0, 255), al * 255]).astype(np.uint8), 'RGBA'), al > 0.5


if __name__ == '__main__':
    detourer(Image.open(sys.argv[1]), Image.open(sys.argv[2]).convert('RGBA'))[0].save(sys.argv[3])
