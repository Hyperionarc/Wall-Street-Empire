#!/usr/bin/env python3
"""Champs v6 : tuiles de culture d'une case (16 m), raccordables dans les deux sens (l'ombre et la lumière des cases voisines sont calculées avec de vraies copies invisibles), une par stade ; corps de ferme, chai, séchoir (1 case) ; bergerie 2×2 ; ferme d'algues 3×3.
  python3 tools/factory_ai/blender_champs_v6.py --id ble_vert,vigne_ete --samples 32 --out DOSSIER   -> ch_<id>.png + .json (tuiles : ancre = centre de la case) ou u5_<id>.png (lots)"""
import math, os, sys, argparse, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_vegetation_v6 as VG
import blender_bat_lib as L
import blender_iso_commun as C
from mathutils import Vector as V
CASE = U.CASE; H8 = CASE / 2; S = U.S
sol = U.sol_plat


def mm(n, c, r=.9): return S(n, c, r, bevel=0)


def palette():
    P = {'terre': U.mat_sol('ch_terre', (.175, .092, .038), .25, 1.0), 'terre_h': U.mat_sol('ch_terreh', (.13, .067, .028), .25, 1.0), 'terre_s': U.mat_sol('ch_terres', (.235, .150, .078), .3, 1.0), 'herbe': C.mat_gazon('ch_herbe', (.115, .175, .045), (.165, .235, .065)), 'paille_sol': U.mat_sol('ch_ps', (.36, .27, .135), .3, 1.0)}
    T = {'lev': ((.10, .22, .035), (.17, .33, .055), (.24, .42, .08)), 'ble_v': ((.055, .13, .025), (.105, .23, .045), (.19, .34, .075)), 'ble_d': ((.60, .385, .10), (.87, .59, .175), (.90, .68, .27)), 'paille': ((.36, .26, .12), (.50, .38, .19), (.60, .48, .26)),
         'colza_v': ((.05, .125, .03), (.09, .20, .05), (.15, .29, .075)), 'colza_f': ((.09, .19, .03), (.62, .50, .02), (.80, .66, .03)), 'colza_s': ((.36, .27, .115), (.55, .43, .20), (.68, .55, .29)), 'mais_v': ((.045, .115, .02), (.085, .20, .035), (.16, .31, .06)), 'mais_s': ((.26, .175, .07), (.42, .30, .13), (.56, .43, .21)),
         'coton_v': ((.05, .12, .03), (.09, .19, .045), (.15, .27, .07)), 'coton_o': ((.12, .115, .05), (.20, .17, .08), (.28, .23, .11)), 'canne': ((.06, .135, .03), (.12, .25, .045), (.22, .37, .08)), 'vigne': ((.05, .125, .025), (.09, .21, .035), (.17, .32, .055)), 'vigne_a': ((.30, .07, .02), (.52, .22, .03), (.62, .40, .06)), 'trefle': ((.075, .15, .035), (.12, .22, .05), (.18, .29, .075))}
    LUM = {'lev': 1.5, 'ble_v': 1.75, 'ble_d': 1.0, 'colza_v': 1.7, 'colza_f': .82, 'colza_s': 1.35, 'mais_v': 1.8, 'mais_s': 1.35, 'coton_v': 1.6, 'coton_o': 1.35, 'canne': 1.5, 'vigne': 1.6, 'vigne_a': 1.2}
    for k, c in T.items(): P[k] = [mm('ch_%s%d' % (k, i), tuple(min(.9, v * LUM.get(k, 1)) for v in q)) for i, q in enumerate(c)]
    P['tige'] = mm('ch_tige', (.16, .20, .06)); P['bois'] = mm('ch_bois', (.115, .080, .055)); P['pieu'] = mm('ch_pieu', (.30, .25, .19)); P['fil'] = mm('ch_fil', (.35, .36, .37), .5); P['coton'] = mm('ch_coton', (.95, .94, .90)); P['raisin'] = mm('ch_raisin', (.13, .035, .15), .45); P['epi'] = mm('ch_epi', (.62, .40, .06)); P['fleche'] = mm('ch_fleche', (.44, .33, .15)); return P


def brin(B, m, x, y, z0, h, l, a, pen, k=0.0):
    """Feuille ou touffe étroite : ruban de deux quadrilatères, base en (x, y, z0), hauteur h, largeur l, direction a, déport pen (retombée k)."""
    d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * l / 2; p0 = V((x, y, z0)); p1 = p0 + d * pen * .42 + V((0, 0, h * .66)); p2 = p0 + d * pen + V((0, 0, h * (1 - k))); n = (d * .35 + V((0, 0, 1))).normalized()
    B.qo(m, [p0 - w * .6, p0 + w * .6, p1 + w, p1 - w], n); B.qo(m, [p1 - w, p1 + w, p2 + w * .25, p2 - w * .25], n)


def rangs(pas, dx, r, jx=.4, jy=.1):
    n = round(CASE / pas); m = round(CASE / dx)
    for j in range(n):
        for i in range(m): yield -H8 + (i + .5) * dx + r.uniform(-jx, jx) * dx, -H8 + (j + .5) * pas + r.uniform(-jy, jy) * pas, i, j


def terre(B, m): sol(B.sol, m, -H8 - .12, H8 + .12, -H8 - .12, H8 + .12, 0.0)   # sol à part : débord de recouvrement, jamais recopié (deux faces confondues sortent noires)


def cereale(teinte, h, sol_='terre', epi=None, dens=5, haut=None, lar=.10):
    def f(B, P, r):
        terre(B, P[sol_]); T = P[teinte]
        for x, y, i, j in rangs(.5, .27, r, .5, .3):
            if min(abs(abs(y) - 4 - .9), abs(abs(y) - 4 + .9)) < .2: continue   # passages de roues tous les 8 m
            hh = h * r.uniform(.84, 1.08) * (1 + .05 * math.sin(x * .7854) * math.cos(y * .7854))
            for _ in range(dens): t = r.random(); brin(B, T[0 if t < .22 else 1 if t < .72 else 2], x + r.uniform(-.13, .13), y + r.uniform(-.2, .2), 0, hh * r.uniform(.8, 1.05), lar * r.uniform(.8, 1.4), r.uniform(0, 6.28), .16 * h, .04)
            if haut: q = P[haut]; [B.qo(q[r.choice((1, 2, 2))], [V((x + u + dx * .10, y + v + dy * .10, hh * r.uniform(.96, 1.06))) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (r.uniform(-.3, .3), r.uniform(-.3, .3), 1)) for u, v in ((r.uniform(-.14, .14), r.uniform(-.22, .22)) for _ in range(3))]
    return f


def pousses(pas, dx, h, n=3):
    def f(B, P, r):
        terre(B, P['terre'])
        for x, y, i, j in rangs(pas, dx, r, .35, .07):
            for _ in range(n): brin(B, P['lev'][r.choice((0, 1, 1, 2))], x, y, 0, h * r.uniform(.7, 1.15), h * .24, r.uniform(0, 6.28), h * .55, .25)
    return f


def mais(sec):
    def f(B, P, r):
        terre(B, P['terre']); T = P['mais_s' if sec else 'mais_v']; tg = P['paille'][0] if sec else P['tige']
        for x, y, i, j in rangs(.8, .36, r, .25, .06):
            h = 2.35 * r.uniform(.88, 1.08); a0 = r.uniform(0, 3.14); B.barre(tg, (x, y, 0), (x, y, h), .055)
            for k in range(7): brin(B, T[0 if k < 2 else 1 if k < 5 else 2], x, y, h * (.16 + .115 * k), h * .20, .13, a0 + 3.14 * k + r.uniform(-.5, .5), r.uniform(.42, .62), .75 if not sec else 1.3)
            for k in range(3): brin(B, P['fleche'], x, y, h * .97, .34, .05, a0 + 2.1 * k, .13, .0)
            if k % 1 == 0 and r.random() < .6: B.barre(P['epi'] if sec else T[2], (x + .05, y - .05, h * .42), (x + .12, y - .13, h * .56), .09)
    return f


def coton(ouvert):
    def f(B, P, r):
        terre(B, P['terre_s']); T = P['coton_o' if ouvert else 'coton_v']
        for x, y, i, j in rangs(1.0, .5, r, .25, .05):
            VG.feuillage(B, T, (x, y, .50), (.36, .38, .44), 20 if not ouvert else 15, .13, r, .45); B.barre(P['bois'], (x, y, 0), (x, y, .75), .035)
            for _ in range(9 if ouvert else 0): a = r.uniform(0, 6.28); z = r.uniform(.45, 1.02); q = .38 * math.sqrt(max(.1, 1 - ((z - .5) / .56) ** 2)); B.sphere(P['coton'], x + q * math.cos(a), y + q * math.sin(a), z, r.uniform(.115, .165), 6)
    return f


def canne(B, P, r):
    terre(B, P['terre']); T = P['canne']
    for x, y, i, j in rangs(1.0, .42, r, .35, .10):
        h = 2.9 * r.uniform(.85, 1.1)
        for _ in range(2): a = r.uniform(0, 6.28); B.barre(P['tige'], (x, y, 0), (x + .16 * math.cos(a), y + .16 * math.sin(a), h * .72), .06)
        for k in range(9): brin(B, T[0 if k < 3 else 1 if k < 6 else 2], x, y, h * (.22 + .065 * k), h * .30, .10, r.uniform(0, 6.28), r.uniform(.5, .85), .55)


def vigne(etat):
    def f(B, P, r):
        terre(B, P['terre_s']); m = P['trefle']
        for j in range(8):
            y = -H8 + 1 + 2 * j; [sol(B, P['herbe'], -H8, H8, a, b, .012) for a, b in ([(y + .52, y + 1.48)] if j < 7 else [(y + .52, H8), (-H8, -H8 + .48)])]
            for i in range(4): B.barre(P['pieu'], (-H8 + 2 + 4 * i, y, 0), (-H8 + 2 + 4 * i, y, 1.75), .09)
            for z in (.7, 1.15, 1.6): B.barre(P['fil'], (-H8, y, z), (H8, y, z), .018)
            for i in range(14):
                x = -H8 + (i + .5) * CASE / 14; B.barre(P['bois'], (x, y, 0), (x + r.uniform(-.06, .06), y, .68), .11); B.barre(P['bois'], (x - .55, y, .72), (x + .55, y, .72), .055)
                for k in range(5 if etat == 'hiver' else 0): u = x + r.uniform(-.5, .5); B.barre(P['bois'], (u, y, .72), (u + r.uniform(-.1, .1), y + r.uniform(-.05, .05), r.uniform(1.15, 1.6)), .028)
                if etat != 'hiver':
                    for u in (-.38, 0, .38): VG.feuillage(B, P['vigne_a' if etat == 'automne' else 'vigne'], (x + u, y, 1.28), (.36, .30, .62), 30 if etat != 'automne' else 20, .15, r, .35, .3)
                    if etat == 'mur':
                        for _ in range(5): u = x + r.uniform(-.55, .55); zz = r.uniform(.88, 1.35); [B.sphere(P['raisin'], u + r.uniform(-.05, .05), y - .40, zz - .10 * q, .125 - .025 * q, 6) for q in range(3)]
                        VG.feuillage(B, P['vigne_a'], (x + r.uniform(-.4, .4), y - .05, 1.55), (.40, .30, .35), 5, .15, r, .35, .3)
    return f


def hevea(B, P, r):
    terre(B, P['herbe']); T = VG.teintes(); fut = mm('ch_fut', (.30, .27, .22)); lat = mm('ch_latex', (.80, .78, .70)); cp = mm('ch_coupe', (.10, .05, .04)); M = L.materiaux_communs()
    for i in range(3):
        for j in range(3): x, y = -H8 + (i + .5) * CASE / 3 + r.uniform(-.2, .2), -H8 + (j + .5) * CASE / 3; VG.feuillu(B, M, T, x, y, r.uniform(7.0, 8.0), 1.6, r, 'hetre', .6); B.cyl(cp, x, y - .33, .95, 1.12, .12, 8); B.cyl(lat, x, y - .33, 1.12, 1.13, .10, 8); B.barre(lat, (x - .2, y - .26, 1.75), (x + .12, y - .29, 1.25), .04)


def labour(B, P, r):
    n = 20; w = CASE / n
    for j in range(n):
        y0 = -H8 + j * w; k = 32; c = [(-H8 + CASE * i / k, .26 + .07 * math.sin(i * 1.963 + j * 2.4)) for i in range(k + 1)]
        for (xa, za), (xb, zb) in zip(c, c[1:]): B.qo(P['terre_h'], [(xa, y0, 0), (xb, y0, 0), (xb, y0 + w * .58, zb), (xa, y0 + w * .58, za)], (0, -.5, 1)); B.qo(P['terre'], [(xa, y0 + w * .58, za), (xb, y0 + w * .58, zb), (xb, y0 + w, 0), (xa, y0 + w, 0)], (0, .7, 1))
        for _ in range(26): x = r.uniform(-H8, H8); s = r.uniform(.07, .16); B.sphere(P[r.choice(('terre', 'terre_h'))], x, y0 + r.uniform(.2, .8) * w, .17, s, 5, 1.2, 1, .8, False)


def semis(B, P, r):
    terre(B, P['terre']); n = 32; w = CASE / n
    for j in range(n):
        y = -H8 + (j + .5) * w; B.qo(P['terre_s'], [(-H8, y - .11, .004), (H8, y - .11, .004), (H8, y, .07), (-H8, y, .07)], (0, -.5, 1)); B.qo(P['terre_h'], [(-H8, y, .07), (H8, y, .07), (H8, y + .11, .004), (-H8, y + .11, .004)], (0, .5, 1))
    for _ in range(500): B.sphere(P['terre_s'], r.uniform(-H8, H8), r.uniform(-H8, H8), .04, r.uniform(.04, .09), 5, smooth=False)


def chaume(gros):
    def f(B, P, r):
        terre(B, P['paille_sol' if not gros else 'terre_s'])
        for x, y, i, j in rangs(.5 if not gros else .8, .2 if not gros else .34, r, .3, .08):
            for _ in range(3 if not gros else 2): brin(B, P['paille'][r.choice((0, 1, 1, 2))], x + r.uniform(-.05, .05), y, 0, (.24 if not gros else .38) * r.uniform(.7, 1.2), .05 if not gros else .09, r.uniform(0, 6.28), .05)
        for _ in range(1100 if not gros else 700): a = r.uniform(0, 3.14); x, y, l = r.uniform(-H8 + .3, H8 - .3), r.uniform(-H8 + .3, H8 - .3), r.uniform(.12, .3); B.barre(P['paille'][r.choice((1, 2))], (x, y, .03), (x + l * math.cos(a), y + l * math.sin(a), .05), .035)
    return f


def prairie(B, P, r):
    terre(B, P['herbe'])
    for _ in range(5200): brin(B, P['trefle'][r.choice((0, 1, 1, 2))], r.uniform(-H8, H8), r.uniform(-H8, H8), 0, r.uniform(.14, .34), .09, r.uniform(0, 6.28), .12, .1)
    fl = [mm('ch_fl%d' % i, c) for i, c in enumerate(((.80, .80, .74), (.74, .60, .10), (.45, .16, .34)))]
    for _ in range(90): B.sphere(r.choice(fl[:1] * 3 + fl), r.uniform(-H8, H8), r.uniform(-H8, H8), .3, .06, 5)


TUILES = {'labour': labour, 'semis': semis, 'chaume': chaume(False), 'chaume_g': chaume(True), 'prairie': prairie, 'leve': pousses(.5, .30, .17, 2), 'leve_r': pousses(.8, .36, .42, 4), 'ble_vert': cereale('ble_v', .80), 'ble_mur': cereale('ble_d', .92), 'colza_vert': cereale('colza_v', .75, lar=.2), 'colza_fleur': cereale('colza_v', 1.0, haut='colza_f', lar=.16), 'colza_sec': cereale('colza_s', 1.0),
          'mais_vert': mais(False), 'mais_sec': mais(True), 'coton_vert': coton(False), 'coton_mur': coton(True), 'canne': canne, 'vigne_hiver': vigne('hiver'), 'vigne_ete': vigne('ete'), 'vigne_mur': vigne('mur'), 'vigne_aut': vigne('automne'), 'hevea': hevea}


# ------------------------------------------------------------------------------------------------ bâtiments de ferme
def cour(B, M, a, b, herbe=None):
    g = herbe or M.herbe6; sol(B, g, -a, a, -b, b, 0.0)


def botte(B, m, x, y, z=0, r_=.75, axe=0): U.cylh(B, m, (x - .6 * (1 - axe), y - .6 * axe, z + r_), (x + .6 * (1 - axe), y + .6 * axe, z + r_), r_, 18)


def murets(M):
    M.moellon = L.mat_pierre2('moellon6', (.56, .49, .38), (.45, .39, .30), (.40, .36, .29), .28, .55, .035, salete=.35, variation=.25); M.tuile6 = L.mat_tuiles('tuile6', (.46, .20, .11), (.34, .14, .08), (.12, .06, .04), .34, .24); M.tuile6y = L.mat_tuiles('tuile6y', (.46, .20, .11), (.34, .14, .08), (.12, .06, .04), .34, .24, True); M.bardage = L.mat_lames('bard6', (.30, .20, .125), (.22, .145, .09), .2); M.grav6 = U.mat_sol('grav6', (.43, .385, .31), .35, 1.0); M.paille6 = mm('paille6', (.62, .47, .22)); M.volet = mm('volet6', (.24, .34, .38), .6); M.vantail = mm('vantail6', (.36, .24, .145), .75); return M


def baies(B, M, F, W, zs, n, rng, l=.9, h=1.2):
    for z in zs:
        for i in range(n): u = W * (i + .5) / n; U.boite_f(B, M.pierre5, F, u - l / 2 - .14, u + l / 2 + .14, z - .16, z + h + .2, -.02, .05); U.boite_f(B, M.verre, F, u - l / 2, u + l / 2, z, z + h, -.05, .02); U.boite_f(B, M.volet, F, u - l / 2 - .5, u - l / 2 - .08, z, z + h, -.09, .0); U.boite_f(B, M.volet, F, u + l / 2 + .08, u + l / 2 + .5, z, z + h, -.09, .0)


def portail(B, M, F, u, l, h): U.boite_f(B, M.pierre5, F, u - l / 2 - .22, u + l / 2 + .22, 0, h + .3, -.02, .05); [U.boite_f(B, M.vantail, F, u + s * l / 4 - l / 4 + .03, u + s * l / 4 + l / 4 - .03, .05, h, -.085, .02) for s in (-1, 1)]; [U.boite_f(B, M.volet, F, u + s * l / 4 - l / 4 + .12, u + s * l / 4 + l / 4 - .12, z, z + .14, -.125, -.075) for s in (-1, 1) for z in (.5, h - .6)]


def corps(B, M, rng):   # corps de ferme d'Europe : grange de moellons à toit de tuiles, logis attenant, deux silos à grain, cour gravillonnée
    murets(M); cour(B, M, 8, 8); U.bande(B, M.grav6, -7.4, 7.4, -7.4, 2.4); x0, x1, y0, y1, h = -6.8, 2.2, .6, 6.8, 4.4
    U.murs(B, M, M.moellon, x0, x1, y0, y1, h); U.pignon(B, M, M.moellon, x0, x1, y0, y1, h, 3.0, 'x', M.tuile6, faitage=False); B.cub(M.tuile6, x0 - .3, x1 + .3, 3.55, 3.85, h + 2.95, h + 3.2)
    F = U.FY(y0, x0); portail(B, M, F, 4.6, 3.2, 3.3); baies(B, M, F, 2.4, (1.1,), 1, rng, .8, 1.1); G = U.FX(x1, y0); baies(B, M, G, 6.2, (1.2,), 2, rng); U.boite_f(B, M.bardage, G, 2.5, 3.7, 4.5, 5.9, -.02, .06); U.boite_f(B, M.bardage, F, 7.0, 8.1, .05, 2.1, -.02, .08)
    U.silo(B, M, 5.0, 4.9, 6.6, 1.5, ech=True); U.silo(B, M, 5.2, 1.4, 5.4, 1.25, ech=False)
    for k in range(5): botte(B, M.paille6, -6.4 + (k % 3) * 1.35 + (.67 if k > 2 else 0), -1.4, 1.35 if k > 2 else 0)
    U.arbre(B, M, 6.6, -5.9, 4.4, 1.3, rng); [U.buisson(B, M, x, -6.9, .5, rng) for x in (-6.6, -5.4, 3.4, 4.6)]


def chai(B, M, rng):   # domaine viticole : chai de pierre à tuiles, porche voûté, cuverie inox sous auvent, fûts
    murets(M); cour(B, M, 8, 8); U.bande(B, M.grav6, -7.4, 7.4, -7.4, 1.4); x0, x1, y0, y1, h = -6.8, 3.4, .4, 6.8, 4.8
    U.murs(B, M, M.pierre5, x0, x1, y0, y1, h); U.pignon(B, M, M.pierre5, x0, x1, y0, y1, h, 2.5, 'x', M.tuile6, faitage=False); B.cub(M.tuile6, x0 - .3, x1 + .3, 3.45, 3.75, h + 2.45, h + 2.7); F = U.FY(y0, x0); portail(B, M, F, 5.1, 2.6, 3.0); baies(B, M, F, 3.6, (1.2,), 1, rng); G = U.FX(x1, y0); baies(B, M, G, 6.4, (1.3,), 2, rng)
    U.boite_f(B, M.pierre5, F, 7.0, 7.4, 1.0, 2.5, -.02, .05); baies(B, M, U.FY(y0, x0 + 6.7), 3.5, (1.2,), 1, rng)
    for x, y in ((5.4, 5.6), (5.4, 3.3), (5.4, 1.0)): B.lathe(M.galva, x, y, [(.2, .5), (.95, .8), (.95, 3.4), (.3, 3.9), (.25, 4.1)], 24, closed=False); [B.barre(M.acier, (x + a, y + b, 0), (x + a, y + b, .9), .1) for a in (-.6, .6) for b in (-.6, .6)]
    for k in range(7): U.cylh(B, M.bois5, (-6.2 + (k % 4) * .95 + (.47 if k > 3 else 0), -1.3, .45 + (.75 if k > 3 else 0)), (-6.2 + (k % 4) * .95 + (.47 if k > 3 else 0), -.3, .45 + (.75 if k > 3 else 0)), .4, 16)
    U.arbre(B, M, 6.4, -5.6, 4.6, 1.3, rng); [U.buisson(B, M, x, -6.9, .5, rng) for x in (-6.6, -5.4, 2.4, 3.6)]


def hangar(B, M, rng):   # annexe : hangar agricole ouvert (poteaux de bois, toit de tôle), balles rondes à l'abri, remorque de paille, cuve à eau
    murets(M); cour(B, M, 8, 8); U.bande(B, M.grav6, -7.4, 7.4, -7.4, 6.9); x0, x1, y0, y1, h = -6.8, 5.6, .2, 6.6, 4.3
    U.murs(B, M, M.bardage, x0, x1, y1 - .2, y1, h); [B.barre(M.bois5, (x, y, 0), (x, y, h), .24) for x in (-6.6, -2.6, 1.4, 5.4) for y in (.4,)]; B.barre(M.bois5, (x0, .4, h - .1), (x1, .4, h - .1), .22); B.cub(M.bardage, x1 - .2, x1 - .01, 3.2, y1 - .21, 0, h - .02); B.cub(M.bardage, x0 + .01, x0 + .2, .2, y1 - .21, 0, h - .02)
    U.pignon(B, M, M.bardage, x0, x1, y0, y1, h, 1.7, 'x')
    for c in range(2):
        for k in range(6 - c): botte(B, M.paille6, -5.7 + k * 1.4 + .7 * c, 2.6, 1.32 * c)
    B.cub(M.bois5, -5.6, -1.4, -4.6, -2.7, .75, .95); [B.barre(M.bois5, (x, y, .95), (x, y, 1.9), .1) for x in (-5.5, -1.5) for y in (-4.5, -2.8)]; [U.cylh(B, M.noir, (x, y - .12, .42), (x, y + .12, .42), .42, 16) for x in (-4.6, -2.4) for y in (-4.65, -2.65)]; B.barre(M.acier, (-1.4, -3.65, .8), (.1, -3.65, .5), .12)
    [B.cub(M.paille6, -5.4 + i * 1.3, -4.2 + i * 1.3, -4.4, -2.9, .96 + .62 * j, 1.55 + .62 * j) for i in range(3) for j in range(2)]
    U.cuve(B, M, 4.6, -3.6, 2.2, 1.0, M.galva, False); [U.buisson(B, M, x, -6.9, .5, rng) for x in (-6.4, 6.2)]


def sechoir(B, M, rng):   # séchoir à latex : bâtiment de bois ajouré, toit de tôle, cuves de coagulation, feuilles qui sèchent
    murets(M); cour(B, M, 8, 8); U.bande(B, M.grav6, -7.4, 7.4, -7.4, 1.2); x0, x1, y0, y1, h = -6.8, 4.2, .4, 6.6, 4.2; U.murs(B, M, M.bardage, x0, x1, y0, y1, h, M.beton, .7); U.pignon(B, M, M.bardage, x0, x1, y0, y1, h, 1.9, 'x'); F = U.FY(y0, x0); portail(B, M, F, 5.5, 2.6, 3.0)
    for u in (1.6, 3.2, 8.0, 9.6): [U.boite_f(B, M.noir, F, u - .55, u + .55, z, z + .16, -.02, .05) for z in (1.5, 1.85, 2.2, 2.55, 2.9)]
    for x in (5.6, 7.0): U.cuve(B, M, x if x < 6 else 6.4, 5.2 if x < 6 else 2.2, 2.4, 1.0, M.galva, False)
    lx = mm('latex6', (.74, .68, .52))
    for i in range(3): y = -1.6 - 1.7 * i; [B.barre(M.bois5, (x, y, 0), (x, y, 1.8), .1) for x in (-6, -3.4, -.8)]; B.barre(M.bois5, (-6, y, 1.75), (-.8, y, 1.75), .08); [B.cub(lx, -5.8 + k * .62, -5.3 + k * .62, y - .03, y + .03, .55, 1.74) for k in range(8)]
    U.arbre(B, M, 6.4, -5.6, 4.6, 1.3, rng)


def lice(B, m, pts, h=1.15, pas=2.0):   # clôture de bois à trois lisses
    for p, q in zip(pts, pts[1:]):
        a, b = V((*p, 0)), V((*q, 0)); n = max(1, round((b - a).length / pas))
        for i in range(n): c = a + (b - a) * i / n; B.barre(m, c, c + V((0, 0, h)), .13)
        for z in (.4, .75, 1.08): B.barre(m, a + V((0, 0, z)), b + V((0, 0, z)), .075)


def bergerie(B, M, rng):   # bergerie 2×2 : longue bergerie de bois sur soubassement de pierre, abri de tonte, pré clos, abreuvoir, râteliers
    murets(M); cour(B, M, 16, 16); U.bande(B, M.grav6, -14.6, 14.6, 4.7, 7.2); U.bande(B, M.grav6, -1.0, 14.6, -2.6, 4.7); x0, x1, y0, y1, h = -13.6, 9.2, 7.2, 14.8, 4.0
    U.murs(B, M, M.bardage, x0, x1, y0, y1, h, M.moellon, 1.3); U.pignon(B, M, M.bardage, x0, x1, y0, y1, h, 2.8, 'x', M.tuile6, faitage=False); B.cub(M.tuile6, x0 - .3, x1 + .3, 10.85, 11.15, h + 2.75, h + 3.0); F = U.FY(y0, x0); [portail(B, M, F, u, 2.8, 3.0) for u in (3.4, 11.4, 19.4)]
    for u in (7.4, 15.4): [U.boite_f(B, M.noir, F, u - 1.6, u + 1.6, z, z + .14, -.02, .05) for z in (2.1, 2.45, 2.8, 3.15)]
    U.murs(B, M, M.moellon, 6.4, 13.4, -1.6, 3.2, 3.2); U.pignon(B, M, M.moellon, 6.4, 13.4, -1.6, 3.2, 3.2, 1.7, 'x', M.tuile6, faitage=False); B.cub(M.tuile6, 6.1, 13.7, .65, .95, 4.85, 5.1); portail(B, M, U.FY(-1.6, 6.4), 2.2, 2.0, 2.5); baies(B, M, U.FY(-1.6, 9.9), 3.3, (1.0,), 1, rng); baies(B, M, U.FX(13.4, -1.6), 4.8, (1.0,), 1, rng)
    U.silo(B, M, 12.4, 11.4, 6.4, 1.5); lice(B, M.bois5, ((-14.6, 4.6), (-1.2, 4.6), (-1.2, -2.8), (14.6, -2.8), (14.6, -14.6), (-14.6, -14.6), (-14.6, 4.6)))
    for k in range(9): botte(B, M.paille6, 1.0 + (k % 5) * 1.4 + (.7 if k > 4 else 0) - (0 if k < 5 else 0), 3.3, 1.35 if k > 4 else 0)
    B.cub(M.beton, -13.6, -13.0, -4, 0, 0, .6, 'z'); B.cub(U.S('eau6', (.05, .12, .15), .08, bevel=0), -13.52, -13.08, -3.9, -.1, .6, .612, 'z')
    for x, y in ((-6.0, -9.5), (5.5, -9.0)): [B.barre(M.bois5, (x + u, y + w, 0), (x + u, y + w, 1.2), .1) for u in (-1.4, 1.4) for w in (-.5, .5)]; B.cub(M.paille6, x - 1.3, x + 1.3, y - .4, y + .4, .55, 1.15); [B.barre(M.bois5, (x - 1.4, y + w, z), (x + 1.4, y + w, z), .07) for w in (-.5, .5) for z in (.5, 1.18)]


def algues(B, M, rng):   # ferme d'algues 3×3 : quatre bassins à roue, serre de photobioréacteurs, récolte et séchage, silos inox
    M = murets(M); U.terrain(B, M, 24, 24, M.beton); U.entree(B, M, 24, 24, 6, 13); ea = S('algue6', (.030, .165, .045), .12, bevel=0); eb = S('algue6b', (.05, .24, .06), .12, bevel=0); tv = S('algue6t', (.05, .34, .08), .16, bevel=0)
    for j, m in enumerate((ea, eb, ea)):   # bassins en hippodrome, cloison médiane, roue à aubes
        y0 = -21.0 + j * 7.4; y1 = y0 + 6.2; x0, x1 = -21.5, 2.0; yc = (y0 + y1) / 2; R = 3.1; pts = [(x0 + R + (R) * math.cos(a), yc + R * math.sin(a)) for a in [math.pi / 2 + math.pi * k / 14 for k in range(15)]] + [(x1 - R + R * math.cos(a), yc + R * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 14 for k in range(15)]]
        B.ngon(m, [(x, y, .62) for x, y in pts])
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]): B.barre(M.beton_c, (xa, ya, .45), (xb, yb, .45), .42); B.barre(M.beton_c, (xa, ya, .16), (xb, yb, .16), .42)
        B.cub(M.beton_c, x0 + R, x1 - R, yc - .12, yc + .12, .1, .9, 'z'); xr = -4.0
        for k in range(8): a = 6.283 * k / 8; B.qo(M.galva, [(xr, yc - 2.7, .95), (xr, yc - .3, .95), (xr + .85 * math.cos(a), yc - .3, .95 + .85 * math.sin(a)), (xr + .85 * math.cos(a), yc - 2.7, .95 + .85 * math.sin(a))], (-math.sin(a), 0, math.cos(a)))
        B.cub(M.t_anth, xr - .6, xr + .6, yc - .25, yc + .45, .9, 1.7)
    for i in range(6):   # photobioréacteurs : murs de tubes verts
        x = 6.2 + i * 2.6
        for z in [.6 + .34 * k for k in range(8)]: U.cylh(B, tv, (x, -20.6, z), (x, -7.2, z), .125, 8)
        for y in (-20.6, -16.1, -11.7, -7.2): B.barre(M.galva, (x, y, 0), (x, y, 3.3), .12)
    x0, x1, y0, y1, h = -21.5, 3.0, 4.6, 21.0, 6.4; U.murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, .8); U.pignon(B, M, M.t_clair, x0, x1, y0, y1, h, 2.6, 'x', None, 6); F = U.FY(y0, x0); U.vitrage_atelier(B, M, F, 2, 11, 1.4, 4.4, rng); [U.rideau(B, M, F, a, a + 4, 4.4) for a in (13, 18.6)]; U.vitrage_atelier(B, M, U.FX(x1, y0), 2, 9, 1.4, 4.2, rng); U.porte(B, M, U.FX(x1, y0), 12.5)
    for i, (x, y) in enumerate(((8.0, 18.4), (12.6, 18.4), (17.2, 18.4))): B.lathe(M.galva, x, y, [(.3, .9), (1.8, 1.7), (1.8, 7.4), (.4, 8.4), (.3, 8.8)], 28, closed=False); [B.barre(M.acier, (x + a, y + b, 0), (x + a, y + b, 1.9), .16) for a in (-1.1, 1.1) for b in (-1.1, 1.1)]
    U.conduite(B, M.galva, [(3.0, 15.6, 3.2), (19.6, 15.6, 3.2), (19.6, -7.0, 3.2)], .16); [B.barre(M.acier, (x, 15.6, 0), (x, 15.6, 3.1), .14) for x in (6, 10.4, 14.8, 19.6)]; [B.barre(M.acier, (19.6, y, 0), (19.6, y, 3.1), .14) for y in (9, 2.4, -4)]
    U.camion(B, M, 9.6, 6.0, 3); U.places(B, M, rng, 11.8, 7.2, 2, r=1, remplis=.9)
    U.massif(B, M, rng, -21, 3, 1.6, 2.9, 0); U.massif(B, M, rng, 21.0, 22.4, 2, 16, 4)


LOTS = {'hangar': (1, 1, hangar, 560), 'corps': (1, 1, corps, 560), 'chai': (1, 1, chai, 560), 'sechoir': (1, 1, sechoir, 560), 'bergerie': (2, 2, bergerie, 430), 'algues': (3, 3, algues, 350)}


HAUTES = ('ble_vert', 'ble_mur', 'colza_vert', 'colza_fleur', 'colza_sec', 'mais_vert', 'mais_sec', 'canne', 'coton_mur', 'vigne_ete', 'vigne_mur', 'vigne_aut')   # + variante « _b » : case en lisière avant, flancs au soleil


def rendre_tuile(i, ppc, sm, out):
    bord = i.endswith('_b'); nom, i = i, i[:-2] if bord else i
    cam = C.camera_case(CASE, (1, 1), ppc, 10.0 if i == 'hevea' else 4.2, marge_px=int(.06 * ppc)); sc, co = L.preparer(cam, sm, 5.0, 0.05); ok, mes = C.verifier_camera(sc, co, cam, CASE, (1, 1), ppc)
    if not ok: raise RuntimeError(str(mes))
    B = U.Bt(i); B.fum = []; B.sol = U.Bt(i + '_sol'); U.matieres(); TUILES[i](B, palette(), random.Random(sum(map(ord, i)))); B.sol.finish(sc.collection, recalc=False); av = set(sc.objects); B.finish(sc.collection, recalc=False)
    for o in [o for o in sc.objects if o not in av and o.type == 'MESH']:   # voisines : ombres et lumière seulement, jamais vues
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (a or b) and not (bord and (a > 0 or b < 0)): q = o.copy(); q.location = (a * CASE, b * CASE, 0); q.visible_camera = False; sc.collection.objects.link(q)
    f = os.path.join(out, 'ch_%s.png' % nom); C.rendre(sc, f); from bpy_extras.object_utils import world_to_camera_view as wv; from PIL import Image; W, H = cam['res']; q = wv(sc, co, V((0, 0, 0))); im = Image.open(f).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im.crop(bb).save(f)
    json.dump({'id': nom, 'w': bb[2] - bb[0], 'h': bb[3] - bb[1], 'ax': round(q.x * W - bb[0], 1), 'ay': round((1 - q.y) * H - bb[1], 1), 'k': round(132 / ppc, 5)}, open(f[:-4] + '.json', 'w')); print('OK', nom, bb, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/champs'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); U.CAT.update(LOTS); base = U.matieres
    def mat6(): M = W6.plus(base()); M.herbe6 = C.mat_gazon('herbe6', (.115, .175, .045), (.165, .235, .065)); return M
    U.matieres = mat6
    for i in (a.id.split(',') if a.id else list(TUILES) + [k + '_b' for k in HAUTES] + list(LOTS)):
        try: rendre_tuile(i, a.ppc or 396, a.samples, a.out) if i in TUILES or i.endswith('_b') else U.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
