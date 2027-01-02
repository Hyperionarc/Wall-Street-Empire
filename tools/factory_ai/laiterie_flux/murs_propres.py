"""Nettoie le decor peint : vrais murs et plinthe, ouvriers inventes par FLUX effaces, fleches au sol effacees.
python murs_propres.py <peint.png> <int|ext> <sortie.png>   (lit <k>_vide.png, <k>_murs.png, <k>_prof.npz, <k>_places.json)"""
import json, sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ND
Image.MAX_IMAGE_PIXELS = None
def hauteur(k):
    d = np.load(f'{k}_prof.npz')['d'].astype(np.float64); P = json.load(open(f'{k}_places.json')); r = P['vaches'][0]; fin = np.isfinite(d); dd = np.where(fin, d, 0) - r['da']
    yy = (r['py'] - np.arange(d.shape[0])[:, None]) / P['ppm']; return np.where(fin, yy * 3 ** .5 / 2 - dd * .5 + r['z'], 99)
def masques(k):                                                                       # a la taille du decor 3D
    D = Image.open(f'{k}_vide.png').convert('RGBA'); a = np.asarray(D.convert('RGB')).astype(np.float32); al = np.asarray(D.getchannel('A')) > 200; lum = a.mean(2); ch = a.max(2) - a.min(2); h = hauteur(k)
    m = np.asarray(Image.open(f'{k}_murs.png').convert('L')) > 127; l, n = ND.label(m); t = ND.sum(m, l, range(n + 1)); grand = (t > 40000)[l]; p = grand.copy()
    for i in range(1, 17): p |= np.pad(grand, ((i, 0), (0, 0)))[:-i] & (lum < 128) & (ch < 30) & (h < .6)   # plinthe sombre au pied des grands murs
    f = al & (np.abs(h) < .07) & (lum > 205) & (ch < 26); f = ND.binary_opening(f, iterations=1); l, n = ND.label(ND.binary_dilation(f, iterations=2)); t = ND.sum(f, l, range(n + 1)); f = ((t > 60) & (t < 1500))[l]
    return m | p, ND.binary_dilation(f, iterations=3)
def bleu(a): return (a[..., 2] - a[..., 0] > 30) & (a.mean(2) < 135)
def grand(m, size, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[..., None] / 255
def principal():
    p, k, s = sys.argv[1:4]; P = Image.open(p).convert('RGB'); D0 = Image.open(f'{k}_vide.png'); al = D0.convert('RGBA').getchannel('A').resize(P.size, Image.LANCZOS); w, h = D0.size; mur, fl = masques(k)
    d = np.asarray(D0.convert('RGB')).astype(np.float32); q = np.asarray(P.resize((w, h), Image.LANCZOS)).astype(np.float32); b = ND.binary_opening(bleu(q)); vrai = ND.binary_dilation(bleu(d), iterations=8); l, n = ND.label(ND.binary_dilation(b, iterations=2)); F = np.zeros_like(b); nb = 0
    for i, o in enumerate(ND.find_objects(l), 1):
        H, W = o[0].stop - o[0].start, o[1].stop - o[1].start; c = l[o] == i
        if 12 < H < 75 and 6 < W < 46 and (b[o] & c).sum() > 30 and not (vrai[o] & c).any() and not (mur[o] & c).mean() > .5:
            y0, y1, x0, x1 = max(0, o[0].start - 12), o[0].stop + 6, max(0, o[1].start - 5), o[1].stop + 5; F[y0:y1, x0:x1] = 1; nb += 1
    print(nb, 'ouvriers inventes', ND.label(fl)[1], 'fleches', flush=True); R = np.asarray(P).astype(np.float32); D = np.asarray(D0.convert('RGB').resize(P.size, Image.LANCZOS)).astype(np.float32)
    g = np.random.default_rng(1).normal(0, 1, (P.height // 2, P.width // 2)); G = np.asarray(Image.fromarray((g * 20 + 128).clip(0, 255).astype(np.uint8)).resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[..., None] - 128
    a = grand(F, P.size, 3); bas = lambda z: np.asarray(Image.fromarray(z.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32); R = R * (1 - a) + (D + .8 * (bas(R) - bas(D))) * a
    a = grand(mur, P.size, 1.2); R = R * (1 - a) + (D * 1.04 + G * .3) * a
    f = ND.zoom(fl, (P.height / h, P.width / w), order=0); f = ND.binary_dilation(f, iterations=3); v = (~f).astype(np.float32); pois = ND.gaussian_filter(v, 14); base = np.dstack([ND.gaussian_filter(R[..., c] * v, 14) / np.maximum(pois, 1e-3) for c in range(3)])
    fin = R - np.dstack([ND.gaussian_filter(R[..., c], 6) for c in range(3)]); fin = np.where(f[..., None], np.roll(fin, 90, 1), 0).clip(-14, 14); a = ND.gaussian_filter(f.astype(np.float32), 1.5)[..., None]; R = R * (1 - a) + (base + fin) * a
    R = Image.fromarray(R.clip(0, 255).astype(np.uint8)); R.putalpha(al); R.save(s)
if __name__ == '__main__': principal()
