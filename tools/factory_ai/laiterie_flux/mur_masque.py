"""Masque des grands murs (et du hors sol), tire de la vraie profondeur : FLUX y peint parfois du sol ou de la paille.  python mur_masque.py <int|ext>  -> <k>_murs.png (blanc = mur)"""
import json, sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ND
k = sys.argv[1]; d = np.load(f'{k}_prof.npz')['d'].astype(np.float64); P = json.load(open(f'{k}_places.json')); ppm = P['ppm']; r = P['vaches'][0]; H, W = d.shape; SP, CP = .5, 3 ** .5 / 2
fin = np.isfinite(d); dd = np.where(fin, d, 0) - r['da']; yy = (r['py'] - np.arange(H)[:, None]) / ppm; h = yy * CP - dd * SP + r['z']; D = yy * SP + dd * CP; X = (np.arange(W)[None] - r['px']) / ppm
a, b = (D + X) * .5 ** .5, (D - X) * .5 ** .5                                          # deux axes au sol, a 45 degres de l'ecran
def plan(c, n):                                                                       # morceaux ou la coordonnee au sol c est constante le long de la colonne et de la ligne = face verticale
    gx, gy = np.abs(ND.sobel(c, 1)) / 8, np.abs(ND.sobel(c, 0)) / 8; m = fin & (gx < .004) & (gy < .004); H_, e = np.histogram(c[m], bins=4000); q = []
    for i in np.argsort(-H_)[:60]:
        t = m & (np.abs(c - (e[i] + e[i + 1]) / 2) < .05)
        if t.sum() > n: q.append(t)
    return np.logical_or.reduce(q) if q else np.zeros_like(m)
M = (plan(a, 6000) | plan(b, 6000)) & (h > .12); M = ND.binary_opening(M, iterations=1); l, n = ND.label(M); t = ND.sum(M, l, range(n + 1)); M = (t > 2500)[l]
Image.fromarray((M * 255).astype(np.uint8)).save(f'{k}_murs.png'); print(M.mean(), 'de l image', h[fin].min(), h[fin].max())
