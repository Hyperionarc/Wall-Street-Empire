#!/usr/bin/env python3
"""Retouches du BRUT extérieur pour la v5 : (1) la pyramide de balles rondes posée sur le toit est DÉCOUPÉE en sprite isolé (posée ensuite au sol) et effacée du toit / de l'herbe ;
(2) les abreuvoirs peints par FLUX (coupés par le bord du terrain, eau illisible) sont effacés (herbe clonée) pour être redessinés proprement.
    /root/imggen/venv/bin/python laiterie5_ext_retouche.py"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2
ICI = os.path.dirname(os.path.abspath(__file__)); T5 = os.path.join(ICI, 'travail', 'v5')
BRUT = os.path.join(ICI, 'travail', 'v2', 'out', 'laiterie_v3_ext_652.png')
BOITE_BALLES = (412, 300, 492, 372)


def masque_balles(a):
    x0, y0, x1, y1 = BOITE_BALLES; hsv = cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_RGB2HSV).astype(int); h, sa, v = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
    m = (h >= 14) & (h <= 55) & (sa > 55) & (v > 35); z = np.zeros(m.shape, bool); z[y0:y1, x0:x1] = True; m &= z
    m = ndi.binary_closing(m, iterations=3); m = ndi.binary_fill_holes(m); m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    if n > 1: m = lab == (1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))))
    return m


BORD_TOIT = [(405, 340), (429, 340), (450, 345), (480, 354), (525, 372)]       # arête haute du toit plat (toit en dessous, herbe au-dessus)


def sous_bord(shape):
    from PIL import ImageDraw
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon(BORD_TOIT + [(525, 460), (405, 460)], fill=255); return np.asarray(m) > 0


def remplit(a, m, rng):
    """m : zone des balles (dilatée). Toit (sous l'arête) : plan de couleur ajusté sur le toit voisin ; herbe (au-dessus) : lissage de bord + grain d'herbe voisine."""
    H, W = m.shape; out = a.copy().astype(float); roof = sous_bord(m.shape)
    # --- toit (l'ombre des balles teinte aussi le toit : zone dilatée)
    mt = ndi.binary_dilation(m, iterations=10) & roof; ys, xs = np.nonzero(mt); ring = ndi.binary_dilation(mt, iterations=7) & ~ndi.binary_dilation(mt, iterations=2) & roof & ~ndi.binary_dilation(m, iterations=4)
    qy, qx = np.nonzero(ring); A = np.c_[qx, qy, qx * qy / 500.0, np.ones_like(qx)].astype(float); B = np.c_[xs, ys, xs * ys / 500.0, np.ones_like(xs)].astype(float)
    plan = a.copy().astype(float)
    for c in range(3): co, *_ = np.linalg.lstsq(A, a[qy, qx, c].astype(float), rcond=None); plan[ys, xs, c] = B @ co + rng.normal(0, 1.2, xs.size)
    # --- herbe : clone d'un décalage d'herbe dont le pourtour (au-dessus de l'arête) ressemble le plus
    mg = ndi.binary_dilation(m, iterations=3) & ~ndi.binary_dilation(roof, iterations=3); ys, xs = np.nonzero(mg)
    ring = ndi.binary_dilation(mg, iterations=6) & ~ndi.binary_dilation(mg, iterations=2) & ~roof & ~ndi.binary_dilation(m, iterations=2); qy, qx = np.nonzero(ring)
    lum = a[..., :3] @ np.array([0.299, 0.587, 0.114]); lring = float(lum[qy, qx].mean()); verte = (a[..., 1].astype(int) > a[..., 0] + 4) & (a[..., 1] > a[..., 2] + 6) & ~ndi.binary_dilation(m, iterations=4); best = (1e18, 0, 0)
    for dy in range(-100, 101):
        for dx in range(-100, 101):
            sy, sx = ys + dy, xs + dx; ry, rx = qy + dy, qx + dx
            if min(sy.min(), ry.min(), sx.min(), rx.min()) < 0 or max(sy.max(), ry.max()) >= H or max(sx.max(), rx.max()) >= W: continue
            if verte[sy, sx].mean() < 0.97: continue
            gs = a[ry, rx].astype(float); gt = a[qy, qx].astype(float); gs = gs * (gt.mean(axis=0) / np.maximum(gs.mean(axis=0), 1))       # écart de teinte rattrapé par un gain par canal
            e = ((gs - gt) ** 2).sum(axis=1).mean()
            if e < best[0]: best = (e, dy, dx)
    print('clone herbe', best)
    e, dy, dx = best
    if e < 1e17:
        gain = a[qy, qx].astype(float).mean(axis=0) / np.maximum(a[qy + dy, qx + dx].astype(float).mean(axis=0), 1); out[ys, xs] = np.clip(a[ys + dy, xs + dx] * gain, 0, 255)
    else: out[ys, xs] = cv2.inpaint(np.ascontiguousarray(a), ndi.binary_dilation(m, iterations=3).astype('uint8') * 255, 6, cv2.INPAINT_TELEA)[ys, xs]
    rw = ndi.gaussian_filter(roof.astype(float), 1.3)[..., None]; fin = out * (1 - rw) + plan * rw; fin[~(ndi.binary_dilation(m, iterations=3) | mt)] = a[~(ndi.binary_dilation(m, iterations=3) | mt)]
    mm = ndi.gaussian_filter((ndi.binary_dilation(m, iterations=3) | mt).astype(float), 1.0)[..., None]
    res = np.clip(a * (1 - mm) + fin * mm, 0, 255).astype('uint8')
    bl = (res[..., 2].astype(int) > res[..., 0] + 18) & (res[..., 1] < res[..., 2]) & (res[..., 0] < 150); bz = np.zeros_like(bl); bz[330:360, 455:475] = True; bl &= bz
    if bl.any(): res = cv2.inpaint(np.ascontiguousarray(res), ndi.binary_dilation(bl, iterations=2).astype('uint8') * 255, 3, cv2.INPAINT_TELEA)
    return res


def main():
    os.makedirs(T5, exist_ok=True); im = Image.open(BRUT).convert('RGB'); a = np.asarray(im).copy(); rng = np.random.default_rng(3)
    m = masque_balles(a); ys, xs = np.nonzero(m); bx = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); print('balles', m.sum(), bx)
    # sprite isolé : alpha adouci, ancre = milieu du bas
    ms = ndi.binary_opening(m, structure=np.ones((3, 3)), iterations=7); lab, n = ndi.label(ms); ms = lab == (1 + int(np.argmax(ndi.sum(ms, lab, range(1, n + 1))))); ms = ndi.binary_dilation(ms, iterations=3) & m     # sans la clôture
    ys, xs = np.nonzero(ms); bx = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    al = ndi.gaussian_filter(ndi.binary_dilation(ms, iterations=1).astype(float), 0.7)
    spr = np.dstack([a, (al * 255).astype('uint8')])[bx[1] - 2:bx[3] + 2, bx[0] - 2:bx[2] + 2]; Image.fromarray(spr, 'RGBA').save(os.path.join(T5, 'pile_balles_sprite.png'))
    a2 = remplit(a, ndi.binary_dilation(m, iterations=3), rng)
    for _ in range(2):                                    # franges de balles restées à l'arête du toit
        hsv = cv2.cvtColor(np.ascontiguousarray(a2), cv2.COLOR_RGB2HSV).astype(int); r = (hsv[..., 0] * 2 >= 12) & (hsv[..., 0] * 2 <= 55) & (hsv[..., 1] > 50) & (hsv[..., 2] > 60)
        z = np.zeros(r.shape, bool); z[320:370, 412:500] = True; r &= z; r = ndi.binary_dilation(r, iterations=2) & z
        if r.any(): a2 = cv2.inpaint(np.ascontiguousarray(a2), r.astype('uint8') * 255, 3, cv2.INPAINT_TELEA)
    Image.fromarray(a2).save(os.path.join(T5, 'brut_ext_v5_a.png')); print('ok')


if __name__ == '__main__':
    main()


def clone_herbe(a, m, dedans, plage=100, pas=2):
    """Efface la zone m (dans le losange `dedans`) par recopie d'herbe voisine (gain par canal), pourtour de comparaison pris dans le losange seulement."""
    H, W = m.shape; ys, xs = np.nonzero(m); ring = ndi.binary_dilation(m, iterations=7) & ~ndi.binary_dilation(m, iterations=2) & dedans & ~m; qy, qx = np.nonzero(ring)
    verte = (a[..., 1].astype(int) > a[..., 0] + 4) & (a[..., 1] > a[..., 2] + 6) & ~ndi.binary_dilation(m, iterations=4) & dedans; best = (1e18, 0, 0)
    gt = a[qy, qx].astype(float)
    for dy in range(-plage, plage + 1, pas):
        for dx in range(-plage, plage + 1, pas):
            sy, sx = ys + dy, xs + dx; ry, rx = qy + dy, qx + dx
            if min(sy.min(), ry.min(), sx.min(), rx.min()) < 0 or max(sy.max(), ry.max()) >= H or max(sx.max(), rx.max()) >= W: continue
            if verte[sy, sx].mean() < 0.95 or verte[ry, rx].mean() < 0.8: continue
            gs = a[ry, rx].astype(float); gn = gt.mean(axis=0) / np.maximum(gs.mean(axis=0), 1); gs = gs * gn; e = ((gs - gt) ** 2).sum(axis=1).mean() + 30000 * float(np.abs(np.log(gn)).mean())
            if e < best[0]: best = (e, dy, dx)
    e, dy, dx = best; out = a.copy(); print('clone', int(m.sum()), best)
    gain = a[qy, qx].astype(float).mean(axis=0) / np.maximum(a[qy + dy, qx + dx].astype(float).mean(axis=0), 1)
    out[ys, xs] = np.clip(a[ys + dy, xs + dx] * gain, 0, 255)
    mm = ndi.gaussian_filter(m.astype(float), 1.0)[..., None]
    return np.clip(a * (1 - mm) + out * mm, 0, 255).astype('uint8')


def efface_abreuvoirs(a, cam):
    from PIL import ImageDraw
    pts = [cam.p(0, 0, 0), cam.p(56, 0, 0), cam.p(56, 14, 0), cam.p(0, 14, 0)]; pk = Image.new('L', (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(pk).polygon(pts, fill=255); dedans = np.asarray(pk) > 0   # pré (bande haute)
    pts2 = [cam.p(0, 0, 0), cam.p(60, 0, 0), cam.p(60, 60, 0), cam.p(0, 60, 0)]; pk2 = Image.new('L', (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(pk2).polygon(pts2, fill=255); losange = ndi.binary_erosion(np.asarray(pk2) > 0, iterations=2)
    hsv = cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_RGB2HSV).astype(int); h, sa, v = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
    blue = (h > 175) & (h < 255) & (sa > 30) & (v > 50); herbe = (a[..., 1].astype(int) > a[..., 0] + 4) & (a[..., 1] > a[..., 2] + 6)
    for (x0, y0, x1, y1) in ((440, 120, 580, 215), (530, 290, 600, 345)):
        z = np.zeros(blue.shape, bool); z[y0:y1, x0:x1] = True
        m = ndi.binary_dilation(blue & z, iterations=9) & z & ~herbe & losange; m = ndi.binary_closing(m, iterations=3) & losange; m = ndi.binary_dilation(m, iterations=2) & losange
        dehors = ndi.binary_dilation(blue & z, iterations=9) & z & ~herbe & ~losange & ~ndi.binary_dilation(losange, iterations=1)   # bord du bac au-delà du losange : fond gris
        bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), axis=0)
        a = clone_herbe(a, m, losange)
        a[dehors] = bg.astype('uint8')
    return a
