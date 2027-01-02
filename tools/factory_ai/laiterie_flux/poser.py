"""Pose la vache unique dans l'etable vide : place, taille, ombre au sol et barrieres devant (profondeur).
python poser.py <fond.png> <places.json> <prof.npz> <sortie.png> [part de betes gardees 0..1]"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ND
ICI = os.path.dirname(os.path.abspath(__file__)); SP, CP = .5, math.sqrt(3) / 2
# point au sol (milieu des sabots), pas entre sabots avant et arriere, cisaillement vertical pour suivre l'axe du batiment
POSE = {'deb_av': ((426, 747), 442, 0), 'bro_av': ((440, 765), 452, 0), 'deb_ar': ((476, 768), 301, 0), 'couchee': ((560, 590), 560, 0)}
def detourer(n):
    a = np.asarray(Image.open(f'{ICI}/vache/{n}.png').convert('RGB')).astype(np.float32); f = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)
    chaud = f[..., 0] - f[..., 2]; lum = f.mean(2); m = ((chaud > 3) | (lum > 186)) & ~ND.binary_opening((np.abs(chaud) < 13) & (f.max(2) - f.min(2) < 24) & (lum > 62) & (lum < 176) & (np.hypot(ND.gaussian_filter(lum, 2, order=(0, 1)), ND.gaussian_filter(lum, 2, order=(1, 0))) < 3.2), iterations=3); m = ND.binary_opening(m, iterations=2); l, k = ND.label(m); t = ND.sum(m, l, range(1, k + 1)); m = l == 1 + int(np.argmax(t))
    m = ND.binary_closing(m, iterations=4); tr, k = ND.label(~m); ta = ND.sum(~m, tr, range(1, k + 1))
    for i, s in enumerate(ta):
        if s < 500: m |= tr == i + 1
    m = ND.binary_erosion(m, iterations=1); al = ND.gaussian_filter(m.astype(np.float32), 1.0); i = ND.distance_transform_edt(~ND.binary_erosion(m, iterations=3), return_distances=False, return_indices=True); c = a[i[0], i[1]]
    return np.dstack([np.where(m[..., None], np.where(ND.binary_erosion(m, iterations=3)[..., None], a, c), c), al * 255]).clip(0, 255).astype(np.uint8)
def sprites(ppm, k):
    R = {}
    for n, ((ax, ay), pas, cis) in POSE.items():
        im = Image.fromarray(detourer(n), 'RGBA').convert('RGBa'); W, H = im.size; M = 400; T = Image.new('RGBa', (W + 2 * M, H + 2 * M)); T.paste(im, (M, M)); ay += M; ax += M; W += 2 * M
        if cis: T = T.transform(T.size, Image.AFFINE, (1, 0, 0, -cis, 1, cis * ax), Image.BICUBIC)
        s = 1.42 * .7071 * ppm * k / (442 if n in ('deb_av', 'bro_av') else 470 if n == 'couchee' else 400); t = T.resize((round(W * s), round((H + 2 * M) * s)), Image.LANCZOS).convert('RGBA')
        for mir in (0, 1): R[n, mir] = (t.transpose(Image.FLIP_LEFT_RIGHT) if mir else t, (W - ax if mir else ax) * s, ay * s)
    return R
def principal():
    fond, pl, pr, out = sys.argv[1:5]; part = float(sys.argv[5]) if len(sys.argv) > 5 else .6
    F = Image.open(fond).convert('RGBA'); d = json.load(open(pl)); D = np.load(pr)['d']; e = F.width / D.shape[1]; D = D.repeat(round(e), 0).repeat(round(e), 1); ppm = d['ppm'] * e
    a = np.asarray(F).astype(np.float32) / 255; S = sprites(ppm, 1.0); H, W = D.shape; fin = np.isfinite(D); L = []; G = []
    for i, c in enumerate(d['vaches']):
        r = random.Random(i * 7919 + 5)
        if c['pose'].startswith(('veau', 'paire')) or r.random() > part: continue
        if c['pose'] == 'traite' and abs((math.degrees(c['th']) + 45) % 90 - 45) > 15: continue                      # traite : seulement les postes dans l'axe de la vache
        if c['pose'] == 'couchee' and math.cos(c['th']) + math.sin(c['th']) < 0: continue                        # pas de vue couchee de dos
        if any(math.hypot(c['u'] - q[0], c['v'] - q[1]) < 2.3 for q in G): continue                                  # jamais deux betes collees
        G.append((c['u'], c['v'])); x, y = math.cos(c['th']), -math.sin(c['th']); sx, sy = x + y, -(x - y) * -1        # cap a l'ecran : droite, bas
        av = (x - y) > 0; dr = (x + y) > 0; p = c['pose']
        if p == 'couchee': n, mir = 'couchee', dr
        elif av: n, mir = ('bro_av' if p in ('mange', 'boit') or r.random() < .3 else 'deb_av'), not dr
        else: n, mir = 'deb_ar', not dr
        L.append((c['da'], c['px'] * e, c['py'] * e, n, int(mir)))
    L.sort(key=lambda t: -t[0]); print(len(L), 'vaches posees')
    for ombre in (1, 0):
        for da, px, py, n, mir in L:
            sp, ax, ay = S[n, mir]; A = np.asarray(sp).astype(np.float32) / 255
            if ombre:                                                               # ombre douce : silhouette ecrasee au sol, decalee a l'oppose du soleil + contact
                al = np.zeros_like(A[..., 3]); h = A.shape[0]; ys = np.arange(h); src = np.clip(ay + (ys - ay) / .42, 0, h - 1).astype(int); al = A[src, :, 3] * .55; al = ND.shift(al, (.05 * ppm, .22 * ppm), order=1); al = ND.gaussian_filter(al, .05 * ppm)
            else: al = A[..., 3]
            x0, y0 = round(px - ax), round(py - ay); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + A.shape[1]), min(H, y0 + A.shape[0])
            if X1 <= X0 or Y1 <= Y0: continue
            k = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; al = al[k]; q = np.s_[Y0:Y1, X0:X1]; d_ = D[q]; yy = (py - (np.arange(Y0, Y1)[:, None] + .5)) / ppm; dd = np.where(fin[q], d_, da) - da
            DD = yy * SP + dd * CP; hh = yy * CP - dd * SP; occ = fin[q] & (DD < -.35) & (hh > .25)
            if ombre: a[q][..., :3] *= 1 - (al * (fin[q] & (hh < .45) & ~occ))[..., None]; continue
            oc = np.clip((ND.gaussian_filter(ND.binary_closing(occ, structure=np.ones((3, 3)), iterations=2).astype(np.float32), 1.6) - .22) / .36, 0, 1); al = (al * (1 - oc))[..., None]; rgb = A[k][..., :3]; g = rgb.mean(2, keepdims=True); rgb = (g + (rgb - g) * .86) * np.array([.90, .88, .85], np.float32); a[q][..., :3] = rgb * al + a[q][..., :3] * (1 - al); a[q][..., 3:] = np.maximum(a[q][..., 3:], al)
    if 'int' in os.path.basename(fond):                                             # interieur : tout ce qui est hors du batiment disparait
        m = ND.binary_fill_holes(ND.binary_closing(fin, iterations=3)); a[..., 3] *= ND.gaussian_filter(m.astype(np.float32), 1.2)
    R = Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); R.save(out)
    v = Image.new('RGBA', R.size, (40, 48, 70, 255)); v.alpha_composite(R); v.convert('RGB').save(out.replace('.png', '.jpg'), quality=90)
if __name__ == '__main__': principal()
