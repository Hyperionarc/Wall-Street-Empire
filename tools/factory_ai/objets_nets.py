#!/usr/bin/env python3
"""Objets NETS dessinés (pas peints par FLUX) pour les fermes : mangeoire ronde jaune à assiette, abreuvoir rond gris-bleu, longue auge jaune.
Chaque objet est dessiné en géométrie 3D (cylindres, cônes, boîtes) à la projection du jeu, sur un canevas sur-échantillonné x8, avec dégradé de lumière (clair à gauche), contour précis, puis réduit : formes rondes propres, arêtes nettes.
    from objets_nets import Rendu"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 8                                              # sur-échantillonnage


def mix(c, f):
    return tuple(int(max(0, min(255, v * f))) for v in c)


class Rendu:
    """Canevas local sur-échantillonné autour d'un objet posé au sol en (u0, v0)."""
    def __init__(self, cam, u0, v0, marge_m=(3.2, 3.2), haut_m=3.2):
        self.cam = cam; self.u0, self.v0 = u0, v0
        x, y = cam.p(u0, v0, 0); rx = (marge_m[0] + marge_m[1]) * cam.kx * 1.2 + 6; self.cx, self.cy = x, y
        self.W = int(2 * rx); self.H = int(rx * 0.9 + haut_m * cam.kz + 12); self.ox = rx; self.oy = self.H - rx * 0.45
        self.im = Image.new('RGBA', (self.W * S, self.H * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def pt(self, u, v, z):
        x, y = self.cam.p(u, v, z); return ((x - self.cx + self.ox) * S, (y - self.cy + self.oy) * S)

    def ell(self, u, v, z, r):
        """Ellipse d'un cercle horizontal de rayon r (m) à la hauteur z : (centre, demi-axes)."""
        c = self.pt(u, v, z); a = r * self.cam.kx * math.sqrt(2) * S; return c, a, a / 2

    def disque(self, u, v, z, r, col, contour=None):
        (cx, cy), a, b = self.ell(u, v, z, r); self.d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=col + (255,), outline=(contour + (255,)) if contour else None, width=int(S * 0.9))

    def cylindre(self, u, v, z0, z1, r, col, contour=None, tex=None):
        """Cylindre vertical : flanc dégradé (lumière à gauche) + dessus. Le dessus est dessiné par l'appelant ou ici si tex != None."""
        (cx0, cy0), a, b = self.ell(u, v, z0, r); (cx1, cy1), _, _ = self.ell(u, v, z1, r)
        for X in range(int(cx0 - a), int(cx0 + a) + 1):
            nx = (X - cx0) / a                                           # -1 (gauche) .. 1 (droite)
            f = 0.62 + 0.38 * (1 - (nx + 1) / 2) ** 0.9 + 0.12 * (1 - abs(nx)) ** 2     # lumière : plus claire à gauche, reflet au centre
            h = b * math.sqrt(max(0.0, 1 - nx * nx)); self.d.line([(X, cy1 - h * 0 + 0), (X, cy0 + h)], fill=mix(col, f) + (255,), width=1)
        self.d.chord([cx0 - a, cy0 - b, cx0 + a, cy0 + b], 0, 180, fill=mix(col, 0.62) + (255,))          # bas arrondi du flanc
        for X in range(int(cx0 - a), int(cx0 + a) + 1):                                                # reprend le dégradé sur le bas arrondi
            nx = (X - cx0) / a; f = 0.62 + 0.38 * (1 - (nx + 1) / 2) ** 0.9 + 0.12 * (1 - abs(nx)) ** 2; h = b * math.sqrt(max(0.0, 1 - nx * nx)); self.d.line([(X, cy0), (X, cy0 + h)], fill=mix(col, f) + (255,), width=1)
        if contour:
            w = int(S * 0.9); self.d.arc([cx0 - a, cy0 - b, cx0 + a, cy0 + b], 0, 180, fill=contour + (255,), width=w)
            self.d.line([(cx0 - a, cy1), (cx0 - a, cy0)], fill=contour + (255,), width=w); self.d.line([(cx0 + a, cy1), (cx0 + a, cy0)], fill=contour + (255,), width=w)

    def dessus(self, u, v, z, r, col, contour=None, reflet=True):
        (cx, cy), a, b = self.ell(u, v, z, r); self.d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=col + (255,), outline=(contour + (255,)) if contour else None, width=int(S * 0.9))
        if reflet: self.d.ellipse([cx - a * 0.55, cy - b * 0.75, cx + a * 0.15, cy - b * 0.15], fill=mix(col, 1.12) + (255,))

    def cone(self, u, v, z0, z1, r, col, contour=None):
        (cx0, cy0), a, b = self.ell(u, v, z0, r); cx1, cy1 = self.pt(u, v, z1)
        for X in range(int(cx0 - a), int(cx0 + a) + 1):
            nx = (X - cx0) / a; f = 0.62 + 0.38 * (1 - (nx + 1) / 2) ** 0.9 + 0.1 * (1 - abs(nx)) ** 2; h = b * math.sqrt(max(0.0, 1 - nx * nx))
            self.d.line([(cx1 + (X - cx0) * 0.04, cy1), (X, cy0 + h)], fill=mix(col, f) + (255,), width=2)
        if contour:
            w = int(S * 0.9); self.d.line([(cx0 - a, cy0), (cx1, cy1)], fill=contour + (255,), width=w); self.d.line([(cx0 + a, cy0), (cx1, cy1)], fill=contour + (255,), width=w); self.d.arc([cx0 - a, cy0 - b, cx0 + a, cy0 + b], 0, 180, fill=contour + (255,), width=w)

    def boite(self, uc, vc, z0, L, W, H, col, toit, contour=None, creux=None):
        """Boîte alignée sur les axes (L le long de u, W le long de v). Faces visibles : dessus, +v (gauche-bas), +u (droite-bas)."""
        u0, u1, v0, v1 = uc - L / 2, uc + L / 2, vc - W / 2, vc + W / 2; z1 = z0 + H; P = self.pt
        fv = [P(u0, v1, z0), P(u1, v1, z0), P(u1, v1, z1), P(u0, v1, z1)]; fu = [P(u1, v1, z0), P(u1, v0, z0), P(u1, v0, z1), P(u1, v1, z1)]; top = [P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)]
        ol = (contour + (255,)) if contour else None; w = int(S * 0.8)
        self.d.polygon(fv, fill=mix(col, 0.86) + (255,)); self.d.polygon(fu, fill=mix(col, 0.62) + (255,)); self.d.polygon(top, fill=toit + (255,))
        if creux:                                                            # creux de l'auge : rectangle intérieur plus sombre + lèvre
            m = 0.14; inner = [P(u0 + m, v0 + m, z1), P(u1 - m, v0 + m, z1), P(u1 - m, v1 - m, z1), P(u0 + m, v1 - m, z1)]; self.d.polygon(inner, fill=creux + (255,))
            self.d.line([inner[3], inner[2]], fill=mix(creux, 1.35) + (255,), width=w); self.d.line([inner[2], inner[1]], fill=mix(creux, 1.35) + (255,), width=w)
        if ol:
            for poly in (fv, fu, top): self.d.line(poly + [poly[0]], fill=ol, width=w)

    def sprite(self):
        """Réduit au pixel final. Retourne (image RGBA, ancre = point du sol (u0, v0, 0) dans l'image)."""
        im = self.im.resize((self.W, self.H), Image.LANCZOS); return im, (self.ox, self.oy)


JAUNE = (238, 192, 36); JAUNE_CLAIR = (250, 218, 74); GRIS = (150, 156, 164); BLEU = (70, 120, 190); ACIER = (120, 124, 128)


def mangeoire(cam, u, v, r=1.15):
    """Mangeoire ronde à assiette : poteau gris, assiette jaune à bord relevé, cône-trémie jaune clair au centre, contour sombre."""
    R = Rendu(cam, u, v); co = (92, 70, 10)
    R.cylindre(u, v, 0.0, 1.0, 0.12, ACIER, contour=(60, 62, 66)); R.dessus(u, v, 1.0, 0.12, ACIER, reflet=False)
    R.cylindre(u, v, 0.80, 1.05, r * 0.45, mix(JAUNE, 0.85), contour=co)                               # pied conique de l'assiette
    R.cylindre(u, v, 1.05, 1.30, r, JAUNE, contour=co)                                                  # bord relevé
    R.dessus(u, v, 1.30, r, mix(JAUNE, 1.05), contour=co, reflet=False)
    R.dessus(u, v, 1.28, r * 0.84, mix(JAUNE, 0.78), contour=None, reflet=False)                        # fond creux de l'assiette (plus sombre)
    R.dessus(u, v, 1.28, r * 0.50, mix(JAUNE, 0.66), contour=None, reflet=False)
    R.cone(u, v, 1.28, 2.05, r * 0.42, JAUNE_CLAIR, contour=co)                                         # cône de la trémie
    R.dessus(u, v, 2.05, 0.10, mix(JAUNE_CLAIR, 0.9), contour=co, reflet=False)
    return R


def abreuvoir(cam, u, v, r=1.0):
    """Abreuvoir rond : cuvette gris clair à bord, eau bleue, cloche bleue centrale."""
    R = Rendu(cam, u, v); co = (50, 54, 62)
    R.cylindre(u, v, 0.0, 0.50, r, GRIS, contour=co); R.dessus(u, v, 0.50, r, mix(GRIS, 1.08), contour=co, reflet=False)
    R.dessus(u, v, 0.48, r * 0.80, (96, 140, 196), contour=(40, 80, 130), reflet=False)               # eau
    R.cylindre(u, v, 0.48, 1.10, r * 0.52, BLEU, contour=(30, 60, 110)); R.dessus(u, v, 1.10, r * 0.52, mix(BLEU, 1.1), contour=(30, 60, 110), reflet=True)
    return R


def auge(cam, u, v, th=0.0, L=5.2, W=1.0):
    """Longue auge jaune sur pieds : boîte à creux sombre et lèvre claire, deux pieds gris."""
    R = Rendu(cam, u, v, marge_m=(4.2, 4.2), haut_m=2.0); co = (92, 70, 10)
    LL, WW = (L, W) if th == 0 else (W, L)
    for dx in (-L / 2 + 0.45, L / 2 - 0.45):
        pu, pv = (u + dx, v) if th == 0 else (u, v + dx); R.boite(pu, pv, 0, 0.3 if th == 0 else 0.8, 0.8 if th == 0 else 0.3, 0.38, ACIER, mix(ACIER, 1.2), contour=(60, 62, 66))
    R.boite(u, v, 0.35, LL, WW, 0.55, JAUNE, JAUNE_CLAIR, contour=co, creux=mix(JAUNE, 0.55))
    return R


def pose(im, R, cam, u, v, ombre=True):
    """Colle l'objet (sprite) sur im (RGBA) à son point du sol, avec une ombre douce vers le bas-droite (comme les poules)."""
    spr, (ax, ay) = R.sprite(); x, y = cam.p(u, v, 0); im = im.convert('RGBA')
    if ombre:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = 1.3 * cam.kx * 1.2
        ImageDraw.Draw(sh).ellipse([x - a * 0.7 + 4, y - a * 0.26 + 2, x + a * 1.05 + 4, y + a * 0.30 + 3], fill=(0, 0, 0, 90)); sh = sh.filter(ImageFilter.GaussianBlur(1.3))
        al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
        rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.40 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA')
    im.alpha_composite(spr, (round(x - ax), round(y - ay))); return im
