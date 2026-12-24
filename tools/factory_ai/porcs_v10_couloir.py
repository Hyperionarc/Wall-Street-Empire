#!/usr/bin/env python3
"""Ext cochons v8 (F+9 circulation) : couloir clos parc -> batiment. Portail a l'angle du parc (u 57.7-59.2, v 26), couloir de 1,5 m le long des silos (cote +u), coude devant le pignon visible (u=52), rampe beton + trappe a rideau a lanieres dans le pignon (v 41.2-42.4).
Dessin iso (Canvas supersample) : sol et clotures du fond AVANT les porcs ; clotures de devant APRES."""
import math
import numpy as np
from PIL import Image
from int5_props import Canvas, box_world, sh

U_W, U_E = 57.7, 59.2          # couloir nord-sud (cote parc)
V_N, V_S = 40.95, 42.75          # bras est-ouest vers le pignon (u=52)
V_P = 25.0                     # debut du couloir (angle du parc)
U_G = 52.0                     # pignon
BOIS = (104, 78, 52)


def _poste(c, u, v, h=1.25):
    c.prism(u - 0.07, u + 0.07, v - 0.07, v + 0.07, 0.0, h, BOIS, k=(1.15, 0.85, 0.62))


def _cloture(c, p0, p1, h=0.98, pas=1.8):
    n = max(1, int(round(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / pas)))
    for z in (0.42, 0.85): c.line([(p0[0], p0[1], z), (p1[0], p1[1], z)], sh(BOIS, 1.0), 1.0, 215)
    for z in (0.42, 0.85): c.line([(p0[0], p0[1], z + 0.04), (p1[0], p1[1], z + 0.04)], sh(BOIS, 1.3), 0.6, 170)
    for k in range(n + 1): _poste(c, p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n, h)


def fond(im, cam, rnd):
    """Sol du couloir + rampe + trappe du pignon + clotures du fond (ouest u=57.7, nord v=41.2) + portail."""
    im = im.convert('RGBA')
    # sol : terre tassee beige + concassé
    box = box_world(cam, [(U_G - 0.2, V_P - 0.2, 0), (U_E + 0.3, V_S + 0.3, 0.3)], 8); c = Canvas(cam, box)
    sol = (150, 134, 108)
    c.poly([(U_W, V_P, 0), (U_E, V_P, 0), (U_E, V_S, 0), (U_W, V_S, 0)], sol, 238); c.poly([(U_G + 1.8, V_N, 0), (U_W, V_N, 0), (U_W, V_S, 0), (U_G + 1.8, V_S, 0)], sol, 238)
    for _ in range(70):                                                   # cailloux / traces de pas
        if rnd.random() < 0.5: u = rnd.uniform(U_W + .15, U_E - .15); v = rnd.uniform(V_P + .5, V_S - .1)
        else: u = rnd.uniform(U_G + 1.9, U_E); v = rnd.uniform(V_N + .1, V_S - .1)
        g = rnd.randint(-22, 14); c.dot((u, v, 0.0), 0.5, (150 + g, 134 + g, 108 + g), 200)
    # rampe beton devant le pignon (monte de 0,25 m)
    c.poly([(U_G, V_N, 0.25), (U_G + 1.8, V_N, 0.0), (U_G + 1.8, V_S, 0.0), (U_G, V_S, 0.25)], (170, 168, 160), 255)
    c.poly([(U_G, V_S, 0.25), (U_G + 1.8, V_S, 0.0), (U_G + 1.8, V_S, 0.0), (U_G, V_S, 0.0)], (130, 128, 122), 255)
    for k in range(1, 6): t = k / 6; c.line([(U_G + 1.8 * t, V_N + .05, 0.25 * (1 - t) + .01), (U_G + 1.8 * t, V_S - .05, 0.25 * (1 - t) + .01)], (118, 116, 110), 0.9)
    # trappe : cadre beton + rideau a lanieres PVC sombres dans le pignon (face +u), z 0.25..2.0
    z0, z1, v0, v1 = 0.25, 2.65, 41.0, 42.5
    c.poly([(U_G + .02, v0 - .14, 0.0), (U_G + .02, v1 + .14, 0.0), (U_G + .02, v1 + .14, z1 + .14), (U_G + .02, v0 - .14, z1 + .14)], (186, 184, 176))
    c.poly([(U_G + .04, v0, z0), (U_G + .04, v1, z0), (U_G + .04, v1, z1), (U_G + .04, v0, z1)], (26, 28, 30))
    n = 9
    for k in range(n): vv = v0 + (v1 - v0) * (k + .5) / n; c.line([(U_G + .06, vv, z0 + .04), (U_G + .06, vv, z1 - .02)], (70 + 14 * (k % 2), 82 + 14 * (k % 2), 78 + 12 * (k % 2)), 0.9, 150)
    c.line([(U_G + .06, v0, z1 - .05), (U_G + .06, v1, z1 - .05)], (210, 168, 40), 1.2)
    c.poly([(U_G + .04, v0 - .1, z1 + .16), (U_G + .04, v1 + .1, z1 + .16), (U_G + .04, v1 + .1, z1 + .62), (U_G + .04, v0 - .1, z1 + .62)], (36, 92, 158))                       # panneau bleu au-dessus de la trappe
    c.line([(U_G + .06, v0 + .2, z1 + .4), (U_G + .06, v1 - .2, z1 + .4)], (240, 244, 248), 1.4); c.line([(U_G + .06, v1 - .5, z1 + .52), (U_G + .06, v1 - .2, z1 + .4), (U_G + .06, v1 - .5, z1 + .28)], (240, 244, 248), 1.3)
    # clotures du fond (vues par l'arriere)
    _cloture(c, (U_W, V_P + 1.4), (U_W, V_N)); _cloture(c, (U_G + 1.9, V_N), (U_W, V_N))
    # portail metal (verts) : poteaux de part et d'autre + battant ouvert contre la cloture est
    for uu in (U_W, U_E): c.prism(uu - 0.09, uu + 0.09, 26.0 - .09, 26.0 + .09, 0.0, 1.55, (86, 92, 88), k=(1.15, .85, .62))
    out, pos = c.result(); layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); layer.paste(out, pos)
    im.alpha_composite(layer); return im


def devant(im, cam):
    """Clotures de devant (est u=59.2 et sud v=42.6) + battant du portail ouvert, APRES les porcs."""
    im = im.convert('RGBA'); box = box_world(cam, [(U_G - 0.2, V_P - 0.2, 0), (U_E + 0.3, V_S + 0.3, 1.8)], 8); c = Canvas(cam, box)
    _cloture(c, (U_E, V_P + 1.4), (U_E, V_S)); _cloture(c, (U_G + 0.1, V_S), (U_E, V_S))
    ga = (150, 160, 154); u = U_E - 0.12
    for z in (0.35, 0.8, 1.25): c.line([(u, 26.1, z), (u, 27.7, z)], ga, 1.6)
    c.line([(u, 26.1, 0.35), (u, 27.7, 1.25)], (130, 140, 134), 1.2); c.line([(u, 26.1, 0.1), (u, 26.1, 1.4)], ga, 1.6); c.line([(u, 27.7, 0.1), (u, 27.7, 1.4)], ga, 1.6)
    out, pos = c.result(); layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); layer.paste(out, pos); im.alpha_composite(layer); return im
