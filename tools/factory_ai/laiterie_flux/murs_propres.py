"""Nettoie le decor peint : vrais murs et plinthe, ouvriers inventes par FLUX effaces, fleches au sol effacees.
python murs_propres.py <peint.png> <int|ext> <sortie.png>   (lit <k>_vide.png, <k>_murs.png, <k>_prof.npz, <k>_places.json)"""
import json, sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
CHEVRONS = [([(27.4, 8.0), (27.4, 35.5)], 4.5), ([(39.4, 8.0), (39.4, 35.5)], 4.5), ([(27.4, 38.2), (27.4, 38.9), (33.4, 41.3)], 2.4), ([(39.4, 38.2), (39.4, 38.9), (33.4, 41.3)], 2.4), ([(33.4, 41.6), (33.4, 43.0)], 1.0),
            ([(29.0, 47.2), (24.2, 47.2)], 2.2), ([(22.0, 46.2), (22.0, 38.8)], 3.0), ([(22.0, 49.0), (22.0, 52.0)], 2.0), ([(24.0, 53.7), (44.0, 53.7)], 4.0)]
RESTES = [(2797, 1113, 40, 60), (3151, 1480, 30, 62), (3280, 1396, 30, 58), (3367, 1596, 30, 60), (3533, 1515, 30, 50), (3964, 1369, 26, 40), (2953, 1430, 24, 34), (3849, 1750, 34, 62), (3963, 1750, 30, 50), (2953, 1073, 40, 60), (2850, 1030, 110, 60)]      # petits personnages et tuyaux inventes par la peinture (image 5760 x 2880, graine 42)
def hauteur(k):
    d = np.load(f'{k}_prof.npz')['d'].astype(np.float64); P = json.load(open(f'{k}_places.json')); r = P['vaches'][0]; fin = np.isfinite(d); dd = np.where(fin, d, 0) - r['da']
    yy = (r['py'] - np.arange(d.shape[0])[:, None]) / P['ppm']; return np.where(fin, yy * 3 ** .5 / 2 - dd * .5 + r['z'], 99)
def masques(k):                                                                       # a la taille du decor 3D
    D = Image.open(f'{k}_vide.png').convert('RGBA'); a = np.asarray(D.convert('RGB')).astype(np.float32); al = np.asarray(D.getchannel('A')) > 200; lum = a.mean(2); ch = a.max(2) - a.min(2); h = hauteur(k)
    m = np.asarray(Image.open(f'{k}_murs.png').convert('L')) > 127; l, n = ND.label(m); t = ND.sum(m, l, range(n + 1)); grand = (t > 40000)[l]; p = grand.copy()
    for i in range(1, 17): p |= np.pad(grand, ((i, 0), (0, 0)))[:-i] & (lum < 128) & (ch < 30) & (h < .6)   # plinthe sombre au pied des grands murs
    f = np.zeros_like(al)
    if k == 'int':                                                                     # chevrons peints au sol : places exactes du decor 3D
        g = plan(k)(0)
        for pts, pas in CHEVRONS:
            for o, q in zip(pts, pts[1:]):
                L = ((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2) ** .5; dx, dy = (q[0] - o[0]) / L, (q[1] - o[1]) / L; n = max(1, int(L / pas))
                for i in range(n):
                    e, r = g[..., 0] - o[0] - dx * (i + .5) * L / n, g[..., 1] - o[1] - dy * (i + .5) * L / n; lx, ly = -e * dy + r * dx, e * dx + r * dy
                    f |= (np.abs(lx) < .53) & (np.abs(ly - .35 + 1.35 * np.abs(lx)) < .22)
        f &= al & (np.abs(h) < .09)
    return m | p, ND.binary_dilation(f, iterations=3)
def plan(k):                                                                         # position au sol (u, v) de chaque pixel, et dalles exterieures + carrousel
    P = json.load(open(f'{k}_places.json')); V = [v for v in P['vaches'] if abs(v['z']) < .05]; A = np.array([[v['px'], v['py'], 1] for v in V]); U = np.linalg.lstsq(A, np.array([[v['u'], v['v']] for v in V]), rcond=None)[0]
    h, w = np.load(f'{k}_prof.npz')['d'].shape; yy, xx = np.mgrid[0:h, 0:w]; f = lambda z: np.dstack([xx, yy + .866 * z * P['ppm'], np.ones_like(xx)]) @ U; return f
def zones(k):
    f = plan(k); s = f(0); deh = ((s[..., 0] > 46.8) | (s[..., 1] > 55.95)) & (s[..., 0] > 20.5) & (hauteur(k) < 1.5); c = np.zeros_like(deh)
    for z in (0, .4, .8, 1.3, 1.8, 2.3): g = f(z); c |= np.hypot(g[..., 0] - 33.4, g[..., 1] - 47.2) < 5.3
    return deh, c
def bleu(a): return (a[..., 2] - a[..., 0] > 30) & (a.mean(2) < 135)
def grand(m, size, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[..., None] / 255
def principal():
    p, k, s = sys.argv[1:4]; P = Image.open(p).convert('RGB'); D0 = Image.open(f'{k}_vide.png'); al = D0.convert('RGBA').getchannel('A').resize(P.size, Image.LANCZOS); w, h = D0.size; mur, fl = masques(k)
    d = np.asarray(D0.convert('RGB')).astype(np.float32); q = np.asarray(P.resize((w, h), Image.LANCZOS)).astype(np.float32); b = ND.binary_opening(bleu(q)); vrai = ND.binary_dilation(bleu(d), iterations=8); l, n = ND.label(ND.binary_dilation(b, iterations=2)); F = np.zeros_like(b); nb = 0
    for i, o in enumerate(ND.find_objects(l), 1):
        H, W = o[0].stop - o[0].start, o[1].stop - o[1].start; c = l[o] == i
        if 12 < H < 75 and 6 < W < 46 and (b[o] & c).sum() > 30 and not (vrai[o] & c).any() and not (mur[o] & c).mean() > .5:
            y0, y1, x0, x1 = max(0, o[0].start - 12), o[0].stop + 6, max(0, o[1].start - 5), o[1].stop + 5; F[y0:y1, x0:x1] = 1; nb += 1
    if k == 'int':
        for x, y, l_, h_ in RESTES: F[(y - h_) // 2:(y + h_) // 2, (x - l_) // 2:(x + l_) // 2] = 1
    print(nb, 'ouvriers inventes', ND.label(fl)[1], 'fleches', flush=True); R = np.asarray(P).astype(np.float32); D = np.asarray(D0.convert('RGB').resize(P.size, Image.LANCZOS)).astype(np.float32)
    g = np.random.default_rng(1).normal(0, 1, (P.height // 2, P.width // 2)); G = np.asarray(Image.fromarray((g * 20 + 128).clip(0, 255).astype(np.uint8)).resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[..., None] - 128
    a = grand(F, P.size, 3); bas = lambda z: np.asarray(Image.fromarray(z.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32); R = R * (1 - a) + (D + .8 * (bas(R) - bas(D))) * a
    if k == 'int':
        deh, car = zones(k); g1 = D.mean(2, keepdims=True); beton = (g1 + (D - g1) * .35) * np.array([1.05, 1.04, 1.02]) + G * .5; a = grand(deh & ~mur, P.size, 1.5); R = R * (1 - a) + beton * a; a = grand(car, P.size, 6); R = R * (1 - a) + D * 1.05 * a
    a = grand(mur, P.size, 1.2); R = R * (1 - a) + (D * 1.04 + G * .3) * a
    f = ND.zoom(fl, (P.height / h, P.width / w), order=0); f = ND.binary_dilation(f, iterations=3); v = (~f).astype(np.float32); pois = ND.gaussian_filter(v, 14); base = np.dstack([ND.gaussian_filter(R[..., c] * v, 14) / np.maximum(pois, 1e-3) for c in range(3)])
    fin = R - np.dstack([ND.gaussian_filter(R[..., c], 6) for c in range(3)]); fin = np.where(f[..., None], np.roll(fin, 90, 1), 0).clip(-14, 14) * (1 - (grand(ND.binary_dilation(zones(k)[1], iterations=60), P.size, 3) if k == 'int' else 0)); a = ND.gaussian_filter(f.astype(np.float32), 1.5)[..., None]; R = R * (1 - a) + (base + fin) * a
    R = Image.fromarray(R.clip(0, 255).astype(np.uint8)); R.putalpha(al); R.save(s)
if __name__ == '__main__': principal()
