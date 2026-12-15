"""Silos v4 : 4 bandes bâchées -> 3 IDENTIQUES (copie de la même bande), par translation de la bande 3 de l'image brute peinte ; le reste de l'image est inchangé.
    /root/imggen/venv/bin/python retouche_silos_v4.py brut_in.png brut_out.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
O = np.array([310.0, 276.0]); A = np.array([2.0, -1.0]); Dd = np.array([34.0, 20.0]); M = np.array([A, Dd]).T      # p - O = alpha*A + beta*D
Mi = np.linalg.inv(M)
def coords(H, W):
    ys, xs = np.mgrid[0:H, 0:W]; q = np.stack([xs - O[0], ys - O[1]], -1) @ Mi.T; return q[..., 0], q[..., 1]     # alpha, beta
def decale(img, v):
    """img décalée de v=(dx,dy) : out(p) = img(p - v)"""
    return ndi.shift(img, (v[1], v[0], 0), order=1, mode='nearest')
def main(i, o, a0=-48.0, a1=90.0, b_lo=-2.5, b_hi=0.5):
    im = np.asarray(Image.open(i).convert('RGB')).astype(float); H, W, _ = im.shape; al, be = coords(H, W); out = im.copy()
    def feather(m): return ndi.gaussian_filter(m.astype(float), 1.2)[..., None]
    proto = (be >= -0.5) & (be < 0.5) & (al >= a0) & (al <= a1)
    for k in (-1, 0, 1):                                                     # fentes -1, 0, 1 (anciennes bandes 2, 3, 4) : copies de la bande 0 (ancienne bande 3)
        slot = (be >= k - 0.5) & (be < k + 0.5) & (al >= a0) & (al <= a1)
        src = decale(im, (Dd[0] * k, Dd[1] * k)); p = decale(proto.astype(float)[..., None], (Dd[0] * k, Dd[1] * k))[..., 0] > 0.5
        m = slot & p; f = feather(m); out = out * (1 - f) + src * f
    def rampe(x, a, b): return np.clip((x - a) / (b - a), 0, 1)               # 0 avant a, 1 après b
    w = rampe(be, -3.4, -3.0) * (be < -1.5) * (al >= a0) * np.clip((78 - al) / 12, 0, 1)       # à gauche : la bande 1 disparaît, tout ce qui est plus à gauche (bout de mur, talus, gravier) glisse d'une fente vers la droite
    src = decale(im, (Dd[0], Dd[1])); f = ndi.gaussian_filter(w, 1.2)[..., None]; out = out * (1 - f) + src * f
    Image.fromarray(out.clip(0, 255).astype('uint8')).save(o)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])


def efface_blocs(i, o, blocs=(((613, 259), (0, 46)), ((609, 352), (0, -52)))):
    """Retire les 2 gros blocs bruns ambigus du pré (E8) en clonant de l'herbe voisine (ombre comprise)."""
    im = np.asarray(Image.open(i).convert('RGB')).astype(float); H, W, _ = im.shape; ys, xs = np.mgrid[0:H, 0:W]; out = im.copy()
    for (cx, cy), (dx, dy) in blocs:
        m = (((xs - (cx + 4)) / 36.0) ** 2 + ((ys - cy + 2) / 21.0) ** 2) <= 1.0; f = ndi.gaussian_filter(m.astype(float), 4)[..., None]
        src = ndi.shift(im, (-dy, -dx, 0), order=1, mode='nearest'); out = out * (1 - f) + src * f
    Image.fromarray(out.clip(0, 255).astype('uint8')).save(o)
