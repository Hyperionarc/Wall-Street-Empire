#!/usr/bin/env python3
"""Camion-silo pneumatique (aliment du betail) a partir du sprite de la citerne a lait : cuve peinte blanc mat (plus de chrome), 3 trappes de chargement rondes sur le dessus, collier et echelle conserves, sans aucune marque."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi


def masque_cuve(spr):
    a = np.asarray(spr.convert('RGBA')).astype(float); rgb = a[..., :3]; A = a[..., 3] > 200; L = rgb @ np.array([.299, .587, .114]); ch = rgb.max(2) - rgb.min(2)
    m = ndi.binary_opening(A & (ch < 24) & (L > 88), iterations=2); lab, n = ndi.label(m); k = 1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))); T = lab == k
    T = ndi.binary_fill_holes(ndi.binary_closing(T, iterations=4)); ex = Image.new('L', (T.shape[1], T.shape[0]), 0)
    ImageDraw.Draw(ex).polygon([(0, 190), (284, 236), (284, 244), (398, 318), (398, 450), (0, 450)], fill=255); ImageDraw.Draw(ex).rectangle([0, 0, 250, 260], fill=255)
    return T & ~(np.asarray(ex) > 0)


def camion_aliment(spr):
    """spr : sprite RGBA 914x690 de la citerne (apres ferme_trous). Retourne le sprite du camion-silo pneumatique."""
    a = np.asarray(spr.convert('RGBA')).astype(float); T = masque_cuve(spr); rgb = a[..., :3]; L = rgb @ np.array([.299, .587, .114])
    Lb = ndi.gaussian_filter(L, 7); Lf = L - ndi.gaussian_filter(L, 2.0)                                   # ombrage lent (cylindre) + detail fin
    ref = np.percentile(Lb[T], 60); sh = np.clip(0.90 + 0.45 * (Lb / ref - 1), 0.62, 1.06)           # peinture mate : relief doux, pas de reflets chromes
    blanc = np.array([236, 236, 231], float); teinte = np.array([-5, -2, 4], float) * (1 - sh)[..., None] * 3
    new = blanc[None, None, :] * sh[..., None] + teinte + (Lf * 0.25)[..., None]
    # le bas de la cuve (cote ombre) legerement plus sombre et froid
    out = rgb.copy(); w = ndi.gaussian_filter(T.astype(float), 1.0)[..., None]; out = out * (1 - w) + new * w
    im = Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'), 'RGBA')
    # trappes de chargement rondes (3) le long de l'axe superieur, plus bande de repartition
    S = 3; lay = Image.new('RGBA', (im.width * S, im.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y) in ((462, 214), (548, 168), (628, 128)):
        if not T[y, x]: continue
        for (rx, ry, col) in ((38, 19, (150, 154, 158)), (33, 16.5, (120, 124, 128)), (26, 13, (86, 90, 94))):
            d.ellipse([(x - rx) * S, (y - ry + 3 * (rx == 38)) * S, (x + rx) * S, (y + ry + 3 * (rx == 38)) * S], fill=col + (255,))
        d.ellipse([(x - 20) * S, (y - 10) * S, (x + 20) * S, (y + 8) * S], outline=(120, 124, 128, 255), width=S)          # couvercle charniere
        d.line([((x - 10) * S, (y - 2) * S), ((x + 14) * S, (y - 8) * S)], fill=(190, 194, 198, 255), width=2 * S)            # poignee
    lay = lay.resize(im.size, Image.LANCZOS); al = np.asarray(lay).copy(); mk = ndi.binary_dilation(T, iterations=2)
    al[..., 3] = np.where(mk, al[..., 3], 0); im.alpha_composite(Image.fromarray(al, 'RGBA')); return im, T


if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    im = Image.open('/home/user/U2/assets/phase2_hd_cloud/pilote/vehicules/camion_citerne.png').convert('RGBA'); out, T = camion_aliment(im)
    bg = Image.new('RGBA', out.size, (120, 160, 120, 255)); bg.alpha_composite(out); bg.convert('RGB').save('/tmp/claude-0/s/008671911035/scratchpad/camion_aliment.png')
