#!/usr/bin/env python3
"""Accessoires et humains en action de l'interieur cochons v5 (dessin 3D iso supersample x4 en projection du gabarit) :
chariot d'aliment, seau + granules, brouette de lisier, raclette, tuyau haute pression avec jet, flaque. Humains = sprites factory_hd (machine retiree pour les mains en avant)."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); FHD = os.path.join(RACINE, 'assets', 'factory_hd')
S = 4


def sh(col, k): return tuple(int(max(0, min(255, c * k))) for c in col)


class Canvas:
    """Calque supersample sur la zone (x0,y0,x1,y1) de l'image ; les coordonnees monde passent par cam.p."""
    def __init__(self, cam, box):
        self.cam = cam; self.x0, self.y0, self.x1, self.y1 = [int(v) for v in box]; self.w = (self.x1 - self.x0) * S; self.h = (self.y1 - self.y0) * S
        self.im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def pt(self, u, v, z=0.0): x, y = self.cam.p(u, v, z)[:2]; return ((x - self.x0) * S, (y - self.y0) * S)
    def poly(self, pts, col, a=255): self.d.polygon([self.pt(*p) for p in pts], fill=tuple(col) + (a,))
    def line(self, pts, col, wpx=1.0, a=255): self.d.line([self.pt(*p) for p in pts], fill=tuple(col) + (a,), width=max(1, int(wpx * S)), joint='curve')
    def dot(self, p, rpx, col, a=255): x, y = self.pt(*p); r = rpx * S; self.d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(col) + (a,))
    def prism(self, u0, u1, v0, v1, z0, z1, col, k=(1.0, 0.82, 0.62)):
        """Boite : dessus, face +v (vers l'ecran gauche), face +u (vers l'ecran droit)."""
        self.poly([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], sh(col, k[1]))
        self.poly([(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], sh(col, k[2]))
        self.poly([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], sh(col, k[0]))
    def disc_v(self, uc, vc, zc, r, hv, col, k=0.7):
        """Roue a axe v (disque dans le plan u-z), epaisseur hv."""
        pts = lambda v: [(uc + r * math.cos(t), v, zc + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)]
        self.poly(pts(vc - hv / 2), sh(col, 0.55)); self.poly(pts(vc + hv / 2), col); self.poly([(uc + r * 0.45 * math.cos(t), vc + hv / 2 + 0.005, zc + r * 0.45 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16)], (150, 154, 158))
    def result(self):
        return self.im.resize((self.x1 - self.x0, self.y1 - self.y0), Image.LANCZOS), (self.x0, self.y0)


def box_world(cam, pts, pad=8):
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    P = [cam.p(a, b, c)[:2] for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])]; xs = [p[0] for p in P]; ys = [p[1] for p in P]; return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def chariot(cam, u, v):
    """Chariot d'aliment : cuve en plastique bleu pale avec granules et 2 sacs, 2 roues, guidon vers l'ouvrier (u-)."""
    c = Canvas(cam, box_world(cam, [(u - 0.6, v - 0.7, 0), (u + 1.7, v + 0.7, 1.2)])); u0, u1, v0, v1 = u + 0.25, u + 1.55, v - 0.36, v + 0.36
    c.poly([(u0 - 0.05, v0, 0.0), (u1 + 0.1, v0, 0.0), (u1 + 0.1, v1 + 0.1, 0.0), (u0 - 0.05, v1 + 0.1, 0.0)], (0, 0, 0), 70)
    c.prism(u0, u1, v0, v1, 0.22, 0.78, (118, 150, 186)); c.prism(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, 0.76, 0.8, (58, 62, 70))     # cuve + cadre
    # contenu : tas de granules + 2 sacs
    c.poly([(u0 + 0.08, v0 + 0.08, 0.77), (u1 - 0.08, v0 + 0.08, 0.77), (u1 - 0.08, v1 - 0.08, 0.77), (u0 + 0.08, v1 - 0.08, 0.77)], (112, 84, 52))
    c.poly([(u0 + 0.15, v0 + 0.12, 0.79), (u0 + 0.6, v0 + 0.1, 0.9), (u0 + 0.95, v0 + 0.12, 0.8), (u0 + 1.0, v1 - 0.12, 0.8), (u0 + 0.6, v1 - 0.1, 0.9), (u0 + 0.15, v1 - 0.12, 0.79)], (138, 104, 62))
    c.prism(u1 - 0.55, u1 - 0.08, v0 + 0.1, v0 + 0.6, 0.78, 1.0, (226, 220, 200)); c.prism(u1 - 0.55, u1 - 0.08, v0 + 0.62, v1 - 0.08, 0.78, 0.96, (214, 206, 186))
    c.disc_v(u0 + 0.28, v1 + 0.03, 0.16, 0.16, 0.08, (30, 32, 36)); c.disc_v(u1 - 0.3, v1 + 0.03, 0.16, 0.16, 0.08, (30, 32, 36))            # roues cote +v
    c.line([(u0 - 0.02, v0 + 0.05, 0.62), (u - 0.1, v0 + 0.05, 0.95), (u - 0.1, v1 - 0.05, 0.95), (u0 - 0.02, v1 - 0.05, 0.62)], (60, 64, 70), 1.0)   # guidon
    return c.result()


def brouette(cam, u, v):
    """Brouette de lisier : bac vert fonce avec lisier brun, roue avant (+u), 2 mancherons (u-) tenus par l'ouvrier."""
    c = Canvas(cam, box_world(cam, [(u - 0.6, v - 0.7, 0), (u + 1.6, v + 0.7, 1.0)])); u0, u1, v0, v1 = u + 0.3, u + 1.2, v - 0.33, v + 0.33
    c.poly([(u0, v0, 0.0), (u1 + 0.4, v0, 0.0), (u1 + 0.4, v1 + 0.1, 0.0), (u0, v1 + 0.1, 0.0)], (0, 0, 0), 60)
    c.disc_v(u1 + 0.35, 0.0 + v, 0.18, 0.18, 0.1, (28, 30, 34))
    c.prism(u0, u1, v0, v1, 0.34, 0.66, (52, 94, 70))
    c.poly([(u0 + 0.05, v0 + 0.05, 0.66), (u1 - 0.05, v0 + 0.05, 0.66), (u1 - 0.05, v1 - 0.05, 0.66), (u0 + 0.05, v1 - 0.05, 0.66)], (70, 56, 36))
    c.poly([(u0 + 0.1, v0 + 0.1, 0.67), (u0 + 0.4, v0 + 0.12, 0.78), (u1 - 0.15, v0 + 0.1, 0.7), (u1 - 0.15, v1 - 0.1, 0.7), (u0 + 0.4, v1 - 0.12, 0.78), (u0 + 0.1, v1 - 0.1, 0.67)], (88, 70, 44))
    for dv in (v0 + 0.06, v1 - 0.06): c.line([(u0, dv, 0.4), (u - 0.1, dv, 0.9)], (200, 160, 40), 1.1)                                          # mancherons
    c.line([(u1 + 0.35, v, 0.18), (u1 - 0.1, v0 + 0.06, 0.38)], (60, 64, 70), 0.9); c.line([(u1 + 0.35, v, 0.18), (u1 - 0.1, v1 - 0.06, 0.38)], (60, 64, 70), 0.9)
    return c.result()


def seau_granules(cam, u, v, z, tilt=0.0):
    """Seau orange tenu a la main (z = hauteur des mains), granules qui tombent vers (u_t, v_t, z_t) : renvoie le calque."""
    c = Canvas(cam, box_world(cam, [(u - 0.5, v - 0.5, 0), (u + 0.5, v + 0.9, 1.3)], 6))
    r = 0.14
    ring = lambda zz, rr: [(u + rr * math.cos(t), v + rr * math.sin(t) * 1.0, zz) for t in np.linspace(0, 2 * math.pi, 18)]
    c.poly(ring(z - 0.24, r * 0.8), (170, 80, 20)); c.poly([(u - r, v, z - 0.24), (u + r, v, z - 0.24), (u + r * 1.05, v, z), (u - r * 1.05, v, z)], (222, 112, 30))
    c.poly(ring(z, r * 1.05), (240, 130, 40)); c.poly(ring(z - 0.01, r * 0.9), (110, 82, 50))
    c.line([(u - r, v, z), (u, v, z + 0.14), (u + r, v, z)], (70, 70, 76), 0.8)
    return c


def jet_eau(cam, p0, p1, nuage=True, large=1.0):
    """Jet haute pression de p0 (buse) a p1 (impact au sol) : arc blanc-bleu translucide, voile de gouttelettes, eclaboussures et flaque sombre a l'impact."""
    box = box_world(cam, [p0, p1, (p1[0] + 0.8, p1[1] + 0.8, 0), (p1[0] - 0.8, p1[1] - 0.8, 0)], 8); c = Canvas(cam, box); rng = np.random.default_rng(int(abs(p1[0] * 31 + p1[1] * 17)) % 1000)
    n = 24; pts = []
    for i in range(n + 1):
        t = i / n; pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t + 0.10 * math.sin(math.pi * t)))
    c.line(pts, (196, 222, 240), 2.4 * large, 70); c.line(pts, (232, 244, 252), 1.4 * large, 150); c.line(pts, (255, 255, 255), 0.6 * large, 210)
    for _ in range(60):                                                                         # gouttelettes le long du jet et au point d'impact
        t = rng.random() ** 0.8; q = pts[int(t * n)]; c.dot((q[0] + rng.normal(0, 0.05 + 0.1 * t), q[1] + rng.normal(0, 0.05 + 0.1 * t), q[2] + rng.normal(0, 0.04)), rng.uniform(0.3, 0.7), (236, 246, 255), int(rng.uniform(90, 200)))
    for _ in range(70):
        a = rng.uniform(0, 2 * math.pi); r = abs(rng.normal(0, 0.38)); c.dot((p1[0] + r * math.cos(a), p1[1] + r * math.sin(a), abs(rng.normal(0, 0.12))), rng.uniform(0.3, 0.8), (240, 248, 255), int(rng.uniform(100, 230)))
    # flaque sombre humide a l'impact : contour irrigulier, un seul ton + reflet
    rr = lambda sc_: [(p1[0] + sc_ * (0.55 + 0.25 * math.sin(3 * t + 1.3) + 0.12 * math.cos(5 * t)) * math.cos(t) * 1.3, p1[1] + sc_ * (0.55 + 0.25 * math.sin(3 * t + 1.3) + 0.12 * math.cos(5 * t)) * math.sin(t), 0.0) for t in np.linspace(0, 2 * math.pi, 28)]
    c.poly(rr(1.0), (74, 84, 96), 70); c.poly([(q[0] - 0.05, q[1] - 0.05, 0.0) for q in rr(0.45)], (150, 168, 186), 70)
    return c


def tuyau(cam, pts, col=(34, 84, 150)):
    """Flexible (bleu) pose au sol / pendant, liseré clair ; pts = [(u,v,z), ...]."""
    c = Canvas(cam, box_world(cam, pts, 6)); c.line([(p[0], p[1], max(p[2] - 0.0, 0.02)) for p in [(q[0] + 0.02, q[1] + 0.02, q[2]) for q in pts]], (0, 0, 0), 2.6, 60)
    c.line(pts, col, 2.0); c.line([(p[0], p[1], p[2] + 0.025) for p in pts], sh(col, 1.55), 0.8); return c


def raclette(cam, hand, blade_uv):
    """Raclette a long manche (aluminium) : du poing (u,v,z) a la lame sur le sol (u,v), lame noire caoutchouc 0,6 m (axe v) ; renvoie le calque + tas de lisier devant la lame."""
    bu, bv = blade_uv; box = box_world(cam, [hand, (bu - 0.2, bv - 0.5, 0), (bu + 1.0, bv + 0.5, 0.3)], 8); c = Canvas(cam, box)
    # tas de lisier pousse devant la lame (+u)
    c.poly([(bu + 0.02, bv - 0.45, 0.0), (bu + 0.28, bv - 0.4, 0.0), (bu + 0.62, bv - 0.18, 0.0), (bu + 0.7, bv + 0.05, 0.0), (bu + 0.55, bv + 0.3, 0.0), (bu + 0.22, bv + 0.44, 0.0), (bu + 0.02, bv + 0.45, 0.0)], (74, 58, 36), 235)
    c.poly([(bu + 0.05, bv - 0.38, 0.04), (bu + 0.35, bv - 0.3, 0.1), (bu + 0.55, bv, 0.12), (bu + 0.35, bv + 0.3, 0.1), (bu + 0.05, bv + 0.38, 0.04)], (92, 72, 44), 255)
    for _ in range(14): c.dot((bu + np.random.uniform(0.1, 0.5), bv + np.random.uniform(-0.3, 0.3), 0.12), 0.5, (150, 124, 84), 160)
    c.line([hand, (bu, bv, 0.07)], (196, 200, 206), 1.4); c.line([(hand[0], hand[1], hand[2] + 0.01), (bu, bv, 0.08)], (240, 244, 248), 0.5, 160)
    c.poly([(bu - 0.03, bv - 0.32, 0.0), (bu + 0.03, bv - 0.32, 0.0), (bu + 0.03, bv + 0.32, 0.0), (bu - 0.03, bv + 0.32, 0.0)], (24, 24, 26)); c.prism(bu - 0.04, bu, bv - 0.32, bv + 0.32, 0.0, 0.1, (28, 28, 30))
    return c


# ------------------------------------------------------------------ humains
HAUT = 1.75


def machine_efface(im):
    a = np.asarray(im.convert('RGBA')).copy(); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; cut = ((xx >= 58) & (yy >= 88)) | ((xx >= 88) & (yy >= 78)); a[cut, 3] = 0; return Image.fromarray(a, 'RGBA')


def humain(cam, nom, u, v, mir=False, mains_libres=False):
    """Retourne (calque RGBA plein ecran taille locale, position, ancre, mains_xy_ecran). Sprite a 1,75 m ; si 'machine' : l'armoire est retiree (mains en avant)."""
    anc = json.load(open(os.path.join(FHD, 'ancres.json')))['poses/' + nom + '.png']; im = Image.open(os.path.join(FHD, 'poses', nom + '.png')).convert('RGBA')
    if 'machine' in nom and not mains_libres: im = machine_efface(im)
    ys = np.nonzero(np.asarray(im.getchannel('A')) > 40)[0]; haut = anc['ancre_y'] - ys.min(); k = HAUT * cam.kz / haut
    spr = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); ax, ay = anc['ancre_x'] * k, anc['ancre_y'] * k
    mx, my = 74 * k, 82 * k                                   # point entre les deux mains (sprite non retourne)
    if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax; mx = spr.width - mx
    x, y = cam.p(u, v, 0)
    return spr, (round(x - ax), round(y - ay)), (x, y), (x - ax + mx, y - ay + my)


def chute_granules(cam, p0, p1, n=70, seed=3):
    """Granules en chute de la bouche du seau (p0) vers l'auge (p1) : points bruns en arc, un peu disperses."""
    c = Canvas(cam, box_world(cam, [p0, p1, (p1[0] + 0.4, p1[1] + 0.3, 0), (p1[0] - 0.4, p1[1] - 0.3, 0.5)], 6)); rng = np.random.default_rng(seed)
    for _ in range(n):
        t = rng.random(); q = [p0[i] + (p1[i] - p0[i]) * t for i in range(3)]; q[2] += 0.18 * math.sin(math.pi * t) + 0.0; s = 0.03 + 0.08 * t
        c.dot((q[0] + rng.normal(0, s), q[1] + rng.normal(0, s), q[2] + rng.normal(0, 0.03)), rng.uniform(0.5, 0.9), [(138, 100, 58), (112, 80, 46), (156, 120, 74)][rng.integers(3)], int(rng.uniform(170, 255)))
    return c


def sacs_palette(cam, u, v, n=2, h=3):
    """Palette de sacs d'aliment (papier clair rayure verte) empiles : n x n sacs par couche, h couches."""
    c = Canvas(cam, box_world(cam, [(u - 0.2, v - 0.2, 0), (u + 1.3, v + 1.1, 0.2 + 0.18 * h + 0.2)], 6))
    c.prism(u, u + 1.2, v, v + 1.0, 0.0, 0.14, (150, 118, 74), k=(1.0, 0.8, 0.6))
    for L in range(h):
        z0 = 0.14 + 0.19 * L; sh = (1.0, 0.97, 0.94)[L % 3]
        for a in range(2):
            for b in range(2):
                uu = u + 0.02 + a * 0.58; vv = v + 0.02 + b * 0.48; c.prism(uu, uu + 0.56, vv, vv + 0.46, z0, z0 + 0.18, sh_(tuple(int(x * sh) for x in (232, 226, 206))), k=(1.0, 0.86, 0.68))
    return c


def sh_(col): return col


def pot_seaux(cam, u, v, n=3):
    """Pile de seaux gris et un bidon bleu au sol."""
    c = Canvas(cam, box_world(cam, [(u - 0.4, v - 0.4, 0), (u + 0.8, v + 0.6, 0.8)], 5))
    for i in range(n):
        uu, vv, z = u + 0.35 * (i % 2), v + 0.3 * (i // 2), 0.0; r = 0.17
        ring = lambda zz, rr: [(uu + rr * math.cos(t), vv + rr * math.sin(t), zz) for t in np.linspace(0, 2 * math.pi, 18)]
        c.poly([(uu - r, vv, z), (uu + r, vv, z), (uu + r * 1.2, vv, z + 0.3), (uu - r * 1.2, vv, z + 0.3)], (60, 100, 150) if i == 1 else (150, 154, 158)); c.poly(ring(z + 0.3, r * 1.2), (200, 204, 208)); c.poly(ring(z + 0.3, r * 1.0), (70, 72, 76))
    return c


def grille_sol(cam, u, v, lu=1.4, lv=0.5):
    """Caniveau a grille (inox sombre, fentes) + auréole d'humidité sombre autour."""
    c = Canvas(cam, box_world(cam, [(u - 0.5, v - 0.4, 0), (u + lu + 0.5, v + lv + 0.5, 0.05)], 5))
    c.poly([(u - 0.35, v - 0.25, 0), (u + lu + 0.35, v - 0.25, 0), (u + lu + 0.35, v + lv + 0.25, 0), (u - 0.35, v + lv + 0.25, 0)], (70, 78, 88), 60)
    c.poly([(u, v, 0), (u + lu, v, 0), (u + lu, v + lv, 0), (u, v + lv, 0)], (52, 56, 60), 255)
    for i in range(1, 14): c.line([(u + lu * i / 14, v + 0.04, 0.0), (u + lu * i / 14, v + lv - 0.04, 0.0)], (150, 156, 162), 0.8)
    c.line([(u, v + lv, 0.0), (u + lu, v + lv, 0.0)], (190, 194, 198), 0.9)
    return c
