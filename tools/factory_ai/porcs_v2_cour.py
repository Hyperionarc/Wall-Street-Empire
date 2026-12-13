#!/usr/bin/env python3
"""Ferme de cochons v2 : la cour de gravier à gauche du bâtiment est trop grande et vide (retour de Rémy : « gravier inutile à gauche du bâtiment »).
On en fait de l'HERBE sur ses 18 premiers mètres (côté pointe gauche du terrain), en gardant une dalle de gravier autour de la cuve ; l'herbe est synthétisée par
patchs copiés de l'herbe éclairée du liseré le long du bâtiment (même texture, même teinte, mêmes brins), l'éclairage et les ombres du gravier d'origine sont conservés.
    /root/imggen/venv/bin/python porcs_v2_cour.py"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
T3 = os.path.join(ICI, 'travail', 'v3')


def cam():
    from gabarit_iso import Cam
    return Cam(6, 6, (1024 - 64) * 2 / 12, 1024, 640, marge_bas=24)


def herbe_cour(rgba, graine=3, u_max=19.0, pad_cuve=5.2, rapport=None):
    c = cam(); a = np.asarray(rgba.convert('RGBA')).copy(); rgb = a[..., :3].astype(float); H, W = a.shape[:2]
    lab = rgb2lab(rgb / 255.0); yy, xx = np.mgrid[0:H, 0:W]
    # zone cible : gravier de la cour (u < u_max) sauf dalle de gravier autour de la cuve (rond de pad_cuve m) ; le gravier = gris peu saturé
    s_ = (yy - c.oy) / c.ky; d_ = (xx - c.ox) / c.kx; u = (s_ + d_) / 2; v = (s_ - d_) / 2
    gravier = (np.hypot(lab[..., 1], lab[..., 2]) < 7) & (lab[..., 0] > 45) & (a[..., 3] > 200) & (v > 44.5)
    cuve_xy = c.p(11.5, 51.0, 0); haut = c.p(11.5, 51.0, 3.0)
    cuve = np.zeros((H, W), bool); im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    for z in np.linspace(0, 3.6, 8): dr.ellipse([cuve_xy[0] - 3.6 * c.kx * 1.0, c.p(11.5, 51.0, z)[1] - 3.6 * c.ky * 1.0, cuve_xy[0] + 3.6 * c.kx * 1.0, c.p(11.5, 51.0, z)[1] + 3.6 * c.ky * 1.0], fill=255)
    cuve = np.asarray(im) > 0
    pad = ((u - 11.5) ** 2 + (v - 51.0) ** 2) < pad_cuve ** 2
    cible = gravier & (u < u_max) & ~pad & ~ndi.binary_dilation(cuve, iterations=2)
    # on ne touche pas la bande d'herbe du bord : le gravier est une région connexe, on garde seulement ses pixels
    cible = ndi.binary_opening(cible, iterations=2)
    # herbe source : pixels verts éclairés du liseré le long du mur (mêmes lumière et brins)
    verte = (lab[..., 1] < -8) & (lab[..., 2] > 28) & (lab[..., 0] > 52) & (lab[..., 0] < 80) & (a[..., 3] > 200)
    src = verte & (xx > 290) & (xx < 500) & (yy > 350) & (yy < 480)
    P = 12; ok = ndi.binary_erosion(src, structure=np.ones((P, P)))
    ys, xs = np.nonzero(ok)
    if len(xs) < 20: raise SystemExit('pas assez d\'herbe source')
    rnd = np.random.RandomState(graine)
    out = rgb.copy(); poids = np.zeros((H, W)); acc = np.zeros((H, W, 3))
    # fenêtre de fondu (hanning 2D) pour mélanger les patchs
    w1 = np.hanning(P + 2)[1:-1]; win = np.outer(w1, w1)[..., None]
    zy, zx = np.nonzero(cible); y0, y1, x0, x1 = zy.min() - P, zy.max() + P, zx.min() - P, zx.max() + P
    for yb in range(max(0, y0), min(H - P, y1), P // 2):
        for xb in range(max(0, x0), min(W - P, x1), P // 2):
            if not cible[yb:yb + P, xb:xb + P].any(): continue
            k = rnd.randint(len(xs)); sx, sy = xs[k] - P // 2, ys[k] - P // 2
            acc[yb:yb + P, xb:xb + P] += rgb[sy:sy + P, sx:sx + P] * win; poids[yb:yb + P, xb:xb + P] += win[..., 0]
    tex = acc / np.maximum(poids, 1e-6)[..., None]
    # éclairage d'origine : le gravier porte l'ombre de la cuve et des balles ; on la reporte (luminance relative au gravier éclairé voisin)
    Lg = lab[..., 0]; ref = np.median(Lg[gravier & ~ndi.binary_dilation(cuve, iterations=40) & (u < u_max + 10)])
    rel = np.clip(ndi.gaussian_filter(Lg, 1.2) / ref, 0.45, 1.15)
    tex = tex * rel[..., None] ** 1.0
    # variation basse fréquence (touffes) pour ne pas voir la répétition
    bruit = ndi.gaussian_filter(rnd.randn(H, W), 9); bruit = bruit / (np.abs(bruit).max() + 1e-6)
    tex = tex * (1 + 0.10 * bruit[..., None])
    m = ndi.gaussian_filter(cible.astype(float), 1.1)
    # bord de la zone vers le gravier restant : fondu sur 3 px (déjà inclus dans le flou), bord vers le liseré d'herbe : continuité
    out = rgb * (1 - m[..., None]) + tex * m[..., None]
    a[..., :3] = np.clip(out, 0, 255).astype('uint8')
    if rapport is not None: rapport.update(px_gravier_en_herbe=int(cible.sum()), u_max=u_max)
    return Image.fromarray(a, 'RGBA'), cible


if __name__ == '__main__':
    base = Image.open(os.path.join(T3, 'cochons_base', 'ferme_cochons_ext_v2_base.png')); im, m = herbe_cour(base, rapport={})
    im.save(os.path.join(T3, 'cochons_base', 'ferme_cochons_ext_v2_base_herbe.png')); print('ok', int(m.sum()))
