#!/usr/bin/env python3
"""Primitives 3D orientées (boîtes tournées, cylindres couchés, ellipsoïdes, quadrilatères, tubes) pour les gabarits d'objets (véhicules, animaux)
et de coupes intérieures, rendues à la MÊME projection que le jeu (classe Cam de gabarit_iso). Pillow/numpy seulement."""
import math
import numpy as np
from PIL import Image, ImageDraw
from gabarit_iso import Cam, Scene, SS, ombre
LUM = np.array([0.2, 0.7, 0.65]); LUM = LUM / np.linalg.norm(LUM)       # direction vers la lumière : haut-gauche (face +v éclairée, face +u plus sombre)
VUE = np.array([0.612, 0.612, 0.5]); VUE = VUE / np.linalg.norm(VUE)    # direction vers la caméra (30 degrés d'élévation)


def hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def teinte(col, n):
    f = 0.5 + 0.62 * max(0.0, float(np.dot(n, LUM)))
    return tuple(max(0, min(255, int(c * f))) for c in col)


class Scene3(Scene):
    def _rot(self, du, dv, th):
        c, s = math.cos(th), math.sin(th)
        return du * c - dv * s, du * s + dv * c

    def obox(self, uc, vc, z0, L, W, H, th, col, toit=None, prof=0.0):
        """Boîte orientée : L le long du cap th (rad, 0 = +u, pi/2 = +v), W latéral, H hauteur."""
        cam = self.cam; P = cam.p
        co = {}
        for i, a in enumerate((-L / 2, L / 2)):
            for j, b in enumerate((-W / 2, W / 2)):
                du, dv = self._rot(a, b, th)
                for k, z in enumerate((z0, z0 + H)):
                    co[(i, j, k)] = (uc + du, vc + dv, z)
        faces = [((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1), np.array(self._rot(-1, 0, th) + (0,))),
                 ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1), np.array(self._rot(1, 0, th) + (0,))),
                 ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1), np.array(self._rot(0, -1, th) + (0,))),
                 ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1), np.array(self._rot(0, 1, th) + (0,))),
                 ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1), np.array([0, 0, 1.0]))]

        def dessin(d):
            for (a, b, c_, e, n) in sorted(faces, key=lambda f: float(np.dot(f[4], VUE))):
                if float(np.dot(n, VUE)) <= 0: continue
                cc = (toit or ombre(col, 1.1)) if n[2] > 0.5 else col
                self._poly(d, [P(*co[k]) for k in (a, b, c_, e)], teinte(cc, n))
        self.objs.append((uc + vc + 0.002 * (z0 + H) + prof, dessin))

    def ecyl(self, p0, p1, r, col, n=18, prof=0.0, capcol=None):
        """Cylindre entre deux points 3D (roue, balle ronde, tuyau, patte)."""
        cam = self.cam; P = cam.p
        a = np.array(p0, float); b = np.array(p1, float); ax = b - a; ln = np.linalg.norm(ax)
        if ln < 1e-6: return
        ax /= ln
        t = np.cross(ax, [0, 0, 1.0]);
        if np.linalg.norm(t) < 1e-3: t = np.cross(ax, [1.0, 0, 0])
        t /= np.linalg.norm(t); w = np.cross(ax, t)
        ring = lambda c: [c + r * (math.cos(x) * t + math.sin(x) * w) for x in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        ra, rb = ring(a), ring(b)

        def dessin(d):
            pts = [P(*q) for q in ra + rb]
            nm = np.cross(ax, [0, 0, 1.0]); nm = np.cross(nm, ax) if np.linalg.norm(nm) > 1e-3 else np.array([0, 0, 1.0])
            self._poly(d, hull(pts), teinte(col, nm / (np.linalg.norm(nm) + 1e-9)))
            for c0, sg in ((ra, -1), (rb, 1)):
                if float(np.dot(sg * ax, VUE)) > 0:
                    self._poly(d, [P(*q) for q in c0], teinte(capcol or ombre(col, 0.8), sg * ax))
        m = (a + b) / 2
        self.objs.append((m[0] + m[1] + 0.002 * m[2] + prof, dessin))

    def ell(self, uc, vc, zc, a, b, c, th, col, prof=0.0, n=14):
        """Ellipsoïde (a le long du cap, b latéral, c vertical) : corps d'animal."""
        cam = self.cam; P = cam.p; pts = []
        for i in range(n + 1):
            ph = -math.pi / 2 + math.pi * i / n
            for j in range(2 * n):
                la = math.pi * j / n
                x, y, z = a * math.cos(ph) * math.cos(la), b * math.cos(ph) * math.sin(la), c * math.sin(ph)
                du, dv = self._rot(x, y, th); pts.append(P(uc + du, vc + dv, zc + z))

        def dessin(d):
            h = hull(pts); self._poly(d, h, teinte(col, np.array([0.3, 0.3, 0.8])))
            hl = [(x * 0.55 + sum(p[0] for p in h) / len(h) * 0.45, y * 0.55 + sum(p[1] for p in h) / len(h) * 0.45 - 0.08 * c * cam.kz) for x, y in h]
            self._poly(d, hl, teinte(ombre(col, 1.12), np.array([0.2, 0.7, 0.7])))
        self.objs.append((uc + vc + 0.002 * zc + prof, dessin))

    def quad(self, pts3, col, prof):
        cam = self.cam
        self.objs.append((prof, lambda d: self._poly(d, [cam.p(*q) for q in pts3], col)))

    def tube(self, p0, p1, w, col, prof=None):
        """Tuyau / vis de transfert : segment épais (rectangle écran) entre deux points 3D."""
        cam = self.cam; a = cam.p(*p0); b = cam.p(*p1)
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1; nx, ny = -dy / ln * w / 2, dx / ln * w / 2
        pr = (p0[0] + p0[1] + p1[0] + p1[1]) / 2 + 0.3 if prof is None else prof
        self.objs.append((pr, lambda d: self._poly(d, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], col)))

    def cyl_v(self, uc, vc, r, h, col, z0=0.0, cone=0.0):
        """Cylindre vertical (silo) avec toit conique de hauteur `cone` m."""
        cam = self.cam; P = cam.p
        def dessin(d):
            n = 36; ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
            bas = [P(uc + r * math.cos(a), vc + r * math.sin(a), z0) for a in ang]; haut = [P(uc + r * math.cos(a), vc + r * math.sin(a), z0 + h) for a in ang]
            x0 = min(p[0] for p in bas); x1 = max(p[0] for p in bas); yb = P(uc, vc, z0)[1]; yh = P(uc, vc, z0 + h)[1]
            n_g = 24
            for i in range(n_g):                          # dégradé latéral : clair à gauche, sombre à droite
                xa = x0 + (x1 - x0) * i / n_g; xb = x0 + (x1 - x0) * (i + 1) / n_g; f = 1.12 - 0.55 * (i / n_g)
                self._poly(d, [(xa, yh), (xb, yh), (xb, yb), (xa, yb)], ombre(col, f))
            self._poly(d, [p for p in bas if p[1] >= yb], ombre(col, 0.6))
            self._poly(d, haut, ombre(col, 1.15))
            if cone: self._poly(d, [P(uc, vc, z0 + h + cone)] + haut[:n // 2 + 1] if False else haut, ombre(col, 1.25))
            if cone:
                top = P(uc, vc, z0 + h + cone); self._poly(d, [top, haut[n // 4], haut[0], haut[-n // 4]] if False else hull(haut + [top]), ombre(col, 1.2))
        self.objs.append((uc + vc + 0.002 * (z0 + h), dessin))


def _plat_poly(self, pts, col, nom=None):
    """Sol plat de forme libre (courette irrégulière, fosse)."""
    self.plats.append((pts, None, None, None, col, nom))


def _rendu(self, avec_sol=True):
    c = self.cam
    im = Image.new('RGBA', (c.W * SS, c.H * SS), self.fond + (255,))
    d = ImageDraw.Draw(im)
    if avec_sol:
        self._poly(d, c.losange(), self.sol + (255,))
    for (u0, v0, u1, v1, col, nom) in self.plats:
        if v0 is None: self._poly(d, [c.p(a, b) for a, b in u0], col + (255,))
        elif avec_sol: self._poly(d, [c.p(u0, v0), c.p(u1, v0), c.p(u1, v1), c.p(u0, v1)], col + (255,))
    for _, f in sorted(self.objs, key=lambda t: t[0]):
        f(d)
    return im.resize((c.W, c.H), Image.LANCZOS)


def _rampe(self, u0, v0, u1, v1, z_haut, sens, col, col_cote=None):
    """Rampe de chargement : plan incliné entre z_haut (côté du quai) et 0. sens = 'v+' (descend vers +v) ou 'u+'."""
    P = self.cam.p; cc = col_cote or ombre(col, 0.7)
    if sens == 'v+':
        top = [(u0, v0, z_haut), (u1, v0, z_haut)]; bas = [(u1, v1, 0), (u0, v1, 0)]
        cote = [(u1, v0, 0), (u1, v0, z_haut), (u1, v1, 0)]
    else:
        top = [(u0, v0, z_haut), (u0, v1, z_haut)]; bas = [(u1, v1, 0), (u1, v0, 0)]
        cote = [(u0, v1, 0), (u0, v1, z_haut), (u1, v1, 0)]
    def dessin(d):
        self._poly(d, [P(*q) for q in cote], cc)
        self._poly(d, [P(*q) for q in top + bas], col)
    self.objs.append(((u0 + u1 + v0 + v1) / 2 + 0.01, dessin))


Scene3.plat_poly = _plat_poly; Scene3.rendu = _rendu; Scene3.rampe = _rampe
