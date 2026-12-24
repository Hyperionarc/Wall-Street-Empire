#!/usr/bin/env python3
"""Etalonnage « Anno » (cochons int v9 / ext v10) : courbe en S a plage dynamique elargie, lumiere chaude / ombre froide (virage partiel), vignettage doux,
poches de lumiere (lampes) + calque d'emission avec halo, reflets sur dalle humide. Ne touche JAMAIS au canal alpha ni aux pixels transparents."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def courbe(rgb, gamma=1.45, gain=1.14, sat=1.14, chaud=0.07, froid=0.08):
    """rgb flottant 0..1 : S-curve (ombres creusees, hautes lumieres tenues), virage chaud (hautes lumieres) / froid (ombres), saturation."""
    L = np.clip(lum(rgb), 1e-3, 1); y = np.clip(np.power(L, gamma) * gain, 0, 1); k = (y / L)[..., None]; out = rgb * k
    g = lum(out)[..., None]; out = g + (out - g) * sat
    w_h = np.clip((y - 0.45) / 0.5, 0, 1)[..., None] ** 1.2; w_s = np.clip((0.45 - y) / 0.45, 0, 1)[..., None] ** 1.2
    out = out * (1 + w_h * np.array([chaud, chaud * 0.35, -chaud * 1.2])) * (1 + w_s * np.array([-froid * 0.8, -froid * 0.1, froid]))
    return np.clip(out, 0, 1)


def blob(shape, cx, cy, rx, ry):
    H, W = shape; x0, x1 = int(max(0, cx - 3.2 * rx)), int(min(W, cx + 3.2 * rx + 1)); y0, y1 = int(max(0, cy - 3.2 * ry)), int(min(H, cy + 3.2 * ry + 1))
    m = np.zeros(shape, np.float32)
    if x1 <= x0 or y1 <= y0: return m
    yy, xx = np.mgrid[y0:y1, x0:x1]; m[y0:y1, x0:x1] = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 0.5); return m


def grader(im, lampes=(), emissions=(), humide=None, reflets=(), vignette=0.16, **kw):
    """im : RGBA PIL. lampes : [(x, y, rx, ry, (r,g,b), force)] poches de lumiere (addition ponderee) ; emissions : [(x, y, r, (r,g,b), force)] sources ponctuelles avec halo ;
    humide : masque booleen des sols mouilles ; reflets : [(x, y)] positions des lampes dont l'image se reflete dans le sol humide."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; al = a[..., 3] > 0.01; rgb = a[..., :3].copy(); H, W = al.shape
    rgb = courbe(rgb, **kw)
    if vignette:                                                                  # vignettage doux : assombrit les bords de l'objet isometrique
        ys, xs = np.nonzero(al); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; yy, xx = np.mgrid[:H, :W]
        d = np.sqrt(((xx - cx) / ((xs.max() - xs.min()) / 2 + 1)) ** 2 + ((yy - cy) / ((ys.max() - ys.min()) / 2 + 1)) ** 2); rgb *= (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.4 / 0.65 ** 1.4)[..., None]
    lum_add = np.zeros((H, W, 3), np.float32)
    for (x, y, rx, ry, col, k) in lampes:                                         # poches de lumiere chaude (multiplie + ajoute)
        b = blob((H, W), x, y, rx, ry)[..., None]; rgb = rgb * (1 + 0.55 * k * b * np.array(col, np.float32) / 255) + 0.06 * k * b * np.array(col, np.float32) / 255
    if humide is not None and humide.any():                                       # dalle mouillee : assombrie, plus froide, reflets des lampes allonges verticalement + paillettes
        hm = ndi.gaussian_filter(humide.astype(np.float32), 1.0)[..., None]; rgb = rgb * (1 - 0.14 * hm) * (1 + hm * np.array([-0.04, 0.0, 0.07]))
        for (x, y) in reflets:
            ref = blob((H, W), x, y, 4.0, 22.0)[..., None] * hm; lum_add += ref * np.array([1.0, 0.92, 0.74], np.float32) * 0.55
        rng = np.random.default_rng(7); gl = ndi.gaussian_filter(rng.normal(0, 1, (H, W)).astype(np.float32), (0.6, 2.4)); gl = np.clip((gl - 0.45) * 2.5, 0, 1)[..., None] * hm; lum_add += gl * np.array([0.9, 0.95, 1.0], np.float32) * 0.14
    rgb = rgb + lum_add
    em = np.zeros((H, W, 3), np.float32); core = np.zeros((H, W, 3), np.float32)
    for (x, y, r, col, k) in emissions:                                           # halo large + coeur net
        c = np.array(col, np.float32) / 255; em += blob((H, W), x, y, r * 2.6, r * 2.6)[..., None] * c * 0.55 * k; core += blob((H, W), x, y, max(0.9, r * 0.55), max(0.9, r * 0.55))[..., None] * (c * 0.4 + 0.6) * k
    rgb = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - np.clip(em, 0, 1)) * (1 - np.clip(core, 0, 1))      # fusion « ecran » : jamais de saturation brutale
    out = a.copy(); out[..., :3] = np.where(al[..., None], np.clip(rgb, 0, 1), a[..., :3]); return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')
