#!/usr/bin/env python3
"""Correction automatique d'un sprite hors contrat (mode « génération libre » ou sprite hérité) : écrasement vertical pour ramener la pente à celle du jeu,
puis découpe de tout ce qui dépasse sous les arêtes basses du losange (flanc). Les seuils et la pente viennent du contrat.
    python3 corrige_geometrie.py entree.png sortie.png      (affiche les mesures avant / après)
Limite connue : sur un sprite à flanc épais, la rangée « la plus large » inclut l'épaisseur ; la découpe retire le flanc mais le niveau du sol reste décalé de la demi-épaisseur
(la méthode propre est de régénérer avec gabarit : voir METHODE_ALIGNEE.md)."""
import os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
from verifier_regles import geometrie


def corrige(chemin_in, chemin_out):
    im = Image.open(chemin_in).convert('RGBA'); a = np.asarray(im.getchannel('A')) > 40
    g0 = geometrie(a); sy = 1.0
    if g0['pente'] and abs(g0['pente'] - K.PENTE) > K.TOL_PENTE:
        sy = K.PENTE / g0['pente']
        im = im.resize((im.width, max(1, round(im.height * sy))), Image.LANCZOS)
        a = np.asarray(im.getchannel('A')) > 40
    g1 = geometrie(a)
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W]
    demi = (g1['xr'] - g1['xl']) / 2
    interdit = (xx < g1['xl'] - 1) | (xx > g1['xr'] + 1) | (yy > g1['ym'] + (demi - np.abs(xx - g1['xc'])) * K.PENTE + 1.5)
    arr = np.asarray(im).copy(); arr[..., 3] = np.where(interdit, 0, arr[..., 3]); out = Image.fromarray(arr, 'RGBA')
    out.save(chemin_out)
    g2 = geometrie(np.asarray(out.getchannel('A')) > 40)
    return dict(avant=dict(pente=g0['pente'], epaisseur=g0['epaisseur_max']), sy=round(sy, 3), apres=dict(pente=g2['pente'], epaisseur=g2['epaisseur_max'], colonnes_flanc=g2['colonnes_flanc']))


if __name__ == '__main__':
    print(corrige(sys.argv[1], sys.argv[2]))
