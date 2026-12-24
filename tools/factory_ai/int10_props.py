#!/usr/bin/env python3
"""Accessoires supplementaires de l'interieur cochons v6 : auge inox, abreuvoir, balance de pesee, dévidoir/tuyau enroule au sol, marquage au sol."""
import math
import numpy as np
from int5_props import Canvas, box_world, sh


def auge(cam, uc, v, L=3.2, W=0.5, H=0.3):
    """Auge inox (meme geometrie que le gabarit) : dessinee dans le DECOR (avant le nourrissage et les porcs)."""
    c = Canvas(cam, box_world(cam, [(uc - L / 2, v - W / 2, 0), (uc + L / 2, v + W / 2, H)], 6)); acier = (176, 182, 188)
    c.poly([(uc - L / 2, v + W / 2, 0), (uc + L / 2 + 0.1, v + W / 2 + 0.1, 0), (uc + L / 2 + 0.1, v - W / 2, 0), (uc - L / 2, v - W / 2, 0)], (0, 0, 0), 55)
    c.prism(uc - L / 2, uc + L / 2, v - W / 2, v + W / 2, 0.0, H, acier, k=(1.18, 0.9, 0.68))
    c.poly([(uc - L / 2 + 0.05, v - W / 2 + 0.06, H + 0.001), (uc + L / 2 - 0.05, v - W / 2 + 0.06, H + 0.001), (uc + L / 2 - 0.05, v + W / 2 - 0.06, H + 0.001), (uc - L / 2 + 0.05, v + W / 2 - 0.06, H + 0.001)], (96, 100, 106))
    return c.result()


def abreuvoir(cam, u, v):
    c = Canvas(cam, box_world(cam, [(u - 0.4, v - 0.4, 0), (u + 0.4, v + 0.4, 0.4)], 5)); r = 0.28
    ring = lambda z, rr: [(u + rr * math.cos(t), v + rr * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 22)]
    c.poly([(u - r, v, 0), (u + r, v, 0), (u + r, v, 0.35), (u - r, v, 0.35)], (160, 166, 172)); c.poly(ring(0.35, r), (200, 204, 208)); c.poly(ring(0.35, r * 0.8), (110, 160, 200))
    return c.result()


def balance(cam, u, v, part='arr'):
    """Cage de pesee en 2 calques : 'arr' (plateau, barres cote u0/v0, boitier d'affichage) dessine AVANT le porc ; 'av' (barres cote u1/v1, montants avant, portillon) APRES."""
    c = Canvas(cam, box_world(cam, [(u - 0.2, v - 0.2, 0), (u + 2.4, v + 1.3, 1.5)], 6)); u0, u1, v0, v1 = u, u + 1.8, v, v + 0.9; pc = (150, 156, 162)
    if part == 'arr':
        c.poly([(u0 - 0.05, v0 - 0.05, 0), (u1 + 0.12, v0 - 0.05, 0), (u1 + 0.12, v1 + 0.1, 0), (u0 - 0.05, v1 + 0.1, 0)], (0, 0, 0), 60)
        c.prism(u0, u1, v0, v1, 0.0, 0.1, (48, 50, 54), k=(1.3, 0.9, 0.7))
        for (uu, vv) in ((u0, v0), (u1, v0), (u0, v1)): c.line([(uu, vv, 0.1), (uu, vv, 1.0)], pc, 1.4)
        for z in (0.5, 1.0): c.line([(u0, v1, z), (u0, v0, z), (u1, v0, z)], (126, 132, 138), 1.1)
        uu, vv = u1 + 0.55, v0 + 0.1
        c.line([(uu, vv, 0), (uu, vv, 1.0)], (70, 72, 78), 1.4); c.prism(uu - 0.14, uu + 0.14, vv - 0.1, vv + 0.1, 1.0, 1.28, (226, 188, 40), k=(1.1, 0.85, 0.65))
        c.poly([(uu - 0.1, vv + 0.101, 1.07), (uu + 0.1, vv + 0.101, 1.07), (uu + 0.1, vv + 0.101, 1.2), (uu - 0.1, vv + 0.101, 1.2)], (30, 44, 38))
    else:
        c.line([(u1, v1, 0.1), (u1, v1, 1.0)], pc, 1.4)
        for z in (0.5, 1.0): c.line([(u1, v0, z), (u1, v1, z), (u0, v1, z)], (186, 192, 198), 1.1)
        c.line([(u0, v1, 0.12), (u1, v1, 0.12)], (196, 200, 204), 0.7)
    return c.result()


def tuyau_enroule(cam, u, v, R=0.5, n=4):
    """Tuyau haute pression enroule a plat au sol (anneaux concentriques bleus) + queue de flexible."""
    c = Canvas(cam, box_world(cam, [(u - R - 0.2, v - R - 0.2, 0), (u + R + 1.4, v + R + 0.6, 0.15)], 5))
    ring = lambda rr, z=0.0: [(u + rr * math.cos(t), v + rr * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 28)]
    c.poly(ring(R + 0.08), (0, 0, 0), 60)
    for k in range(n):
        c.poly(ring(R - k * (R / (n + 0.8)), 0.02 * k), (34 + 8 * (k % 2), 84 + 10 * (k % 2), 150)); c.poly(ring(R - k * (R / (n + 0.8)) - R / (n + 2.5), 0.02 * k + 0.01), (150, 156, 160) if k == n - 1 else (28, 72, 132))
    c.line([(u + R * 0.7, v + R * 0.7, 0.03), (u + 0.9, v + 0.9, 0.03), (u + 1.3, v + 0.6, 0.03)], (34, 84, 150), 2.0)
    return c.result()


def marquage(cam, segs, larg=0.12, col=(206, 176, 46)):
    """Marquage jaune au sol : segs = [((u0, v0), (u1, v1)), ...] (bandes plates)."""
    pts = [(a[0], a[1], 0) for s in segs for a in s]; c = Canvas(cam, box_world(cam, pts, 5))
    for (a, b) in segs:
        d = np.array(b) - np.array(a); n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9) * larg / 2
        c.poly([(a[0] + n[0], a[1] + n[1], 0), (b[0] + n[0], b[1] + n[1], 0), (b[0] - n[0], b[1] - n[1], 0), (a[0] - n[0], a[1] - n[1], 0)], col, 205)
    return c.result()


# ====================================================================== v8 : PORTES (audit Remy : « on ne voit pas de portes a l'interieur »), jet d'eau, litiere
ACIER = (92, 108, 122)        # portillons : acier peint bleu-gris fonce, contraste avec les cloisons galvanisees claires
JAUNE = (232, 190, 38)


def _vantail(c, A, B, h=1.02, z0=0.1, col=ACIER, nb=6):
    """Vantail a barres entre les points A et B (u,v) : lisses haute/basse/mediane, barreaux, entretoise en croix legere."""
    for z in (z0 + 0.03, (z0 + h) / 2, h):
        c.line([(A[0], A[1], z), (B[0], B[1], z)], sh(col, 0.72), 2.9); c.line([(A[0], A[1], z + 0.025), (B[0], B[1], z + 0.025)], sh(col, 1.55), 1.0)
    for k in range(nb + 1):
        t = k / nb; p = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
        c.line([(p[0], p[1], z0 + 0.03), (p[0], p[1], h)], sh(col, 0.85), 1.7); c.line([(p[0] + .008, p[1] + .008, z0 + 0.03), (p[0] + .008, p[1] + .008, h)], sh(col, 1.5), 0.6)
    c.line([(A[0], A[1], z0 + 0.03), (B[0], B[1], 0.58)], sh(col, 1.1), 1.0)


def portillon(cam, uh, v, ouvert=False, sens=+1, largeur=1.0):
    """Portillon metallique d'enclos : poteau a charnieres (u=uh), vantail vers -u (ferme) ou pivote vers l'allee (ouvert ; sens=+1 : +v, -1 : -v), loquet jaune. v : ligne de la face de l'enclos."""
    free = (uh - largeur, v) if not ouvert else (uh, v + sens * largeur)
    box = box_world(cam, [(uh - largeur - 0.15, v - 0.15, 0), (uh + 0.15, v + sens * largeur + 0.15 * sens, 1.45)], 8); c = Canvas(cam, box)
    for p in ((uh - largeur, v), (uh, v)) if not ouvert else ((uh, v), (uh - largeur, v)):
        pass
    c.poly([(uh - largeur - 0.05, v - 0.04, 0), (uh + 0.1, v - 0.04, 0), (uh + 0.1, v + 0.12, 0), (uh - largeur - 0.05, v + 0.12, 0)], (0, 0, 0), 38)
    if ouvert: c.poly([(uh - 0.05, v, 0), (uh + 0.12, v, 0), (uh + 0.12, v + sens * largeur, 0), (uh - 0.05, v + sens * largeur, 0)], (0, 0, 0), 40)
    _vantail(c, (uh, v), free, h=1.2, z0=0.08, nb=7)
    # poteaux (charniere : gros poteau gris fonce ; cote loquet : petit poteau)
    c.prism(uh - 0.07, uh + 0.07, v - 0.07, v + 0.07, 0.0, 1.34, (74, 80, 86), k=(1.2, 0.85, 0.62))
    if not ouvert: c.prism(free[0] - 0.06, free[0] + 0.04, v - 0.06, v + 0.06, 0.0, 1.28, (84, 90, 96), k=(1.2, 0.85, 0.62))
    for z in (0.3, 0.84):                                                    # charnieres
        c.prism(uh - 0.09, uh + 0.09, v - 0.09, v + 0.09, z - 0.04, z + 0.04, (34, 36, 40), k=(1.2, 0.85, 0.62))
    lx, lv = free; c.prism(lx - 0.05, lx + 0.05, lv - 0.08, lv + 0.08, 0.55, 0.7, JAUNE, k=(1.15, 0.9, 0.7)); c.dot((lx, lv + 0.085, 0.62), 1.1, (255, 226, 96))
    return c


def porte_coulissante(cam, u_a, u_b, v, ouverts=(False, True)):
    """Portes de tri coulissantes : rail porteur a 1,5 m (poteaux d'extremite), deux panneaux a barreaux sur chariots ; le 2e est repousse a droite (ouvert)."""
    box = box_world(cam, [(u_a - 0.3, v - 0.2, 0), (u_b + 1.6, v + 0.25, 1.7)], 8); c = Canvas(cam, box); w = 1.2
    c.line([(u_a, v + 0.02, 1.52), (u_b + 1.2, v + 0.02, 1.52)], (60, 64, 70), 2.6); c.line([(u_a, v + 0.04, 1.55), (u_b + 1.2, v + 0.04, 1.55)], (150, 156, 164), 0.9)
    for uu in (u_a - 0.05, u_b + 1.2): c.prism(uu - 0.06, uu + 0.06, v - 0.05, v + 0.07, 0.0, 1.55, (70, 76, 82), k=(1.2, 0.85, 0.62))
    pos = [u_a + 0.05, u_a + w + 0.15]
    for i, op in enumerate(ouverts):
        s = pos[i] + (1.25 if op else 0.0)
        _vantail(c, (s, v + 0.04), (s + w, v + 0.04), h=1.2, z0=0.08, nb=7)
        for uu in (s + 0.15, s + w - 0.15): c.line([(uu, v + 0.04, 1.2), (uu, v + 0.02, 1.5)], (40, 42, 46), 1.3); c.dot((uu, v + 0.02, 1.53), 1.5, (24, 26, 30))
        c.prism(s + w - 0.02, s + w + 0.06, v, v + 0.1, 0.45, 0.65, JAUNE, k=(1.15, .9, .7))
    return c


def cadre_porte(cam, u, v0, v1, h=2.15, rideau=False, bande=True, axe='v', couleur=(206, 208, 206)):
    """Portique de porte dans le plan u=cte (axe 'v' : le cadre s'etend selon v) : 2 montants a bandes jaune/noir, linteau, rideau a lanieres PVC (option)."""
    box = box_world(cam, [(u - 0.3, v0 - 0.2, 0), (u + 0.3, v1 + 0.2, h + 0.4)], 8); c = Canvas(cam, box)
    if rideau:
        n = 9
        for k in range(n):
            vv = v0 + 0.05 + (v1 - v0 - 0.1) * (k + .5) / n; c.line([(u, vv, 0.06), (u, vv, h - 0.05)], (150 + 10 * (k % 2), 168 + 8 * (k % 2), 160), 3.0, 150); c.line([(u, vv + .03, 0.06), (u, vv + .03, h - 0.05)], (214, 226, 220), 0.7, 130)
        c.poly([(u, v0, 0.0), (u, v1, 0.0), (u, v1, 0.18), (u, v0, 0.18)], (60, 64, 62), 60)
    for vv in (v0, v1): c.prism(u - 0.1, u + 0.1, vv - 0.07, vv + 0.07, 0.0, h, couleur, k=(1.15, 0.85, 0.62))
    c.prism(u - 0.1, u + 0.1, v0 - 0.07, v1 + 0.07, h, h + 0.16, couleur, k=(1.15, 0.85, 0.62))
    if bande:
        for vv in (v0, v1):
            for k in range(6): c.poly([(u + 0.105, vv - 0.07, 0.15 + k * 0.3), (u + 0.105, vv + 0.07, 0.15 + k * 0.3), (u + 0.105, vv + 0.07, 0.27 + k * 0.3), (u + 0.105, vv - 0.07, 0.27 + k * 0.3)], (28, 28, 30) if k % 2 else JAUNE)
        for k in range(int((v1 - v0) / 0.3)): c.poly([(u + 0.105, v0 + k * 0.3, h + 0.02), (u + 0.105, v0 + k * 0.3 + 0.15, h + 0.02), (u + 0.105, v0 + k * 0.3 + 0.15, h + 0.14), (u + 0.105, v0 + k * 0.3, h + 0.14)], JAUNE)
    return c


def cadre_porte_v(cam, v, u0, u1, h=2.55, boitier=True):
    """Portique du quai (plan v=cte) : montants a bandes jaune/noir, caisson de rideau metallique au linteau, feu vert, butoirs caoutchouc au sol."""
    box = box_world(cam, [(u0 - 0.3, v - 0.4, 0), (u1 + 0.3, v + 0.5, h + 0.6)], 8); c = Canvas(cam, box)
    c.poly([(u0 + 0.2, v + 0.4, 0), (u1 - 0.2, v + 0.4, 0), (u1 - 0.2, v - 0.8, 0), (u0 + 0.2, v - 0.8, 0)], (0, 0, 0), 0)
    for uu in (u0, u1): c.prism(uu - 0.09, uu + 0.09, v - 0.09, v + 0.09, 0.0, h, (200, 204, 204), k=(1.15, 0.85, 0.62))
    for uu in (u0, u1):
        for k in range(8): c.poly([(uu - 0.09, v + 0.095, 0.1 + k * 0.28), (uu + 0.09, v + 0.095, 0.1 + k * 0.28), (uu + 0.09, v + 0.095, 0.24 + k * 0.28), (uu - 0.09, v + 0.095, 0.24 + k * 0.28)], (28, 28, 30) if k % 2 else JAUNE)
    c.prism(u0 - 0.1, u1 + 0.1, v - 0.18, v + 0.18, h, h + 0.5, (122, 128, 136), k=(1.2, 0.85, 0.62))                      # caisson du rideau
    c.poly([(u0, v + 0.185, h + 0.1), (u1, v + 0.185, h + 0.1), (u1, v + 0.185, h + 0.2), (u0, v + 0.185, h + 0.2)], (60, 64, 70))
    c.dot((u1 - 0.3, v + 0.2, h + 0.33), 1.6, (60, 210, 90)); c.dot((u1 - 0.65, v + 0.2, h + 0.33), 1.6, (200, 50, 40))
    for uu in (u0 + 0.35, u1 - 0.35): c.prism(uu - 0.14, uu + 0.14, v + 0.0, v + 0.26, 0.55, 1.15, (30, 30, 32), k=(1.2, 0.85, 0.62))   # butoirs
    return c


def plaque_quai(cam, u0, u1, v0, v1):
    """Pont de quai : plaque d'acier larmee + bande jaune/noire au bord."""
    box = box_world(cam, [(u0, v0, 0), (u1, v1, 0.06)], 6); c = Canvas(cam, box)
    c.poly([(u0, v0, 0.03), (u1, v0, 0.03), (u1, v1, 0.03), (u0, v1, 0.03)], (124, 130, 136)); c.poly([(u0, v1 - 0.4, 0.035), (u1, v1 - 0.4, 0.035), (u1, v1, 0.035), (u0, v1, 0.035)], (112, 118, 124))
    rng = np.random.default_rng(4)
    for _ in range(90): u = rng.uniform(u0 + .1, u1 - .1); v = rng.uniform(v0 + .05, v1 - .05); c.line([(u, v, 0.04), (u + 0.1, v + 0.05, 0.04)], (170, 176, 182), 0.5, 200)
    n = int((u1 - u0) / 0.3)
    for k in range(n):
        if k % 2 == 0: c.poly([(u0 + k * 0.3, v1 - 0.12, 0.04), (u0 + k * 0.3 + 0.3, v1 - 0.12, 0.04), (u0 + k * 0.3 + 0.3, v1, 0.04), (u0 + k * 0.3, v1, 0.04)], JAUNE)
        else: c.poly([(u0 + k * 0.3, v1 - 0.12, 0.04), (u0 + k * 0.3 + 0.3, v1 - 0.12, 0.04), (u0 + k * 0.3 + 0.3, v1, 0.04), (u0 + k * 0.3, v1, 0.04)], (30, 30, 32))
    return c


def porte_double_mur(cam, v0, v1, h=2.3):
    """Porte de service double dans le mur du fond (plan u=0, face +u), vantaux metal gris-bleu avec barre anti-panique, hublots, panneau de sortie vert et luminaire."""
    box = box_world(cam, [(0, v0 - 0.3, 0), (0.3, v1 + 0.3, h + 0.8)], 8); c = Canvas(cam, box); u = 0.03; vm = (v0 + v1) / 2
    c.poly([(u, v0 - 0.12, 0), (u, v1 + 0.12, 0), (u, v1 + 0.12, h + 0.12), (u, v0 - 0.12, h + 0.12)], (196, 198, 194))        # encadrement beton
    for (a, b) in ((v0, vm - 0.02), (vm + 0.02, v1)):
        c.poly([(u + .01, a, 0.0), (u + .01, b, 0.0), (u + .01, b, h), (u + .01, a, h)], (96, 112, 126)); c.poly([(u + .01, a + .08, 0.2), (u + .01, b - .08, 0.2), (u + .01, b - .08, 1.2), (u + .01, a + .08, 1.2)], (84, 98, 110))
        c.poly([(u + .015, a + .2, 1.45), (u + .015, b - .2, 1.45), (u + .015, b - .2, 1.95), (u + .015, a + .2, 1.95)], (150, 172, 188))                                     # hublot
        c.line([(u + .02, a + .2, 1.45), (u + .02, b - .2, 1.95)], (210, 226, 236), 0.7, 120)
    for vv in (vm - 0.22, vm + 0.22): c.line([(u + .03, vv - 0.18, 1.0), (u + .03, vv + 0.18, 1.0)], (220, 222, 224), 2.0)                                                         # barres anti-panique
    c.line([(u + .02, vm, 0.0), (u + .02, vm, h)], (60, 66, 72), 1.0)
    c.poly([(u + .02, vm - 0.35, h + 0.25), (u + .02, vm + 0.35, h + 0.25), (u + .02, vm + 0.35, h + 0.55), (u + .02, vm - 0.35, h + 0.55)], (36, 150, 84)); c.line([(u + .03, vm - 0.2, h + 0.4), (u + .03, vm + 0.2, h + 0.4)], (240, 250, 240), 1.2)
    c.poly([(u + .01, v0 - 0.12, 0.0), (u + 0.5, v0 - 0.12, 0.0), (u + 0.5, v1 + 0.12, 0.0), (u + .01, v1 + 0.12, 0.0)], (0, 0, 0), 28)
    return c


def pediluve(cam, u0, u1, v0, v1):
    """Pediluve : bac bas en beton/inox, liquide vert-bleu, rebord jaune ; tapis anti-derapant devant."""
    box = box_world(cam, [(u0 - 0.5, v0 - 0.3, 0), (u1 + 0.8, v1 + 0.3, 0.16)], 8); c = Canvas(cam, box)
    c.poly([(u1 + 0.05, v0, 0.0), (u1 + 0.75, v0, 0.0), (u1 + 0.75, v1, 0.0), (u1 + 0.05, v1, 0.0)], (46, 50, 52))                         # tapis
    for k in range(5): c.line([(u1 + 0.1 + k * 0.13, v0 + .05, 0.005), (u1 + 0.1 + k * 0.13, v1 - .05, 0.005)], (72, 76, 78), 0.8)
    c.prism(u0, u1, v0, v1, 0.0, 0.13, (150, 154, 156), k=(1.15, 0.85, 0.62))
    c.poly([(u0 + .08, v0 + .08, 0.13), (u1 - .08, v0 + .08, 0.13), (u1 - .08, v1 - .08, 0.13), (u0 + .08, v1 - .08, 0.13)], (70, 146, 142), 235)
    c.poly([(u0 + .12, v0 + .12, 0.135), (u0 + .5, v0 + .12, 0.135), (u0 + .45, v0 + .3, 0.135), (u0 + .12, v0 + .25, 0.135)], (150, 206, 200), 120)
    c.line([(u0, v1, 0.13), (u1, v1, 0.13), (u1, v0, 0.13)], JAUNE, 1.4)
    return c


def lavabo_mural(cam, v):
    """Lave-mains inox + distributeur sur le mur u=0 (face +u), a 0,9 m."""
    box = box_world(cam, [(0, v - 0.4, 0), (0.6, v + 0.4, 1.7)], 6); c = Canvas(cam, box)
    c.line([(0.04, v, 0.0), (0.04, v, 0.85)], (150, 154, 158), 2.2); c.prism(0.0, 0.45, v - 0.28, v + 0.28, 0.82, 0.9, (190, 194, 198), k=(1.15, 0.85, 0.62))
    c.poly([(0.04, v - 0.2, 0.9), (0.04, v + 0.2, 0.9), (0.04, v + 0.2, 1.5), (0.04, v - 0.2, 1.5)], (210, 214, 218), 120); c.line([(0.06, v, 0.95), (0.1, v, 1.1), (0.2, v, 1.1)], (200, 204, 208), 1.6)
    c.prism(0.02, 0.1, v + 0.3, v + 0.5, 1.1, 1.35, (232, 232, 226), k=(1.1, 0.85, 0.6))
    return c


def portique_sas(cam, u, v0, v1, h=2.1):
    """Portillon de sas : cadre en profile + vantail battant ouvert vers l'interieur, panneau « SAS »."""
    c = cadre_porte(cam, u, v0, v1, h=h, rideau=False, bande=False, couleur=(204, 206, 206))
    box = c.x0, c.y0, c.x1, c.y1
    return c


def jet_eau2(cam, p0, p1, seed=0):
    """Jet haute pression realiste : lance qui s'evase (3 filets + brume), arc balistique, couronne d'eclaboussures a l'impact, gouttes brillantes, flaque sombre irreguliere."""
    box = box_world(cam, [p0, p1, (p1[0] + 1.1, p1[1] + 1.1, 0.5), (p1[0] - 1.1, p1[1] - 1.1, 0)], 10); c = Canvas(cam, box); rng = np.random.default_rng(seed + int(abs(p1[0] * 13 + p1[1] * 7)) % 997)
    n = 30; hau = 0.22 + 0.12 * math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    def arc(dv=(0, 0), dz=0.0):
        pts = []
        for i in range(n + 1):
            t = i / n; pts.append((p0[0] + (p1[0] - p0[0]) * t + dv[0] * t * t, p0[1] + (p1[1] - p0[1]) * t + dv[1] * t * t, p0[2] + (p1[2] - p0[2]) * t + hau * 4 * t * (1 - t) + dz * t))
        return pts
    main = arc()
    for i in range(n):                                                                       # filet principal : epaissit puis se desagrege
        t = i / n; w = 2.8 - 1.2 * t; a = int(150 - 40 * t)
        seg = main[i:i + 2]; c.line(seg, (180, 206, 226), w + 1.2, 70); c.line(seg, (222, 238, 248), w, a); c.line(seg, (255, 255, 255), max(0.5, w * 0.35), min(255, a + 70))
    for dv in ((0.07, -0.05), (-0.06, 0.06), (0.1, 0.02)):                                    # filets lateraux (evasement)
        pts = arc(dv, 0.04 * (1 if dv[0] > 0 else -1)); c.line(pts[n // 3:], (226, 240, 250), 1.2, 110)
    for _ in range(140):                                                                    # gouttelettes autour de la trajectoire (plus nombreuses vers l'impact)
        t = rng.random() ** 0.7; q = main[min(n, int(t * n))]; s = 0.03 + 0.14 * t
        c.dot((q[0] + rng.normal(0, s), q[1] + rng.normal(0, s), q[2] + rng.normal(0, s * 0.7)), rng.uniform(0.35, 0.95), (244, 250, 255) if rng.random() < 0.6 else (200, 222, 240), int(rng.uniform(130, 255)))
    for _ in range(110):                                                                    # couronne d'eclaboussures
        a = rng.uniform(0, 2 * math.pi); r = abs(rng.normal(0, 0.34)); z = abs(rng.normal(0, 0.16)) * (1.2 - r)
        c.dot((p1[0] + r * math.cos(a) * 1.2, p1[1] + r * math.sin(a), z), rng.uniform(0.35, 0.9), (250, 252, 255), int(rng.uniform(150, 255)))
    # flaque humide : contour irregulier, reflet clair + bord sombre + ruisselets
    def blob(s_, dz=0.0, dx=0.0):
        return [(p1[0] + s_ * (0.7 + 0.28 * math.sin(3 * t + 1.1) + 0.16 * math.cos(5 * t + .4)) * math.cos(t) * 1.45 + dx, p1[1] + s_ * (0.7 + 0.28 * math.sin(3 * t + 1.1) + 0.16 * math.cos(5 * t + .4)) * math.sin(t) * 0.9, dz) for t in np.linspace(0, 2 * math.pi, 40)]
    c.poly(blob(1.12), (62, 70, 80), 64); c.poly(blob(0.9), (96, 112, 128), 70); c.poly(blob(0.45, 0.0, -0.1), (190, 208, 224), 110)
    c.line([(p1[0] - 0.9, p1[1] - 0.25, 0.0), (p1[0] - 0.4, p1[1] - 0.05, 0.0)], (190, 208, 224), 1.0, 110)
    return c


def litiere(cam, u0, u1, v0, v1, graine=3, n=1100):
    """Litiere de paille dans un enclos plein : ombrage de fond jaune-brun + brins courts tous azimuts (clairs, dores, bruns) + quelques tas."""
    box = box_world(cam, [(u0, v0, 0), (u1, v1, 0.1)], 6); c = Canvas(cam, box); rng = np.random.default_rng(graine)
    for _ in range(26):
        uc = rng.uniform(u0 + .4, u1 - .4); vc = rng.uniform(v0 + .4, v1 - .4); r = rng.uniform(0.5, 1.2)
        c.poly([(uc + r * math.cos(t) * (0.8 + 0.3 * math.sin(5 * t + uc)), vc + r * math.sin(t) * (0.8 + 0.3 * math.cos(4 * t + vc)) * 0.8, 0.0) for t in np.linspace(0, 2 * math.pi, 18)], (176, 146, 84), int(rng.uniform(34, 70)))
    cols = [(214, 186, 112), (226, 200, 130), (196, 160, 90), (170, 134, 72), (236, 214, 150)]
    for _ in range(n):
        u = rng.uniform(u0 + .1, u1 - .1); v = rng.uniform(v0 + .1, v1 - .1); a = rng.uniform(0, math.pi); L = rng.uniform(0.18, 0.5)
        c.line([(u, v, 0.01), (u + L * math.cos(a), v + L * math.sin(a), 0.012 + 0.03 * rng.random())], cols[rng.integers(0, 5)], 0.8, int(rng.uniform(150, 235)))
    return c


def lampe_murale(cam, u, z=3.0):
    """Applique industrielle sur le mur du fond (plan v=0, face +v) : bras, abat-jour metal, verre chaud."""
    box = box_world(cam, [(u - 0.5, 0, z - 0.6), (u + 0.5, 0.7, z + 0.4)], 8); c = Canvas(cam, box)
    c.line([(u, 0.02, z), (u, 0.4, z + 0.12)], (50, 54, 58), 2.0); c.prism(u - 0.28, u + 0.28, 0.3, 0.55, z + 0.08, z + 0.26, (70, 76, 82), k=(1.2, 0.85, 0.62))
    c.poly([(u - 0.24, 0.3, z + 0.08), (u + 0.24, 0.3, z + 0.08), (u + 0.2, 0.56, z + 0.07), (u - 0.2, 0.56, z + 0.07)], (255, 226, 160))
    return c


# ====================================================================== v10 : ouvertures jumelles de l'exterieur (portes, fenetres, trappes) + lumiere
def fenetre_mur_fond(cam, u0, u1, z0=1.9, z1=3.05):
    """Fenetre haute sur le mur du fond (plan v=0.31) : cadre blanc, vitrage clair a degrade ciel, croisillon, appui ; lumiere entrante ajoutee a l'etalonnage."""
    box = box_world(cam, [(u0 - 0.2, 0.2, z0 - 0.2), (u1 + 0.2, 0.6, z1 + 0.2)], 8); c = Canvas(cam, box); v = 0.31
    c.poly([(u0 - 0.2, v, z0 - 0.2), (u1 + 0.2, v, z0 - 0.2), (u1 + 0.2, v, z1 + 0.2), (u0 - 0.2, v, z1 + 0.2)], (54, 36, 30), 150)       # ombre de la baie (retombee de brique)
    c.poly([(u0 - 0.1, v, z0 - 0.1), (u1 + 0.1, v, z0 - 0.1), (u1 + 0.1, v, z1 + 0.1), (u0 - 0.1, v, z1 + 0.1)], (214, 214, 208))
    n = 6
    for k in range(n):
        za = z0 + (z1 - z0) * k / n; zb = z0 + (z1 - z0) * (k + 1) / n; t = k / (n - 1); col = (int(120 + 100 * t), int(172 + 62 * t), int(226 + 24 * t))
        c.poly([(u0, v, za), (u1, v, za), (u1, v, zb), (u0, v, zb)], col)
    um = (u0 + u1) / 2; c.line([(um, v, z0), (um, v, z1)], (226, 226, 220), 1.6); c.line([(u0, v, (z0 + z1) / 2), (u1, v, (z0 + z1) / 2)], (226, 226, 220), 1.6)
    c.line([(u0 + 0.1, v, z1 - 0.1), (u0 + 0.5, v, z1 - 0.5)], (255, 255, 255), 1.4, 150)
    c.prism(u0 - 0.15, u1 + 0.15, v, v + 0.16, z0 - 0.14, z0 - 0.06, (200, 200, 194), k=(1.15, .85, .62))
    return c


def trappe_mur_fond(cam, u0, u1, h=1.2):
    """Trappe a porcs vers le parc dans le mur du fond (plan v=0.31) : cadre acier jaune, rideau de lanieres PVC sombres, seuil beton."""
    box = box_world(cam, [(u0 - 0.2, 0.2, 0), (u1 + 0.2, 0.7, h + 0.2)], 8); c = Canvas(cam, box); v = 0.31
    c.poly([(u0 - 0.1, v, 0), (u1 + 0.1, v, 0), (u1 + 0.1, v, h + 0.1), (u0 - 0.1, v, h + 0.1)], (210, 170, 40))
    c.poly([(u0, v, 0.0), (u1, v, 0.0), (u1, v, h), (u0, v, h)], (28, 30, 32)); n = 7
    for k in range(n): vv = u0 + (u1 - u0) * (k + .5) / n; c.line([(vv, v, 0.03), (vv, v, h - 0.03)], (96 + 12 * (k % 2), 112 + 10 * (k % 2), 104), 2.6, 200)
    c.line([(u0 - 0.1, v, h + 0.1), (u1 + 0.1, v, h + 0.1)], (240, 200, 60), 1.4); c.poly([(u0 - 0.15, v, 0), (u1 + 0.15, v, 0), (u1 + 0.15, v + 0.3, 0), (u0 - 0.15, v + 0.3, 0)], (150, 150, 144), 255)
    return c


def fenetre_fantome_v(cam, v, u0, u1, z0=1.1, z1=2.3):
    """Fenetre de la face avant (mur coupe a 0,75 m dans cette vue) : cadre + vitrage translucide pose dans le plan du mur, comme un calque de coupe ; lumiere au sol ajoutee a l'etalonnage."""
    box = box_world(cam, [(u0 - 0.2, v - 0.1, z0 - 0.2), (u1 + 0.2, v + 0.1, z1 + 0.2)], 8); c = Canvas(cam, box)
    c.poly([(u0 - 0.35, v, 0.75), (u1 + 0.35, v, 0.75), (u1 + 0.35, v, z1 + 0.3), (u0 - 0.35, v, z1 + 0.3)], (150, 92, 70), 46)                 # pan de mur en transparence (coupe)
    c.poly([(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)], (200, 226, 244), 70)
    for (a, b) in (((u0, z0), (u1, z0)), ((u1, z0), (u1, z1)), ((u1, z1), (u0, z1)), ((u0, z1), (u0, z0))): c.line([(a[0], v, a[1]), (b[0], v, b[1])], (236, 238, 232), 2.2)
    um = (u0 + u1) / 2; c.line([(um, v, z0), (um, v, z1)], (236, 238, 232), 1.4); c.line([(u0, v, (z0 + z1) / 2), (u1, v, (z0 + z1) / 2)], (236, 238, 232), 1.4)
    c.line([(u0 + 0.1, v, z1 - 0.15), (u0 + 0.45, v, z1 - 0.55)], (255, 255, 255), 1.3, 170)
    return c


def porte_service_v(cam, v, u0, u1, h=2.2):
    """Porte de service double de la face avant, vue de l'interieur, battants entrouverts : montants acier gris-bleu, linteau, seuil, bande de lumiere du jour dans l'ouverture (battants rabattus contre le montant)."""
    box = box_world(cam, [(u0 - 0.3, v - 0.4, 0), (u1 + 0.3, v + 0.3, h + 0.3)], 8); c = Canvas(cam, box)
    c.poly([(u0, v, 0.0), (u1, v, 0.0), (u1, v, h), (u0, v, h)], (236, 240, 232), 70)
    for uu in (u0, u1): c.prism(uu - 0.09, uu + 0.09, v - 0.07, v + 0.09, 0.0, h, (92, 106, 120), k=(1.2, .85, .62))
    c.prism(u0 - 0.09, u1 + 0.09, v - 0.07, v + 0.09, h, h + 0.14, (92, 106, 120), k=(1.2, .85, .62))
    c.poly([(u0 + 0.09, v + 0.1, 0.0), (u0 + 0.09 + 0.55, v + 0.1 - 0.45, 0.0), (u0 + 0.09 + 0.55, v + 0.1 - 0.45, h - 0.05), (u0 + 0.09, v + 0.1, h - 0.05)], (110, 126, 140), 255)       # battant gauche entrouvert
    c.poly([(u1 - 0.09, v + 0.1, 0.0), (u1 - 0.09 - 0.55, v + 0.1 - 0.45, 0.0), (u1 - 0.09 - 0.55, v + 0.1 - 0.45, h - 0.05), (u1 - 0.09, v + 0.1, h - 0.05)], (96, 112, 126), 255)
    c.poly([(u0 - 0.1, v + 0.3, 0.0), (u1 + 0.1, v + 0.3, 0.0), (u1 + 0.1, v - 0.1, 0.0), (u0 - 0.1, v - 0.1, 0.0)], (164, 164, 156))
    c.poly([(u0 + 0.5, v + 0.12, h + 0.2), (u1 - 0.5, v + 0.12, h + 0.2), (u1 - 0.5, v + 0.12, h + 0.45), (u0 + 0.5, v + 0.12, h + 0.45)], (36, 150, 84)); c.line([(u0 + 0.7, v + 0.13, h + 0.33), (u1 - 0.7, v + 0.13, h + 0.33)], (240, 250, 240), 1.1)
    return c


def fenetre_mur_ouest(cam, v0, v1, z0=2.2, z1=3.05):
    """Fenetre haute du mur ouest (plan u=0,12, face +u) : cadre blanc, vitrage a degrade ciel, croisillon, appui."""
    box = box_world(cam, [(0.0, v0 - 0.2, z0 - 0.2), (0.5, v1 + 0.2, z1 + 0.2)], 8); c = Canvas(cam, box); u = 0.12
    c.poly([(u, v0 - 0.2, z0 - 0.2), (u, v1 + 0.2, z0 - 0.2), (u, v1 + 0.2, z1 + 0.2), (u, v0 - 0.2, z1 + 0.2)], (54, 36, 30), 150)
    c.poly([(u, v0 - 0.1, z0 - 0.1), (u, v1 + 0.1, z0 - 0.1), (u, v1 + 0.1, z1 + 0.1), (u, v0 - 0.1, z1 + 0.1)], (214, 214, 208)); n = 6
    for k in range(n):
        za = z0 + (z1 - z0) * k / n; zb = z0 + (z1 - z0) * (k + 1) / n; t = k / (n - 1); col = (int(120 + 100 * t), int(172 + 62 * t), int(226 + 24 * t))
        c.poly([(u, v0, za), (u, v1, za), (u, v1, zb), (u, v0, zb)], col)
    vm = (v0 + v1) / 2; c.line([(u, vm, z0), (u, vm, z1)], (226, 226, 220), 1.6); c.line([(u, v0, (z0 + z1) / 2), (u, v1, (z0 + z1) / 2)], (226, 226, 220), 1.6)
    c.line([(u, v0 + 0.1, z1 - 0.1), (u, v0 + 0.5, z1 - 0.5)], (255, 255, 255), 1.4, 150)
    c.prism(u, u + 0.16, v0 - 0.15, v1 + 0.15, z0 - 0.14, z0 - 0.06, (200, 200, 194), k=(1.15, .85, .62))
    return c


def mur_fantome_avant(cam, v=16.0, u0=0.0, u1=48.0, z0=0.5, z1=3.8, portees=5.0):
    """Face avant (sud) du batiment en coupe : voile quasi transparent de la hauteur du mur, lisse de rive (z1), poteaux de portique tous les 5 m ; les portes et fenetres y sont posees par-dessus."""
    box = box_world(cam, [(u0 - 0.3, v - 0.2, z0 - 0.1), (u1 + 0.3, v + 0.2, z1 + 0.2)], 6); c = Canvas(cam, box)
    c.poly([(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)], (176, 196, 214), 28)
    c.line([(u0, v, z1), (u1, v, z1)], (214, 216, 214), 1.8, 170); c.line([(u0, v, z1 - 0.12), (u1, v, z1 - 0.12)], (120, 126, 134), 0.8, 120)
    n = int((u1 - u0) / portees)
    for k in range(n + 1):
        uu = u0 + k * portees; c.line([(uu, v, z0), (uu, v, z1)], (196, 200, 204), 1.5, 150)
    return c
