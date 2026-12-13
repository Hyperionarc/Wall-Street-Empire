#!/usr/bin/env python3
"""Équipements du parc à cochons (auges en acier galvanisé sur dalle, abreuvoirs ronds) rendus en sprites propres (Pillow, sur-échantillonnage x6, lumière haut-gauche),
à la projection du jeu (kx = 8 px/m en u-v, ky = 4, kz = 9,8). Ils sont posés AVANT les porcs (les porcs se placent à côté, jamais dessus).
    /root/imggen/venv/bin/python porcs_v2_equip.py     (écrit travail/v3/equip_<nom>.png pour contrôle)"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
KX, KY, KZ = 8.008, 4.004, 9.807
SS = 6
LUM = np.array([0.2, 0.7, 0.65]); LUM /= np.linalg.norm(LUM)
VUE = np.array([0.612, 0.612, 0.5]); VUE /= np.linalg.norm(VUE)


def _p(u, v, z):
    return ((u - v) * KX * SS, ((u + v) * KY - z * KZ) * SS)


def _teinte(col, n, base=0.52, gain=0.62):
    f = base + gain * max(0.0, float(np.dot(n, LUM)))
    return tuple(max(0, min(255, int(c * f))) for c in col)


class Rendu:
    def __init__(self, w=420, h=300, ox=210, oy=150):
        self.W, self.H, self.ox, self.oy = w * SS, h * SS, ox * SS, oy * SS
        self.im = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def P(self, u, v, z):
        x, y = _p(u, v, z); return (x + self.ox, y + self.oy)

    def poly(self, pts, col, bord=None):
        self.d.polygon([self.P(*q) for q in pts], fill=col + (255,) if len(col) == 3 else col)
        if bord: self.d.line([self.P(*q) for q in pts] + [self.P(*pts[0])], fill=bord + (255,), width=max(1, SS // 3), joint='curve')

    def box(self, uc, vc, z0, L, W, H, col, toit=None, bord=None):
        """Boîte alignée sur u et v (L le long de u, W le long de v) : faces visibles +v (gauche, éclairée), +u (droite, ombrée), dessus."""
        u0, u1, v0, v1, z1 = uc - L / 2, uc + L / 2, vc - W / 2, vc + W / 2, z0 + H
        self.poly([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], _teinte(col, np.array([0, 1.0, 0])), bord)     # face +v
        self.poly([(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], _teinte(col, np.array([1.0, 0, 0])), bord)     # face +u
        self.poly([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], _teinte(toit or col, np.array([0, 0, 1.0]), 0.62, 0.55), bord)

    def cyl(self, uc, vc, z0, r, h, col, haut, n=40):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        bas = [self.P(uc + r * math.cos(a), vc + r * math.sin(a), z0) for a in ang]; top = [self.P(uc + r * math.cos(a), vc + r * math.sin(a), z0 + h) for a in ang]
        xs = [p[0] for p in bas]; x0, x1 = min(xs), max(xs); yb = self.P(uc, vc, z0)[1]; yt = self.P(uc, vc, z0 + h)[1]
        for i in range(48):                                    # dégradé latéral métal : clair à gauche, sombre à droite, liseré brillant
            xa = x0 + (x1 - x0) * i / 48; xb = x0 + (x1 - x0) * (i + 1) / 48; t = i / 48
            f = 1.18 - 0.62 * t + (0.18 if 0.12 < t < 0.2 else 0)
            m = Image.new('L', self.im.size, 0); ImageDraw.Draw(m).polygon([(xa, yt), (xb, yt), (xb, yb), (xa, yb)], fill=255)
            cc = tuple(max(0, min(255, int(c * f))) for c in col)
            # bande verticale découpée par l'enveloppe de la base et du haut
            self._bande(xa, xb, bas, top, cc)
        self.d.polygon(top, fill=haut + (255,))

    def _bande(self, xa, xb, bas, top, cc):
        pts = [p for p in bas if xa - 1e-6 <= p[0] <= xb + 1e-6]; tp = [p for p in top if xa - 1e-6 <= p[0] <= xb + 1e-6]
        if not pts or not tp: return
        ybmax = max(p[1] for p in pts); ytmin = min(p[1] for p in tp)
        self.d.polygon([(xa, ytmin), (xb, ytmin), (xb, ybmax), (xa, ybmax)], fill=cc + (255,))

    def fin(self, ancre_uv=(0, 0)):
        """Réduit à l'échelle du jeu, rogne, retourne (image RGBA, ancre sol en px)."""
        im = self.im.resize((self.W // SS, self.H // SS), Image.LANCZOS); ax, ay = (self.P(*ancre_uv, 0)[0] / SS, self.P(*ancre_uv, 0)[1] / SS) if False else (self.ox / SS, self.oy / SS)
        bb = im.getchannel('A').point(lambda x: 255 if x > 8 else 0).getbbox(); im = im.crop(bb)
        a = np.asarray(im).astype(float); rng = np.random.RandomState(5)
        g = rng.randn(*a.shape[:2]); from scipy import ndimage as _nd
        gr = 0.6 * _nd.gaussian_filter(g, 0.6) + 0.4 * _nd.gaussian_filter(rng.randn(*a.shape[:2]), 2.0)            # grain de béton / acier : détail fin, pas de bandes lisses
        a[..., :3] = np.clip(a[..., :3] * (1 + 0.16 * gr[..., None]), 0, 255)
        return Image.fromarray(a.astype('uint8'), 'RGBA'), (ax - bb[0], ay - bb[1])


def auge(L=6.0, W=0.95):
    """Auge en acier galvanisé sur pattes + dalle béton, longue selon u."""
    r = Rendu(); r.box(0, 0, 0, L + 1.0, W + 1.5, 0.12, (176, 174, 168), toit=(190, 188, 182), bord=(150, 148, 142))                  # dalle
    for du in (-L * 0.45, -L * 0.15, L * 0.15, L * 0.45):                                                                          # pattes
        r.box(du, 0, 0.12, 0.14, 0.14, 0.18, (150, 154, 160))
    r.box(0, 0, 0.30, L, W, 0.5, (178, 184, 192), toit=(206, 210, 216), bord=(130, 136, 144))                                       # corps acier
    # intérieur sombre de l'auge + aliment (granulés bruns) au fond
    z1 = 0.80; i = 0.09
    r.poly([(-L / 2 + i, -W / 2 + i, z1), (L / 2 - i, -W / 2 + i, z1), (L / 2 - i, W / 2 - i, z1), (-L / 2 + i, W / 2 - i, z1)], (84, 90, 98))
    r.poly([(-L / 2 + 0.25, -W / 2 + 0.28, z1 - 0.02), (L / 2 - 0.25, -W / 2 + 0.28, z1 - 0.02), (L / 2 - 0.25, W / 2 - 0.2, z1 - 0.02), (-L / 2 + 0.25, W / 2 - 0.2, z1 - 0.02)], (150, 118, 74))
    r.poly([(-L / 2 + i, W / 2 - i, z1), (L / 2 - i, W / 2 - i, z1), (L / 2 - i, W / 2 - i - 0.07, z1), (-L / 2 + i, W / 2 - i - 0.07, z1)], (222, 226, 230))        # liseré brillant du bord proche
    return r.fin()


def abreuvoir(rayon=0.85):
    """Abreuvoir rond : cuve acier basse sur socle béton, eau en surface, tuyau d'arrivée."""
    r = Rendu(240, 220, 120, 120)
    r.box(0, 0, 0, rayon * 2.9, rayon * 2.9, 0.1, (176, 174, 168), toit=(190, 188, 182), bord=(150, 148, 142))
    r.cyl(0, 0, 0.1, rayon, 0.62, (184, 190, 198), (208, 212, 218))
    r.cyl(0, 0, 0.72, rayon * 0.9, 0.01, (150, 156, 164), (78, 118, 142))                                                              # eau
    ang = np.linspace(0, 2 * math.pi, 30, endpoint=False)
    r.d.polygon([r.P(0.12 + 0.52 * rayon * math.cos(a), -0.12 + 0.30 * rayon * math.sin(a), 0.73) for a in ang], fill=(132, 168, 188, 255))
    r.box(-rayon * 0.95, -rayon * 0.4, 0.1, 0.1, 0.1, 1.0, (140, 146, 152))                                                          # tuyau d'arrivée
    r.box(-rayon * 0.95, -rayon * 0.4, 1.1, 0.5, 0.1, 0.1, (140, 146, 152))
    return r.fin()


def ombre_portee(im, anc, ls=3, ang=(1.0, 0.45)):
    """Ombre douce vers le bas-droite construite sur la silhouette du sprite (projetée au sol)."""
    a = np.asarray(im.getchannel('A')).astype(float) / 255
    H, W = a.shape; out = np.zeros((H + 30, W + 40))
    ys, xs = np.nonzero(a > 0.5)
    for y, x in zip(ys, xs):
        h = max(0.0, anc[1] - y); dx = int(round(min(h, 40) * 0.6)); dy = int(round(min(h, 40) * 0.2))
        out[min(H + 29, int(anc[1]) + dy + int((y - anc[1]) * 0.15)), min(W + 39, x + dx)] = 1
    return out


def sprites(cache={}):
    if cache: return cache
    a, aa = auge(); b, ab = abreuvoir(); cache['auge'] = (a, aa); cache['abreuvoir'] = (b, ab); return cache


if __name__ == '__main__':
    S = sprites(); o = os.path.join(ICI, 'travail', 'v3'); os.makedirs(o, exist_ok=True)
    for k, (im, anc) in S.items():
        bg = Image.new('RGBA', im.size, (140, 104, 80, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((im.width * 6, im.height * 6), Image.LANCZOS).save(os.path.join(o, f'equip_{k}.png')); print(k, im.size, anc)
