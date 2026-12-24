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
