"""Mines souterraines v7 (une case = 16 m) : quatre sites qu'on distingue de loin, et la mine de sel fermée.
Usage : python3 blender_mines_v7.py [--id a,b] [--ppc 260] [--samples 30] --out DIR   ->  u5_<id>.png / .json (`enseigne` et `fum` séparés)"""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_batiments_v7 as BA
import blender_sites_v7 as SI
from mathutils import Vector as V
CO, MI, U, L, C, S, Loc = BA.CO, BA.MI, BA.U, BA.L, BA.C, BA.S, BA.Loc
bf, FX, FY = BA.bf, BA.FX, BA.FY; _site = MI.site; BASE = [None]


def site(B, M, sol, g, front=None, amp=.10, n=84, piq=False): _site(B, M, sol, g, front, amp, n, False)   # jamais de piquets isolés aux coins de la case


MI.site = site


def maille(B, m, a, b, tb, ta, pas=.40):   # grillage à losanges en vrais fils sur le quadrilatère a b tb ta (une plaque translucide sur fond transparent laisse des éclats pâles au débruitage)
    L_, h = (b - a).length, (ta - a).length; P = lambda u, v: (a.lerp(b, u / L_)).lerp(ta.lerp(tb, u / L_), v / h)
    for s in (1, -1):
        for k in range(int(-h / pas) - 1, int((L_ + h) / pas) + 2):
            u0 = k * pas; v0, v1 = max(0, min(s * (0 - u0), s * (L_ - u0))), min(h, max(s * (0 - u0), s * (L_ - u0)))
            if v1 - v0 > .06: B.barre(m, P(u0 + s * v0, v0), P(u0 + s * v1, v1), .020)


def cloture_m(B, M, p0, p1, h=1.9, pas=2.6, mur_=0.0):   # même clôture que U.cloture, grillage en fils
    a, b = V((*p0, 0)), V((*p1, 0)); n = max(1, round((b - a).length / pas)); up = V((0, 0, 1)); maille(B, M.gris_f, a + up * (.10 + mur_), b + up * (.10 + mur_), b + up * h, a + up * h); [B.barre(M.gris_f, a + up * z, b + up * z, .045) for z in (h, h * .55, .12 + mur_)]
    for i in range(n + 1): q = a + (b - a) * i / n; B.barre(M.gris_f, q, q + up * (h + .08), .08)


U.cloture = cloture_m


BORDS = U.G._remplir_bords


def bords(rgb, opaque):
    """Le post-traitement donne à tout pixel translucide la couleur du pixel opaque le plus proche, même lointain : c'est ce qui posait des éclats pâles dans le grillage.
    On ne garde ce remplissage qu'au contact direct d'un pixel opaque (liseré) et dans le vide ; ailleurs, la couleur rendue."""
    import numpy as np
    plein = BORDS(rgb.copy(), opaque); v = opaque.copy(); v[1:] |= opaque[:-1]; v[:-1] |= opaque[1:]; v[:, 1:] |= opaque[:, :-1]; v[:, :-1] |= opaque[:, 1:]; return np.where((v | (rgb.max(axis=2) < .004))[..., None], plein, rgb)


U.G._remplir_bords = bords


def molette(B, m, x, y, z, R, ax='x', e=.17):   # poulie d'extraction, plan vertical selon `ax`
    P = lambda t, r=R: V((x + r * math.cos(t), y, z + r * math.sin(t))) if ax == 'x' else V((x, y + r * math.cos(t), z + r * math.sin(t)))
    n = 26; [B.barre(m, P(6.2832 * i / n), P(6.2832 * (i + 1) / n), e) for i in range(n)]; [B.barre(m, V((x, y, z)), P(6.2832 * i / 8), e * .45) for i in range(8)]; o = V((0, .3, 0)) if ax == 'x' else V((.3, 0, 0)); B.barre(m, V((x, y, z)) - o, V((x, y, z)) + o, e * 1.5)


def treillis(B, m, P0, P1, n, e=.2, f=.1):   # caisson de quatre montants (coins bas, coins haut) contreventé
    q = lambda k, t: V(P0[k % 4]).lerp(V(P1[k % 4]), t)
    for k in range(4):
        B.barre(m, q(k, 0), q(k, 1), e)
        for i in range(n): a, b = i / n, (i + 1) / n; B.barre(m, q(k, b), q(k + 1, b), f * 1.3); B.barre(m, q(k, a), q(k + 1, b), f); B.barre(m, q(k + 1, a), q(k, b), f)


def carre(x, y, w, z, d=None): d = d or w; return [(x - w, y - d, z), (x + w, y - d, z), (x + w, y + d, z), (x - w, y + d, z)]


def plateforme(B, m, mg, x0, x1, y0, y1, z): B.cub(m, x0, x1, y0, y1, z - .22, z); U.garde(B, mg, x0, x1, y0, y1, z, 1.0, False)


def hangar_brique(B, M, m, x0, x1, y0, y1, h, rng, nx, ny, zb=1.0, zh=None):   # halle de brique à pilastres, grandes baies, toit plat à couvertine
    zh = zh or h - .9; U.murs(B, M, m, x0, x1, y0, y1, h, M.beton, .5); U.plat(B, M, m, x0, x1, y0, y1, h, .45, M.memb, M.rive)
    for F, W, n in ((FY(y0, x0), x1 - x0, nx), (FX(x1, y0), y1 - y0, ny)):
        p = W / n
        for i in range(n): U.vitrage_atelier(B, M, F, i * p + p * .22, (i + 1) * p - p * .22, zb, zh, rng, -.03, M.fer)
        [bf(B, m, F, max(0, i * p - .16), min(W, i * p + .16), .5, h + .3, -.14, 0) for i in range(n + 1)]


# ------------------------------------------------------------------------------------------------ charbon
def charbon(B, M, rng):   # grand chevalement à double contrefiche rouillé, terril noir, galerie vers la trémie, camion chargé dessous
    c = MI.m_(M, 'char7', (.012, .012, .014), .2, 1.0); next(n for n in c.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .12; MI.site(B, M, MI.m_(M, 'charsol7', (.095, .09, .088), .5), 211); m = M.rouille7; M.t_bleu7 = M.t_rouil7; M.acier7 = m
    x, y, h = -1.5, 5.0, 15.6; w = 1.25; X0, X1, Y0, Y1 = -3.5, .5, 3.0, 7.0
    U.murs(B, M, M.br_r, X0, X1, Y0, Y1, 4.6, M.beton, .5); U.plat(B, M, M.br_r, X0, X1, Y0, Y1, 4.6, .4, M.memb, M.rive); U.rideau(B, M, FY(Y0, X0), .6, 2.8, 3.0, M.t_anth, .02); U.vitrage_atelier(B, M, FX(X1, Y0), .7, 3.3, 1.4, 3.8, rng, -.03, M.fer)
    treillis(B, m, carre(x, y, w, 4.6), carre(x, y, w, h), 5, .24, .11)
    for s in (-1, 1):   # contrefiches en caisson, larges : la silhouette en A se lit de loin
        for v in (-1, 1): a, b = V((x + s * 1.1, y + v * 1.15, h)), V((x + s * 4.55, y + v * 1.75, .3)); B.barre(m, a, b, .52); B.cub(M.beton, b.x - .5, b.x + .5, b.y - .5, b.y + .5, 0, .5)
        for t0, t1 in ((.20, .43), (.47, .70)):
            P = lambda t, v: V((x + s * 1.1, y + v * 1.15, h)).lerp(V((x + s * 4.55, y + v * 1.75, .3)), t); B.barre(m, P(t0, -1), P(t0, 1), .24); B.barre(m, P(t0, -1), P(t1, 1), .14); B.barre(m, P(t0, 1), P(t1, -1), .14); B.barre(m, P(t1, -1), P(t1, 1), .24)
    plateforme(B, m, m, x - 2.6, x + 2.6, y - 1.5, y + 1.5, h + .2)
    for s in (-1, 1):
        for v in (-.55, .55): molette(B, M.noir7, x + s * 1.35, y + v, h + 1.75, 1.25, 'x', .19); [B.barre(m, (x + s * 1.35 + u, y + v * 1.6, h + .2), (x + s * 1.35, y + v * 1.6, h + 1.75), .13) for u in (-.6, .6)]
    [B.barre(M.noir, (x + 1.35 + 1.0, y + v, h + 2.45), (4.0, y + v, 5.3), .06) for v in (-.55, .55)]; [B.barre(M.noir, (x + s * .25, y + v, h + 1.6), (x + s * .25, y + v, 4.6), .05) for s in (-1, 1) for v in (-.55, .55)]
    hangar_brique(B, M, M.br_r, 3.7, 7.3, 2.9, 7.0, 5.0, rng, 2, 2); B.cub(M.rive, 3.75, 4.3, 4.2, 5.8, 5.2, 5.9)   # machine d'extraction, lucarne des câbles
    # trémie de chargement à cheval sur la voie du camion
    tx, ty = 3.4, -5.1; [B.barre(m, (tx + u, ty + v, 0), (tx + u, ty + v, 5.0), .24) for u in (-1.5, 1.5) for v in (-1.95, 1.95)]; [B.barre(m, (tx + u, ty - 1.95, 4.3), (tx + u, ty + 1.95, 4.3), .18) for u in (-1.5, 1.5)]; [B.barre(m, (tx - 1.5, ty + v, 4.3), (tx + 1.5, ty + v, 4.3), .18) for v in (-1.95, 1.95)]
    B.frustum(M.t_rouil7, tx, ty, 4.05, 5.2, .55, 2.55, 4, rot=.785, smooth=False); B.cub(M.t_rouil7, tx - 1.8, tx + 1.8, ty - 1.8, ty + 1.8, 5.2, 6.9); B.cub(M.rive, tx - 1.95, tx + 1.95, ty - 1.95, ty + 1.95, 6.9, 7.06); U.echelle(B, m, tx + 1.2, ty - 1.95, .2, 6.9, False)
    BA.galerie(B, M, (-.2, 3.1, 2.4), (tx - .3, ty + 1.9, 5.35), 1.4, 1.5, (.55,), 6)
    tas(B, c, -3.9, -1.2, 3.7, 6.0, 21); tas(B, c, -5.4, -4.6, 1.8, 1.9, 4); M.cab7 = M.cab_r; BA.benne(B, M, -2.0, -5.1, 0, c, 6.2)


# ------------------------------------------------------------------------------------------------ fer
def fer(B, M, rng):   # tour d'extraction de béton à tête débordante, annexe rouge brun, concasseur, stock de minerai, tombereau
    mate(M.acier)
    r = MI.m_(M, 'fer7', (.185, .058, .034), .35, 1.1); MI.site(B, M, MI.m_(M, 'fersol7', (.20, .115, .078), .5), 223); b = M.beton_p; x0, x1, y0, y1, h = 1.9, 6.7, 2.2, 6.8, 13.4; F, G = FY(y0, x0), FX(x1, y0)
    B.cub(b, x0, x1, y0, y1, 0, h); B.cub(M.beton, x0 - .06, x1 + .06, y0 - .06, y1 + .06, 0, .7); [bf(B, M.joint7, f, 0, w, z, z + .05, -.015, 0) for f, w in ((F, x1 - x0), (G, y1 - y0)) for z in (3.4, 6.7, 10.0)]
    for f, w in ((F, 4.8), (G, 4.6)): [bf(B, b, f, u, u + .55, .7, h, -.28, 0) for u in (0, w - .55)]
    bf(B, M.gris_f, F, 2.05, 2.75, 3.8, 12.9, -.05, 0); [bf(B, M.v_tech2, F, 2.1, 2.7, 3.9 + i * 1.12, 4.9 + i * 1.12, -.07, 0) for i in range(8)]   # cage d'escalier vitrée
    X0, X1, Y0, Y1, H = x0 - 1.1, x1 + .75, y0 - .9, y1 + .4, 18.4; B.cub(b, X0, X1, Y0, Y1, h, h + 1.1, ''); B.cub(M.t_fer7, X0, X1, Y0, Y1, h + 1.1, H, 'zZ'); A, D = FY(Y0, X0), FX(X1, Y0)
    for f, w in ((A, X1 - X0), (D, Y1 - Y0)): U.bandeau_fen(B, M, f, .5, w - .5, h + 1.7, h + 3.1, rng, 1.0, M.v_tech2)
    U.plat(B, M, M.t_fer7, X0, X1, Y0, Y1, H, .4, M.memb_c, M.rive); B.cub(M.t_gris, X0 + 1.0, X0 + 3.4, Y0 + 2.2, Y1 - 1.4, H, H + 1.3); U.tourelles(B, M, X1 - 2.6, Y1 - 1.4, H, 2, 1.4); [bf(B, b, A, u, u + .4, h - .9, h, -.0, .9) for u in (1.2, 5.3)]
    U.rideau(B, M, F, .9, 3.9, 3.0, M.t_fer7, .02)
    U.murs(B, M, M.t_fer7, -6.6, x0, 3.6, 6.9, 4.4, M.beton, .6); U.plat(B, M, M.t_fer7, -6.6, x0 - .01, 3.6, 6.9, 4.4, .4, M.memb_c, M.rive); K = FY(3.6, -6.6); U.vitrage_atelier(B, M, K, 3.6, 7.8, 2.2, 3.6, rng, -.03); U.rideau(B, M, K, .7, 3.0, 2.9, M.t_anth, .02); U.cta(B, M, -4.0, 5.4, 4.42, 2.4, 1.4, 1.2)
    M.t_bleu7 = M.t_gris; M.acier7 = M.gris_a; BA.galerie(B, M, (3.0, y0 + .1, 7.0), (.7, -.5, 5.0), 1.3, 1.5, (), 4); concasseur(B, M, -1.3, -.7, 2, [((-4.5, -.9, 2.0), (-4.9, -3.5, 4.4))], M.t_gris); [B.barre(M.gris_a, (.7 + s, -.5, 0), (.7 + s, -.5, 5.1), .16) for s in (-.6, .6)] if False else None
    tas(B, r, -4.6, -4.0, 3.0, 3.8, 9); tas(B, r, -.7, -4.8, 1.8, 1.8, 5); MI.tombereau(B, M, 4.6, -4.4, 0, r); dome(B, r, 1.35, 5.55, -5.4, -3.4, 2.72, .75, 3)


def tas(B, m, x, y, r, h, g=0, n=96, k=26):   # cône d'éboulis à sommet émoussé, ravines et blocs au pied
    e = .13; f = lambda t: 1 - (math.sqrt(t * t + e * e) - e) / (math.sqrt(1 + e * e) - e); P = [(x, y, h)]
    for j in range(1, k + 1):
        t = j / k
        for i in range(n): a = 6.2832 * i / n; q = r * t * (1 + .10 * MI.bruit(math.cos(a) * 2 + x, math.sin(a) * 2 + y, .9, g)); X, Y = x + q * math.cos(a), y + q * math.sin(a); P.append((X, Y, max(0, h * f(t) + .10 * h ** .5 * MI.bruit(X, Y, 2.1, g) * t * (1 - t) * 4 + .07 * MI.bruit(X, Y, 6.5, g)) if j < k else 0))
    B.add(m, P, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)], False)
    rr = random.Random(int(x * 97 + y * 31 + g)); [bloc(B, m, x + r * d * math.cos(a), y + r * d * math.sin(a), rr.uniform(.10, .22), rr) for a, d in [(rr.uniform(0, 6.28), rr.uniform(.92, 1.15)) for _ in range(16)]]


def dome(B, m, x0, x1, y0, y1, z, h, g, n=16, k=8):   # chargement bombé
    P = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / k, z + h * math.sin(math.pi * i / n) ** .6 * math.sin(math.pi * j / k) ** .7 * (1 + .25 * MI.bruit(i * .5, j * .6, 1.1, g))) for i in range(n + 1) for j in range(k + 1)]
    B.add(m, P, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], False)


# ------------------------------------------------------------------------------------------------ or
def veines(nom, c, or_=(.62, .34, .035), larg=.016, ech=.9):   # roche claire parcourue de filons dorés
    m = U.mat_sol(nom, c, .15, 1.0); nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = p.inputs['Base Color'].links[0].from_socket; co = U.coords_triplanaires(nt); no = U._n(nt, 'ShaderNodeTexNoise'); U._lk(nt, co, no.inputs['Vector']); no.inputs['Scale'].default_value = ech; no.inputs['Detail'].default_value = 4
    d = U._mth(nt, 'ABSOLUTE', U._mth(nt, 'SUBTRACT', no.outputs['Fac'], .5)); f = U._mth(nt, 'LESS_THAN', d, larg); mx = U._n(nt, 'ShaderNodeMix', data_type='RGBA'); U._lk(nt, f, mx.inputs[0]); U._lk(nt, src, mx.inputs[6]); mx.inputs[7].default_value = (*or_, 1); U._lk(nt, mx.outputs[2], p.inputs['Base Color']); return m


def bloc(B, m, x, y, r, rng, z=0): B.frustum(m, x, y, z, z + r * .55, r * .92, r, rng.choice((5, 6)), rot=rng.uniform(0, 6), smooth=False); B.frustum(m, x + r * .05, y, z + r * .55, z + r * 1.25, r, r * .45, 5, rot=rng.uniform(0, 6), smooth=False)


def or_(B, M, rng):   # petit site clos : usine de traitement ocre en deux volumes à gauche, chevalement léger blanc à droite, roche claire à filons, fourgon gris
    q = veines('or7r', (.34, .325, .29)); MI.site(B, M, MI.m_(M, 'orsol7', (.36, .27, .165), .35), 239); mb, mt = M.end_or7, M.t_anth
    # traitement : halle haute de broyage et aile basse
    x0, x1, y0, y1, h = -6.9, -2.3, 2.6, 6.9, 6.6; B.cub(mb, x0, x1, y0, y1, 0, 2.6, 'zZ'); B.cub(mt, x0, x1, y0, y1, 2.6, h, 'zZ'); U.plat(B, M, mt, x0, x1, y0, y1, h, .4, M.memb_c, M.rive); F, G = FY(y0, x0), FX(x1, y0); U.rideau(B, M, F, .8, 3.6, 3.2, M.rive, .02); U.bandeau_fen(B, M, F, .5, 4.1, 4.6, 5.6, rng, .9, M.v_jour); U.bandeau_fen(B, M, G, .5, 3.8, 4.6, 5.6, rng, .9, M.v_jour); B.cub(M.or_b, x0 - .05, x1 + .05, y0 - .05, y1, 2.55, 2.8); U.tourelles(B, M, -5.9, 5.8, h, 2, 1.7)
    a0, a1 = -2.3, 1.6; B.cub(mb, a0, a1, 3.8, y1, 0, 3.6, 'zZ'); U.plat(B, M, mb, a0 + .01, a1, 3.8, y1, 3.6, .35, M.memb_c, M.rive); K = FY(3.8, a0); U.porte(B, M, K, .9, 1.0, 2.15, M.gris_f); U.bandeau_fen(B, M, K, 1.8, 3.5, 1.5, 2.5, rng, .8, M.v_tech2); U.bandeau_fen(B, M, FX(a1, 3.8), .5, 2.6, 1.5, 2.5, rng, .8, M.v_tech2); U.cta(B, M, -.3, 5.6, 3.62, 2.0, 1.2, 1.0)
    # chevalement léger : trépied fin, une seule molette, treuil en cabine
    cx, cy, ch = 4.9, 4.6, 9.6; m = M.blanc_a; treillis(B, m, carre(cx, cy, .95, 0), carre(cx, cy, .6, ch), 5, .16, .07); [B.barre(m, (cx, cy - .55 * s, ch), (cx + .2 * s, cy - 6.0, .1), .24) for s in (1,)]; [B.barre(m, (cx + s * .5, cy - .5, ch), (cx + s * 1.3, cy - 5.0, .1), .22) for s in (-1, 1)] if False else None
    B.barre(m, (cx - .3, cy - .25, ch * .55), (cx + .1, cy - 2.9, ch * .5), .12); molette(B, M.or_b, cx, cy, ch + .95, .95, 'y', .17); [B.barre(m, (cx + s * .32, cy + v, ch), (cx + s * .32, cy, ch + .95), .12) for s in (-1, 1) for v in (-.5, .5)]; B.cub(m, cx - .75, cx + .75, cy - .75, cy + .75, ch - .12, ch); B.cub(M.beton, cx - 1.3, cx + 1.3, cy - 1.3, cy + 1.3, 0, .25); B.cub(mt, cx - 1.0, cx + 1.0, cy - 1.0, cy + 1.0, .25, 2.7); bf(B, M.rive, FY(cy - 1.0, cx - 1.0), .5, 1.5, .25, 2.3, -.05, 0)
    B.cub(M.beton, cx - .4, cx + .8, cy - 6.4, cy - 5.6, 0, .4); B.barre(M.noir, (cx, cy + .9, ch + 1.2), (cx, cy, 2.7), .04); B.barre(M.noir, (cx - .05, cy - .85, ch + 1.35), (cx - 3.0, 1.2, 1.9), .05); gx = cx - 2.4; B.cub(mb, gx - 1.9, gx - .1, .3, 1.7, 0, 2.0); B.cub(M.rive, gx - 2.0, gx, .2, 1.8, 2.0, 2.12); bf(B, M.v_sombre, FY(.3, gx - 1.9), .4, 1.4, .9, 1.6, -.03, 0)
    # roche aurifère : tas de blocs clairs à filons, tapis vers le broyage
    tas(B, q, -3.2, -3.0, 2.9, 2.9, 15)
    for _ in range(26): t = rng.uniform(0, 6.28); k = rng.uniform(.25, 1.08); bloc(B, q, -3.2 + 2.9 * k * math.cos(t), -3.0 + 2.9 * k * math.sin(t), rng.uniform(.20, .46), rng, max(0, 2.9 * max(0, 1 - k) - .12))
    MI.tapis(B, M, (-5.2, -1.6, .9), (-5.2, 2.5, 4.0), .7, (.3, .75), M.gris_a)
    U.fourgon(B, M, 2.6, -3.0, 1, M.caisses[2])
    M.t_bleu7 = mt; o = 6.75
    for p, z in (((-o, -o), (1.0, -o)), ((4.2, -o), (o, -o)), ((o, -o + .15), (o, o)), ((-o, o), (-o, -o + .15))): BA.cl(B, M, p, z, 2.2)
    [B.cub(M.or_b, x - .12, x + .12, -o - .12, -o + .12, 0, 2.6) for x in (1.0, 4.2)]; BA.portail(B, M, 1.2, 4.0, -o + .02); BA.camera(B, M, -6.4, -6.3, 4.8); BA.camera(B, M, 6.3, 6.2, 5.6)


# ------------------------------------------------------------------------------------------------ zinc
def cellule(B, M, x, y, r, h, m, z0=.6):   # cellule de flottation : cuve ronde, mousse, goulotte de débordement, agitateur
    B.cyl(M.beton, x, y, 0, z0, r * .95, 30); B.cyl(m, x, y, z0, h, r, 34, caps=False) if False else B.cyl(m, x, y, z0, h, r, 34); B.cyl(M.rive, x, y, h - .45, h + .12, r + .12, 34); B.cyl(M.mousse7, x, y, h + .1, h + .15, r - .02, 34); [B.cyl(M.rive, x, y, z, z + .08, r + .04, 34) for z in (z0 + .5, (h + z0) / 2)]
    B.barre(M.jaune, (x - r - .1, y, h + .45), (x + r + .1, y, h + .45), .2); B.cyl(M.jaune, x, y, h + .15, h + 1.15, .24, 14)


def zinc(B, M, rng):   # chevalement bleu-gris à tête capotée et jambes vers la rue, halle de flottation en sheds, cellules rondes, épaississeur, tas argenté
    a = MI.m_(M, 'zinc7', (.19, .205, .23), .3, .8); MI.site(B, M, MI.m_(M, 'zincsol7', (.235, .235, .235), .45), 251); m = M.bleu_z; t = M.t_clair
    x0, x1, y0, y1, h = -7.1, 1.4, 2.8, 7.0, 4.8; U.murs(B, M, t, x0, x1, y0, y1, h, M.beton, .6); U.sheds(B, M, t, x0, x1, y0, y1, h, 3, 1.9, M.toit_f); F = FY(y0, x0); [U.vitrage_atelier(B, M, F, u, u + 1.7, 3.3, 4.5, rng, -.03) for u in (.5, 2.9, 5.3)]; U.rideau(B, M, F, 6.3 + .8, 8.2, 2.6, M.t_anth, .02)
    [cellule(B, M, x, .7, 1.12, 3.0, M.cuve_z) for x in (-5.8, -3.2, -.6)]; plateforme_c(B, M, -7.0, .7, -.75, -1.55, 2.6)
    [U.conduite(B, M.gaine, [(x, 1.7, 2.2), (x, 2.8, 2.2)], .16) for x in (-5.8, -3.2, -.6)]
    ex, ey, er = 1.7, -4.3, 2.75; vide = getattr(M, 'vide', False)
    if vide:   # cuve à sec : paroi creuse, fond de vase craquelée
        B.lathe(M.beton_p, ex, ey, [(er, 0), (er, 1.5), (er - .02, 1.62), (er - .28, 1.62), (er - .28, .3)], 48, closed=False); B.cyl(M.vase7, ex, ey, .2, .34, er - .27, 48)
    else: B.cyl(M.beton_p, ex, ey, 0, 1.5, er, 48); B.cyl(M.rive, ex, ey, 1.5, 1.62, er + .06, 48); B.cyl(M.eau_z, ex, ey, 1.6, 1.64, er - .28, 48)
    B.cyl(M.jaune, ex, ey, .3 if vide else 1.6, 2.7, .4, 16); B.cub(M.gris_a, ex - er - .1, ex + er + .1, ey - .42, ey + .42, 1.95, 2.08); U.garde(B, M.jaune, ex - er - .1, ex + er + .1, ey - .42, ey + .42, 2.08, .9, False)
    U.conduite(B, M.gaine, [(-.6, -.4, 1.0), (-.6, -2.3, 1.0), (.2, -2.6, 1.2)], .17)
    t = M.t_zinc7; cx, cy, ch = 4.7, 4.9, 12.6; w = 1.5; treillis(B, m, carre(cx, cy, w, 0), carre(cx, cy, w * .75, ch), 5, .26, .11); B.cub(t, cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7, 0, 3.6); B.cub(M.rive, cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8, 3.6, 3.72); U.rideau(B, M, FY(cy - 1.7, cx - 1.7), .6, 2.8, 2.7, M.t_anth, .02)
    for s in (-1, 1): B.barre(m, (cx + s * w * .7, cy - w * .7, ch), (cx + s * 1.9, cy - 7.0, .2), .38); B.cub(M.beton, cx + s * 1.9 - .4, cx + s * 1.9 + .4, cy - 7.4, cy - 6.6, 0, .4)
    for tt in (.35, .68): p = lambda s: V((cx + s * w * .7, cy - w * .7, ch)).lerp(V((cx + s * 1.9, cy - 7.0, .2)), tt); B.barre(m, p(-1), p(1), .2)
    # chambre des molettes capotée, fenêtres hautes, toit à deux pans ; c'est elle qui distingue cette tour
    hx0, hx1, hy0, hy1 = cx - 1.75, cx + 1.75, cy - 2.3, cy + 1.9; B.cub(m, hx0 - .1, hx1 + .1, hy0 - .1, hy1 + .1, ch - .1, ch + .15); U.murs(B, M, t, hx0, hx1, hy0, hy1, ch + 2.7, None, 0, ch + .15); U.pignon(B, M, t, hx0, hx1, hy0, hy1, ch + 2.7, .9, 'y', M.toit_f, 0, .25, False)
    U.bandeau_fen(B, M, FX(hx1, hy0), .5, 3.7, ch + 1.2, ch + 2.1, rng, .8, M.v_sombre); bf(B, M.noir, FY(hy0, hx0), .8, 2.7, ch + .6, ch + 2.3, -.02, 0); [B.barre(M.noir, (cx + s * .4, hy0, ch + 1.5), (cx + s * .4, -1.2, 2.2), .05) for s in (-1, 1)]; B.cub(t, cx - 1.2, cx + 1.2, -2.0, -.3, 0, 2.5); B.cub(M.rive, cx - 1.3, cx + 1.3, -2.1, -.2, 2.5, 2.62)
    tas(B, a, -4.5, -4.2, 2.8, 3.1, 31); tas(B, a, -2.1, -5.7, 1.3, 1.2, 6)


def plateforme_c(B, M, x0, x1, y1, y0, z):   # passerelle de service devant les cellules
    B.cub(M.gris_a, x0, x1, y0, y1 + .2, z - .1, z); U.garde(B, M.jaune, x0, x1, y0, y1 + .2, z, .95, False); [B.barre(M.gris_a, (x, y0 + .1, 0), (x, y0 + .1, z), .12) for x in (x0 + .1, (x0 + x1) / 2, x1 - .1)]; n = 9
    [B.cub(M.gris_a, x1 + .28 * i, x1 + .28 * (i + 1), y0, y0 + .75, z - .29 * (i + 1) - .06, z - .29 * (i + 1)) for i in range(n - 1)]; [B.barre(M.jaune, (x1, y0 + v, z + d), (x1 + .28 * 8.6, y0 + v, .1 + d), .06) for v in (0, .75) for d in (0, .95)]


# ------------------------------------------------------------------------------------------------ mine de sel fermée
def concasseur(B, M, x, y, r, sortie, m):   # comme MI.concasseur, mais la trémie repose sur son propre châssis à quatre pieds
    q = MI.Loc(B, x, y, r); g = M.gris_f; [B.barre(g, q.p(u, v, 0), q.p(u, v, h), .2) for u, h in ((.75, 1.5), (2.3, 2.3)) for v in (-.75, .75)]; q.box(m, -.9, 1.0, -.95, .95, 1.3, 3.3); q.box(g, -1.0, 1.1, -1.0, 1.0, 2.1, 2.3)
    q.profil(M.jaune, [(-2.9, 4.1), (-1.0, 4.1), (-1.3, 2.7), (-2.4, 2.7)], -1.15, 1.15); q.box(M.noir, -2.7, -1.2, -.95, .95, 4.1, 4.12); q.profil(m, [(1.0, 3.6), (3.4, 2.6), (3.4, 1.8), (1.0, 2.8)], -.85, .85); [q.roue(M.noir, u, v, .5, .3, g) for u in (-.45, .6) for v in (-1.1, 1.1)]
    q.box(g, -2.5, -1.2, -1.2, 1.2, 2.5, 2.72)
    for u in (-2.4, -1.3): [B.barre(g, q.p(u, v, 0), q.p(u, v, 2.6), .2) for v in (-1.08, 1.08)]
    for v in (-1.08, 1.08): B.barre(g, q.p(-2.4, v, .35), q.p(-1.3, v, 2.4), .09); B.barre(g, q.p(-1.3, v, .35), q.p(-2.4, v, 2.4), .09)
    q.box(M.galva, -1.0, 1.0, -1.7, -1.0, 2.3, 2.4); [B.barre(M.jaune, q.p(u, -1.65, 2.4), q.p(u, -1.65, 3.4), .06) for u in (-.95, 0, .95)]; B.barre(M.jaune, q.p(-.95, -1.65, 3.4), q.p(.95, -1.65, 3.4), .06)
    for p0, p1 in sortie: MI.tapis(B, M, p0, p1, .7, (.55,))


def mate(*ms):   # supprime l'éclat des petites barres d'acier vues contre le ciel
    for m in ms:
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p: [b.links and m.node_tree.links.remove(b.links[0]) for b in (p.inputs['Metallic'], p.inputs['Roughness'])]; p.inputs['Metallic'].default_value = 0; p.inputs['Roughness'].default_value = .95; p.inputs['Specular IOR Level'].default_value = .05


def sel_epu(B, M, rng):   # le même site que sel7, arrêté et rouillé : tas et camion partis, tôles envolées, clôture affaissée
    M.acier7 = C.mat_metal('aci7b', (.070, .165, .225), .8, bruit=.4); M.caisses = list(M.caisses); g = 153
    def apres(B, M, rng):
        MI.tas(B, M.sel_s, 5.0, .9, 1.3, .35, 7, 40, 8); x0, x1, y0, y1, h, rz = -.7, 7.1, -3.2, 2.5, 6.3, 1.3; ym = (y0 + y1) / 2; kz = rz / (ym - y0); T = pan((x0 - .3, y0 - .3, h + .15 - .3 * kz), (1, 0, 0), (0, ym - y0 + .3, rz + .3 * kz))
        tole_partie(B, M, T, 1.7, 3.0, .25, 1.75, M.toit_s, .55); tole_partie(B, M, T, 5.9, 6.7, .05, 1.0, M.toit_s, .40); G_ = flanc((-4.8, 3.4, 5.0), (-5.7, -2.0, 10.75), 1.2); tole_partie(B, M, G_, 3.6, 4.6, .12, 1.25, M.t_bleu7, .25)
        W = FX(7.1, 3.6); [vitre(B, M, W, u, z, .34, rng) for u, z in ((.95, 2.5), (1.9, 2.9), (2.6, 2.35))]; murer(B, M, W, 2.0, 3.0, 2.0, 3.3, 2, rng); E = FY(2.7, -5.8); porte_pend(B, M, E, .5, 2.5, 2.8, M.rive)
        lierre(B, M, W, .1, 3.3, 2.3, rng, 620); lierre(B, M, FX(-2.0, 2.7), .1, 3.5, 3.0, rng, 500); lierre(B, M, FY(-.45, -.1 + .1), .0, .9, 1.6, rng, 160)
        U.cloture(B, M, (-6.75, -1.0), (-6.75, -6.6), 1.9); cloture(B, M, (((-6.75, -6.75), (-5.6, -6.75)), ((-2.2, -6.75), (-.6, -6.75)), ((4.2, -6.75), (6.7, -6.75)), ((6.75, -6.6), (6.95, -3.3))), -5.5, -2.3, bas=(((-.6, -6.75), (4.2, -6.75)),))
        debris(B, M, rng, g, ((-2.9, -1.4), (-2.3, -1.0), (-3.4, -2.6, .25), (6.2, -4.2)), ((1.0, -5.3, .35, 1.9, .95), (4.2, -3.2, -.5, 1.7, .9), (-1.9, -4.9, 1.9, 1.5, .85)), ((3.0, -1.6, 1.4, 26, M.beton), (-1.2, 1.2, .8, 14, M.beton), (6.0, -5.2, .7, 10, M.beton)), ((-3.9, -5.0, 1.2), (1.9, -4.4, 1.0)))
    def nu(B, M, rng):   # sans les mottes de sel tombées
        sp = B.sphere; B.sphere = lambda *a, **k: None
        try: BA.sel(B, M, rng)
        finally: B.sphere = sp
    ferme(nu, apres, ((-6.7, 1.0, 2.8, .85), (6.2, -5.6, 2.8, .85), (.2, -5.5, 2.0, .6)), ((-6.9, -4.6), (-5.0, -4.4), (-2.6, -1.0), (-1.6, -4.6), (2.3, -4.6), (4.4, -4.4), (-3.4, 1.4), (2.0, -6.2), (7.0, -3.0), (-7.0, 3.0), (1.3, -2.2), (3.9, -1.6), (-1.4, 1.6), (7.5, 1.0)), lambda x, y: y < 2.6 and not (-7.4 < x < -4 and -3.9 < y < -.5))(B, M, rng)


ENDUIT = [3.7]   # graine des plaques d'enduit tombé, à changer si une tache dessine un signe


def rouiller(m, part=.6, mur=False, enduit=False):
    """Matière d'origine gagnée par la rouille : plaques brun orangé, restes de peinture, plus fort au pied, aux assemblages et sous les rebords (occlusion). `mur` : béton ou brique, coulures sombres et rouille, enduit tombé par plaques."""
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p or m.get('rouille7'): return
    m['rouille7'] = 1; p.inputs['Emission Strength'].default_value = 0; b = p.inputs['Base Color']; Ma = lambda op, a, c=None: U._mth(nt, op, a, c); lim = lambda v, s, k: Ma('MINIMUM', Ma('MAXIMUM', Ma('MULTIPLY', Ma('SUBTRACT', v, s), k), 0), 1)
    geo = U._n(nt, 'ShaderNodeNewGeometry'); sp = U._n(nt, 'ShaderNodeSeparateXYZ'); U._lk(nt, geo.outputs['Position'], sp.inputs[0])
    def bru(src, e, det=8, dec=0):
        q = src
        if dec: a = U._n(nt, 'ShaderNodeVectorMath', operation='ADD'); U._lk(nt, src, a.inputs[0]); a.inputs[1].default_value = (dec, dec * .7, -dec); q = a.outputs[0]
        n = U._n(nt, 'ShaderNodeTexNoise'); U._lk(nt, q, n.inputs['Vector']); n.inputs['Scale'].default_value = e; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .62; return n.outputs['Fac']
    def mel(f, a, c):
        x = U._n(nt, 'ShaderNodeMix', data_type='RGBA'); U._lk(nt, f, x.inputs[0])
        for q, s in ((a, 6), (c, 7)):
            if isinstance(q, tuple): x.inputs[s].default_value = (*q, 1)
            else: U._lk(nt, q, x.inputs[s])
        return x.outputs[2]
    co = U.coords_triplanaires(nt); st = U._n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); U._lk(nt, co, st.inputs[0]); st.inputs[1].default_value = (2.2, .22, 1); pos = geo.outputs['Position']; n1, cou = bru(pos, .55), bru(st.outputs[0], 1.0, 6); ao = U._n(nt, 'ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = .7; creux = Ma('SUBTRACT', 1, ao.outputs['AO'])
    src = b.links[0].from_socket if b.links else tuple(b.default_value[:3]); pied = Ma('MAXIMUM', Ma('SUBTRACT', 1, Ma('DIVIDE', sp.outputs['Z'], 4.0)), 0); roux = mel(lim(bru(pos, 1.7, 9, 5.3), .40, 4.5), (.135, .050, .021), (.385, .145, .043))
    if mur:
        c = mel(Ma('MULTIPLY', lim(Ma('ADD', cou, Ma('MULTIPLY', pied, .06)), .50, 4.0), .62), src, (.085, .078, .062)); st2 = bru(st.outputs[0], 1.4, 4, 9.1); c = mel(Ma('MULTIPLY', lim(st2, .585, 9), .60), c, (.30, .115, .040))
        if enduit: c = mel(lim(bru(pos, .75, 7, ENDUIT[0]), .585, 30), c, (.235, .150, .105))
    else:
        v = Ma('ADD', Ma('ADD', n1, Ma('MULTIPLY', Ma('SUBTRACT', cou, .5), .55)), Ma('ADD', Ma('MULTIPLY', creux, .16), Ma('MULTIPLY', pied, .10))); s = .53 + (.5 - part) * .42; c = mel(Ma('MULTIPLY', lim(v, s - .06, 14), .45), src, (.27, .135, .070)); c = mel(lim(v, s, 16), c, roux)
        for e, x in (('Metallic', 0), ('Roughness', .88), ('Specular IOR Level', .12)): [nt.links.remove(k) for k in list(p.inputs[e].links)]; p.inputs[e].default_value = x
    U._lk(nt, c, b)


ACIERS = {'acier': .66, 'acier7': .68, 'galva': .62, 'gris_f': .55, 'gris_a': .62, 'jaune': .50, 'rive': .40, 'blanc_s': .50, 'blanc_a': .66, 'bleu_z': .55, 'cuve_z': .52, 'or_b': .60, 'noir7': .60, 'rouille7': .50, 'gaine': .55, 'alu7': .4, 'inox': .5}


def vieillir(M):   # toutes les matières du site arrêté ; la végétation, le bois et le grillage restent
    for a, q in list(vars(M).items()):
        for m in (q if isinstance(q, (list, tuple)) else [q]):
            if not hasattr(m, 'node_tree') or m.node_tree is None or m.name.lower().startswith(VEGETAL): continue
            if a in ACIERS: rouiller(m, ACIERS[a])
            elif a.startswith(('t_', 'toit')): rouiller(m, .54 if a.startswith('t_') else .58)
            elif a.startswith(('beton', 'end_', 'enduit', 'memb', 'dalle')): rouiller(m, mur=True, enduit=a.startswith(('beton', 'end')))
            elif a.startswith(('br_', 'pierre')): rouiller(m, mur=True)
            else:
                p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if p and a not in ('grille',): p.inputs['Emission Strength'].default_value = 0
    lis = lambda n, c, r=.9: S(n, c, r, bevel=0); M.creux7 = lis('creux7', (.020, .017, .015)); M.eau7 = lis('flaque7', (.085, .108, .105), .12); M.lierre7 = [lis('lier7%d' % i, c) for i, c in enumerate(((.050, .105, .026), (.085, .160, .036), (.034, .075, .022)))]; M.tole_t = U.mat_tole('tolet7', (.30, .30, .28), rouille=.6); rouiller(M.tole_t, .62); M.fut7 = [lis('fut7%d' % i, c) for i, c in enumerate(((.07, .17, .27), (.40, .28, .05), (.20, .07, .04)))]; [rouiller(m, .55) for m in M.fut7]


# ---- dégradations posées sur des faces : F.p(u, z, d), d négatif = en saillie
def pan(o, u, w):   # repère d'un versant : origine à l'égout, u le long du toit, w vers le faîtage
    o, u, w = V(o), V(u).normalized(), V(w).normalized(); n = u.cross(w); f = FY(0, 0); f.o, f.U, f.Z, f.n = o, u, w, n if n.z > 0 else -n; return f


def flanc(p0, p1, larg):   # joue visible d'une galerie en pente
    p0, p1 = V(p0), V(p1); d = p1 - p0; w = V((-d.y, d.x, 0)).normalized() * larg / 2; w = w if w.x - w.y > 0 else -w; f = FY(0, 0); f.o, f.U, f.Z, f.n = p0 + w, d.normalized(), V((0, 0, 1)), w.normalized(); return f


def tole_partie(B, M, F, u0, u1, z0, z1, m, leve=.5):   # tôle manquante : vide sombre, pannes et chevron ; à côté, une tôle soulevée encore tenue par le haut
    r = M.rouille7; bf(B, M.creux7, F, u0, u1, z0, z1, -.05, 0); n = max(2, round((z1 - z0) / .8)); [bf(B, r, F, u0, u1, z0 + (z1 - z0) * (i + .5) / n - .06, z0 + (z1 - z0) * (i + .5) / n + .06, -.12, -.05) for i in range(n)]; bf(B, r, F, (u0 + u1) / 2 - .05, (u0 + u1) / 2 + .05, z0, z1, -.10, -.05)
    if leve: a, b, zb = u1 - .12, u1 + .75, z0 + (z1 - z0) * .12; B.qo(m, [F.p(a, z1, -.09), F.p(b, z1, -.09), F.p(b + .10, zb, -.09 - leve), F.p(a + .06, zb - .1, -.09 - leve * .7)], F.n)


def vitre(B, M, F, u, z, r, rng):   # carreau cassé : éclat sombre en étoile
    n = 9; P = [F.p(u + r * q * math.cos(6.2832 * i / n), z + r * q * math.sin(6.2832 * i / n), -.11) for i, q in ((i, rng.uniform(.45, 1.1)) for i in range(n))]; c = F.p(u, z, -.11); [B.qo(M.creux7, [c, P[i], P[(i + 1) % n]], F.n) for i in range(n)]


def murer(B, M, F, a, b, z0, z1, n=3, rng=random): [B.qo(M.bois5, [F.p(a - .15, z + e, -.17), F.p(b + .15, z + g, -.17), F.p(b + .15, z + g + .24, -.17), F.p(a - .15, z + e + .24, -.17)], F.n) for z in [z0 + (z1 - z0) * (i + .5) / n - .12 for i in range(n)] for e, g in ((rng.uniform(-.12, .12), rng.uniform(-.12, .12)),)]


def porte_pend(B, M, F, u0, u1, h, m):   # baie ouverte sur le noir, vantail resté pendu par le gond du haut, bas posé au sol
    bf(B, M.creux7, F, u0, u1, .05, h, -.33, 0); e = .30 * (u1 - u0); B.qo(m, [F.p(u0 + e, .10, -1.0), F.p(u1 + e * .5, .12, -.80), F.p(u1 + .02, h - .12, -.38), F.p(u0 + e * .55, h - .45, -.42)], F.n); B.barre(M.gris_f, F.p(u0 + e, .10, -1.0), F.p(u0 + e * .55, h - .45, -.42), .09)


def lierre(B, M, F, u0, u1, h, rng, n=520):   # grimpant : colonnes de hauteurs inégales, feuilles serrées en bas
    H_ = [rng.uniform(.25, 1) for _ in range(9)]
    for _ in range(n):
        t = rng.random(); q = t * 8; i = int(q); top = h * (H_[i] * (1 - q + i) + H_[min(8, i + 1)] * (q - i)); z = .06 + top * rng.random() ** 1.35; c = F.p(u0 + (u1 - u0) * t, z, -rng.uniform(.05, .22) * (1.6 - z / h)); a, b = [V([rng.uniform(-1, 1) for _ in range(3)]) for _ in range(2)]; g = (F.n * 1.2 + a * .7).normalized(); s = g.cross(b).normalized(); w = g.cross(s); k = rng.uniform(.13, .23); B.qo(M.lierre7[rng.choice((0, 0, 1, 1, 2))], [c - s * k, c - w * k * .8, c + s * k, c + w * k], g)


def niv(x, y, g): return max(.05, .05 + .06 * max(0, MI.bruit(x, y, .8, g) + .35) + .34 * MI.bruit(x, y, .55, g + 7))


def debris(B, M, rng, g, futs=(), toles=(), grav=(), eaux=()):   # fûts, tôles tombées, gravats, flaques, posés à la hauteur du terrain `g`
    for k, (x, y, *c) in enumerate(futs):
        z = niv(x, y, g) - .05; m = M.fut7[k % 3]
        if c: U.cylh(B, m, (x, y, z + .31), (x + .86, y + c[0], z + .31), .31, 18); [U.cylh(B, M.rouille7, (x + .86 * t - .02, y + c[0] * t, z + .31), (x + .86 * t + .03, y + c[0] * t, z + .31), .335, 18) for t in (.02, .34, .66, .98)]
        else: B.cyl(m, x, y, z, z + .92, .31, 18); [B.cyl(M.rouille7, x, y, z + .92 * t, z + .92 * t + .05, .335, 18) for t in (0, .33, .65, .97)]
    for x, y, a, l, w in toles:
        c, s = math.cos(a), math.sin(a); Q = [(x + u * c - v * s, y + u * s + v * c) for u, v in ((0, 0), (l, 0), (l, w), (0, w))]; zz = [max(niv(*q, g), .1) + .07 for q in Q]; zz[2] += .22; B.qo(M.tole_t, [(*q, z) for q, z in zip(Q, zz)], (0, 0, 1)); [B.barre(M.rouille7, (*Q[i], zz[i] - .02), (*Q[(i + 1) % 4], zz[(i + 1) % 4] - .02), .05) for i in range(4)]
    for x, y, r, n, m in grav:
        for _ in range(n): a, d = rng.uniform(0, 6.28), r * rng.random() ** .7; q = rng.uniform(.07, .20); X, Y = x + d * math.cos(a), y + d * math.sin(a); B.frustum(m, X, Y, niv(X, Y, g) - .06, niv(X, Y, g) + q * 1.1, q, q * .55, rng.choice((4, 5)), rot=rng.uniform(0, 6), smooth=False)
    for x, y, r in eaux: x, y = min(((x + i * .25, y + j * .25) for i in range(-3, 4) for j in range(-3, 4)), key=lambda q: sum(niv(q[0] + a, q[1] + b, g) for a in (-.5, 0, .5) for b in (-.5, 0, .5))); B.cyl(M.eau7, x, y, .02, .105, r, 40, 1.25, .85)


def bande(B, M, p, d, l, w=.56):   # bout de bande transporteuse rompue qui pend du convoyeur
    p, d = V(p), V(d).normalized(); s = V((-d.y, d.x, 0)).normalized() * w / 2; Q = [p + d * (.30 * math.sin(min(1.5, 2.2 * t))) + V((0, 0, -l * t + .10 * math.cos(3 * t))) for t in [i / 8 for i in range(9)]]; [B.qo(M.noir, [a - s, b - s, b + s, a + s], d) for a, b in zip(Q, Q[1:])]


def tapis_dechire(B, M, p0, p1, larg=.7, pieds=(.35, .75), m=None, capot=False):   # convoyeur à l'arrêt : bande crevée, lambeaux pendants, rouleaux à nu
    if capot: return TAPIS(B, M, p0, p1, larg, pieds, m, capot)
    ph = B.plaque_haut; B.plaque_haut = lambda *a, **k: None
    try: TAPIS(B, M, p0, p1, larg, pieds, m, capot)
    finally: B.plaque_haut = ph
    p0, p1 = V(p0), V(p1); d = p1 - p0; n = V((-d.y, d.x, 0)).normalized() * larg / 2; h = V((0, 0, .11)); m = m or M.acier; k = max(6, round(d.length / .42)); [B.barre(m, p0 + d * (i + .5) / k + n * .95 + h * .5, p0 + d * (i + .5) / k - n * .95 + h * .5, .085) for i in range(k)]
    c = S('bande7', (.060, .055, .050), .95, bevel=0); P = lambda t, v, z=0: p0 + d * t + n * v + h + V((0, 0, z)); up = V((0, 0, 1)); q = lambda *a: B.qo(c, [P(*x) for x in a], up)
    q((0, -.85), (.17, -.85), (.21, -.1), (.15, .85), (0, .85)); q((.17, -.85), (.33, -.80), (.27, -.45), (.21, -.1)); q((.44, .85), (.38, .35), (.47, .05), (.52, -.85), (.70, -.85), (.70, .85)); q((.70, -.85), (.80, -.85), (.76, -.2), (.70, .1)); q((.92, .85), (.89, 0), (.94, -.85), (1, -.85), (1, .85))
    for t, v0, v1, l in ((.21, -.1, .75, 1.0), (.40, .1, .8, .75), (.75, -.8, -.1, .9)): a, b = P(t, v0), P(t, v1); B.qo(c, [a, b, b + V((.05, .02, -l * .75)), a + V((-.03, .05, -l))], d); B.qo(c, [P(t - .03, v0), P(t - .03, v1), b, a], up)


TAPIS = MI.tapis


def camera_hs(B, M, x, y, h, cassee=False):   # caméra de surveillance morte : mât et boîtier rouillés ; `cassee` : tête arrachée qui pend à son câble
    g, c = M.gris_f, S('cam7', (.50, .50, .47), .6, bevel=0); rouiller(c, .62); B.barre(g, (x, y, 0), (x, y, h), .13); B.cub(M.beton, x - .22, x + .22, y - .22, y + .22, 0, .16); s = 1 if x < 0 else -1; B.barre(g, (x, y, h - .1), (x + s * .5, y, h - .1), .08)
    if cassee:
        B.barre(M.noir, (x + s * .48, y, h - .12), (x + s * .56, y, h - .75), .03); B.barre(c, (x + s * .55, y, h - .72), (x + s * .68, y - .10, h - 1.22), .24); B.barre(M.noir, (x + s * .68, y - .10, h - 1.22), (x + s * .69, y - .11, h - 1.27), .16)
    else: B.barre(c, (x + s * .22, y, h - .30), (x + s * .85, y - .12, h - .46), .26); B.barre(M.noir, (x + s * .85, y - .12, h - .46), (x + s * .90, y - .13, h - .475), .17); B.barre(g, (x + s * .45, y, h - .1), (x + s * .48, y - .04, h - .30), .06)


def penchee(B, M, a, b, ang=.42, h=1.9):   # tronçon de clôture affaissé : poteaux de plus en plus couchés vers le milieu, un trou dans le grillage
    a, b = V((*a, 0)), V((*b, 0)); L_ = (b - a).length; n = max(4, round(L_ / 1.0)); e = (b - a).cross(V((0, 0, 1))).normalized(); T = []
    for i in range(n + 1): t = i / n; k = ang * math.sin(math.pi * t) ** .8; q = a + (b - a) * t; T.append((q, q + (V((0, 0, math.cos(k))) + e * math.sin(k)) * h))
    for i, ((p, q), (p1, q1)) in enumerate(zip(T, T[1:])): maille(B, M.gris_f, p, p1, q1, q) if i != n // 2 else None; [B.barre(M.gris_f, p.lerp(q, z), p1.lerp(q1, z), .045) for z in (1, .55, .06) if not (i == n // 2 and z == .55)]
    [B.barre(M.gris_f, p, q + (q - p) * .04, .08) for i, (p, q) in enumerate(T) if i % 2 == 0 and 0 < i < n]


def herbeux(nom, c, part=.50):   # tas repris par l'herbe : plaques vertes sur la matière d'origine
    m = U.mat_sol(nom, c, .2, 1.0); nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Specular IOR Level'].default_value = .12; src = p.inputs['Base Color'].links[0].from_socket; co = U.coords_triplanaires(nt); no = U._n(nt, 'ShaderNodeTexNoise'); U._lk(nt, co, no.inputs['Vector']); no.inputs['Scale'].default_value = .7; no.inputs['Detail'].default_value = 7
    f = U._mth(nt, 'MINIMUM', U._mth(nt, 'MAXIMUM', U._mth(nt, 'MULTIPLY', U._mth(nt, 'SUBTRACT', no.outputs['Fac'], 1 - part), 12), 0), 1); mx = U._n(nt, 'ShaderNodeMix', data_type='RGBA'); U._lk(nt, f, mx.inputs[0]); U._lk(nt, src, mx.inputs[6]); mx.inputs[7].default_value = (.085, .115, .032, 1); U._lk(nt, mx.outputs[2], p.inputs['Base Color']); return m


VEGETAL = ('gazon', 'feu', 'veg', 'herbe', 'buis', 'arbre', 'haie', 'tronc', 'ecorce', 'fleur', 'pre')


def planches(B, M, F, a, b, h): [bf(B, M.bois5, F, a - .25, b + .25, z, z + .2, -.20, -.13) for z in [h * t for t in (.22, .5, .78)]]


def touffes(B, M, rng, n, libre):   # herbes hautes
    for _ in range(n):
        x, y = rng.uniform(-7, 7), rng.uniform(-7, 5)
        if libre(x, y): k = rng.uniform(.28, .85); [B.barre(M.herbe7, (x, y, .08), (x + rng.uniform(-.14, .14), y + rng.uniform(-.14, .14), .13 + k), .035) for _ in range(3)]


def ferme(fn, apres, arb=(), buis=(), libre=lambda x, y: True, prep=None):
    """Le même site arrêté : sol repris par l'herbe, couleurs passées, tas et engins partis ; `apres` ajoute clôture, portail et condamnations."""
    def f(B, M, rng):
        rien = lambda *a, **k: None; G = globals(); v = MI.m_(M, 'frich7', (.088, .112, .031), .9)
        class Muet:
            def __init__(s, *a): pass
            box = profil = roue = staticmethod(rien)
        def sol(B, M, so, g, *a, **k): _site(B, M, so, g, None, .02, 84, False); _site(B, M, v, g, lambda x, y: .02 + .34 * MI.bruit(x, y, .55, g + 7), .06, 84, False)
        P = [(MI, 'site', sol), (MI, 'tas', rien), (MI, 'tombereau', rien), (MI, 'chargeuse', rien), (BA, 'benne', rien), (MI, 'tapis', tapis_dechire), (U, 'camion', rien), (U, 'fourgon', rien), (U, 'voiture', rien), (SI, 'chargement', rien), (SI, 'Loc', Muet), (SI.R7, 'passant', rien)]; old = [(o, k, getattr(o, k)) for o, k, _ in P]; g0 = {k: G[k] for k in ('tas', 'dome', 'bloc')}
        ENDUIT[0] = 3.7; prep and prep(M); vieillir(M); M.v_allumee = M.v_jour = M.v_shed; M.vide = True
        try:
            [setattr(o, k, z) for o, k, z in P]; G.update({k: rien for k in g0}); fn(B, M, random.Random(4))
        finally: [setattr(o, k, z) for o, k, z in old]; G.update(g0)
        apres(B, M, rng); MI.arbres(B, M, rng, list(arb) + [(x, y, 0, rng.uniform(.36, .62)) for x, y in buis]); touffes(B, M, rng, 420, libre)
    return f


def brisee(B, M, P_, h=1.9, pas=2.4):   # clôture en ligne brisée, un seul poteau par angle
    up = V((0, 0, 1)); Q = []
    for p, q in zip(P_, P_[1:]):
        a, b = V((*p, 0)), V((*q, 0)); n = max(1, round((b - a).length / pas)); maille(B, M.gris_f, a + up * .1, b + up * .1, b + up * h, a + up * h); [B.barre(M.gris_f, a + up * z, b + up * z, .045) for z in (h, h * .55, .12)]; Q += [a + (b - a) * i / n for i in range(n)]
    [B.barre(M.gris_f, q, q + up * (h + .08), .08) for q in Q + [V((*P_[-1], 0))]]


def cloture(B, M, segs, g0, g1, y=-6.75, bas=()):   # clôture à l'avant, portail fermé, plots de béton et panneau d'interdiction
    [penchee(B, M, a, b) for a, b in bas]; [U.cloture(B, M, a, b, 1.9) for a, b in segs]; [B.cub(M.gris_f, x - .1, x + .1, y - .1, y + .1, 0, 2.6) for x in (g0, g1)]; BA.portail(B, M, g0 + .15, g1 - .15, y)
    F = FY(y - .06, g0); c = (g1 - g0) / 2; bf(B, M.blanc_u, F, c - .5, c + .5, 1.2, 1.9, -.03, 0); bf(B, M.rouge, F, c - .4, c + .4, 1.45, 1.65, -.05, -.03); [B.cub(M.beton, x, x + 1.2, y + .55, y + 1.1, 0, .7) for x in (g0 + .2, g1 - 1.4)]


def charbon_f(B, M, rng):   # le terril reste, repris par l'herbe et les jeunes arbres
    brisee(B, M, ((-2.2, -6.75), (1.4, -6.75), (1.4, -7.36), (5.4, -7.36), (5.4, -6.75), (6.7, -6.75)))   # contourne les pieds de la trémie
    c = herbeux('terr7', (.012, .012, .014), .53); x, y, r, h = -3.9, -1.2, 3.7, 5.8; tas(B, c, x, y, r, h, 21); tas(B, c, -5.4, -4.6, 1.7, 1.2, 4)
    for t, d in ((4.0, .55), (4.9, .72), (5.7, .5), (3.3, .8), (4.5, .3), (5.3, .9)): CO.boule(B, M, x + r * d * math.cos(t), y + r * d * math.sin(t), h * (1 - d) * 1.02 + .25, .34, rng)
    cloture(B, M, (((-6.75, -3.0), (-6.75, -6.6)), ((-6.75, -6.75), (-5.4, -6.75)), ((6.75, -6.6), (6.75, -3.4)), ((6.75, .8), (6.75, 2.8))), -5.4, -2.2, bas=(((6.75, .8), (6.75, -3.4)),))
    porte_pend(B, M, FY(3.0, -3.5), .6, 2.8, 3.0, M.t_anth); A, D = FY(-6.9, 1.6), FX(5.2, -6.9); tole_partie(B, M, A, 1.9, 2.9, 5.35, 6.75, M.t_rouil7, .45); tole_partie(B, M, D, .9, 1.9, 5.3, 6.6, M.t_rouil7, .35); tole_partie(B, M, flanc((-.2, 3.1, 2.4), (3.1, -3.2, 5.35), 1.4), 3.3, 4.4, .12, 1.25, M.t_rouil7, .25)
    E, W = FY(2.9, 3.7), FX(7.3, 2.9); [vitre(B, M, f, u, z, q, rng) for f, u, z, q in ((E, .95, 2.9, .34), (E, 2.6, 2.0, .36), (W, 1.0, 3.2, .36), (W, 1.2, 2.0, .30), (W, 3.0, 2.7, .38))]; murer(B, M, E, 2.1, 3.1, 2.6, 4.1, 3, rng); murer(B, M, W, 2.5, 3.6, 1.2, 2.4, 2, rng)
    lierre(B, M, W, .1, 4.0, 2.6, rng, 700); lierre(B, M, E, .1, 1.7, 1.9, rng, 260); lierre(B, M, FX(.5, 3.0), .1, 3.8, 3.2, rng, 520)
    debris(B, M, rng, 211, ((1.0, -1.0), (1.7, -.7), (.5, -2.0, .3), (6.0, -1.0)), ((-.9, -4.4, .4, 1.9, .95), (4.7, -2.2, -.4, 1.7, .9), (2.9, 1.2, .9, 1.5, .85)), ((2.6, .2, 1.1, 22, M.br_r), (5.4, 2.0, .7, 12, M.br_r), (-1.2, -5.9, .6, 9, M.beton)), ((1.2, -4.2, 1.2), (3.6, -.6, 1.1)))


def fer_f(B, M, rng):
    cloture(B, M, (((-6.75, 3.4), (-6.75, -6.6)), ((-6.75, -6.75), (-.2, -6.75)), ((6.3, -6.75), (6.7, -6.75)), ((6.75, -6.6), (6.75, 2.0))), -.2, 3.2, bas=(((3.2, -6.75), (6.3, -6.75)),)); planches(B, M, FY(2.2, 1.9), .9, 3.9, 3.0)
    K = FY(3.6, -6.6); porte_pend(B, M, K, .7, 3.0, 2.9, M.t_anth); A, D = FY(1.3, .8), FX(7.45, 1.3); tole_partie(B, M, A, 3.9, 5.2, 16.75, 18.1, M.t_fer7, .45); tole_partie(B, M, D, 1.0, 2.2, 16.75, 18.05, M.t_fer7, .40); tole_partie(B, M, K, 6.6, 7.5, .75, 2.0, M.t_fer7, .35); tole_partie(B, M, flanc((3.0, 2.3, 7.0), (.7, -.5, 5.0), 1.3), 1.7, 2.7, .12, 1.3, M.t_gris, .25)
    [vitre(B, M, f, u, z, q, rng) for f, u, z, q in ((A, 1.3, 15.9, .42), (A, 4.9, 15.6, .40), (D, 1.6, 15.8, .42), (D, 4.4, 15.7, .36), (K, 4.3, 3.0, .32), (K, 6.4, 2.8, .34))]; murer(B, M, D, 2.7, 3.7, 15.0, 16.6, 3, rng); bande(B, M, (-4.88, -3.5, 4.35), (-.15, -1, 0), 2.6)
    lierre(B, M, FX(6.7, 2.2), .1, 4.4, 3.6, rng, 800); lierre(B, M, K, 3.4, 6.4, 1.9, rng, 380); lierre(B, M, FY(2.2, 1.9), 4.0, 4.8, 2.6, rng, 160)
    debris(B, M, rng, 223, ((3.6, .6), (4.3, .9), (2.6, -.2, .3), (-5.9, 1.4)), ((1.5, -4.0, .5, 1.9, .95), (4.6, -1.6, -.4, 1.8, .9), (-4.0, 1.4, .3, 1.6, .85)), ((-3.2, -2.6, 1.0, 20, M.beton), (5.4, 1.2, .8, 14, M.beton), (.6, -5.4, .6, 9, M.rouille7)), ((-2.6, -5.0, 1.1), (3.0, -2.8, 1.2)))


def or_nu(B, M, rng):   # le site d'or sans sa clôture intacte
    cl, ca = BA.cl, BA.camera; BA.cl = lambda *a, **k: None; BA.camera = lambda B, M, x, y, h: camera_hs(B, M, x, y, h, x < 0)
    try: or_(B, M, rng)
    finally: BA.cl, BA.camera = cl, ca


def or_f(B, M, rng):
    planches(B, M, FY(2.6, -6.9), .8, 3.6, 3.2); bf(B, M.blanc_u, FY(-6.80, 1.2), .9, 1.9, 1.2, 1.9, -.03, 0); bf(B, M.rouge, FY(-6.80, 1.2), 1.0, 1.8, 1.45, 1.65, -.05, -.03); [B.cub(M.beton, x, x + 1.2, -6.1, -5.5, 0, .7) for x in (1.2, 2.8)]
    o = 6.75; [U.cloture(B, M, a, b, 2.2) for a, b in (((-o, -o), (-4.6, -o)), ((-.6, -o), (1.0, -o)), ((4.2, -o), (o, -o)), ((o, -o + .15), (o, o)), ((-o, o), (-o, -o + .15)))]; penchee(B, M, (-4.6, -o), (-.6, -o), .42, 2.2)
    F, G, K, R_ = FY(2.6, -6.9), FX(-2.3, 2.6), FY(3.8, -2.3), FX(1.6, 3.8); porte_pend(B, M, K, .4, 1.4, 2.15, M.gris_f); tole_partie(B, M, F, 3.65, 4.5, 2.95, 4.35, M.t_anth, .40); tole_partie(B, M, F, .7, 1.8, 5.72, 6.55, M.t_anth, .30); tole_partie(B, M, G, 2.2, 3.4, 5.72, 6.55, M.t_anth, .30); tole_partie(B, M, FY(3.6, 3.9), .1, .45, .5, 1.6, M.t_anth, 0)
    [vitre(B, M, f, u, z, q, rng) for f, u, z, q in ((F, 1.4, 5.1, .32), (F, 3.4, 5.0, .30), (G, .9, 5.1, .32), (K, 2.3, 2.0, .28), (R_, 1.0, 2.0, .30), (FY(.3, .6), .9, 1.25, .26))]; murer(B, M, R_, 1.5, 2.6, 1.5, 2.6, 2, rng); murer(B, M, K, 2.7, 3.5, 1.5, 2.6, 2, rng); bande(B, M, (-5.2, -1.65, .95), (0, -1, 0), .75)
    lierre(B, M, R_, .1, 3.0, 2.5, rng, 560); lierre(B, M, F, 3.7, 4.6, 2.5, rng, 260); lierre(B, M, FX(2.4, .3), .05, 1.35, 1.7, rng, 240)
    debris(B, M, rng, 239, ((-1.6, .9), (-.9, 1.3), (-2.4, 0, .3), (5.9, -1.6)), ((-3.9, -1.5, .4, 1.9, .95), (1.7, -1.6, -.5, 1.7, .9), (5.0, -3.6, 1.2, 1.5, .85)), ((-3.0, -3.6, 1.3, 26, M.beton), (3.4, 1.0, .7, 14, M.end_or7), (.2, -5.6, .6, 8, M.beton)), ((-1.0, -2.4, 1.2), (3.3, -4.0, 1.1)))


def zinc_f(B, M, rng):
    cloture(B, M, (((-6.75, .2), (-6.75, -6.6)), ((-6.75, -6.75), (-5.0, -6.75)), ((-1.8, -6.75), (.4, -6.75)), ((6.3, -6.75), (6.7, -6.75)), ((6.75, -6.6), (6.75, -2.7))), -5.0, -1.8, bas=(((3.0, -6.75), (6.3, -6.75)),)); porte_pend(B, M, FY(3.2, 3.0), .6, 2.8, 2.7, M.t_anth); [B.barre(M.herbe7, (1.7 + a, -4.3 + b, .3), (1.7 + a * 1.05, -4.3 + b * 1.05, 1.0), .05) for a, b in ((-1.2, .9), (-1.0, 1.1), (1.1, .8), (.6, -1.2), (1.4, 1.0), (-1.6, .2))]
    F, W, C_, D = FY(2.8, -7.1), FX(6.4, 3.2), FX(6.45, 2.6), FX(5.9, -2.0); tole_partie(B, M, F, 7.2, 8.2, 3.05, 4.5, M.t_clair, .40); tole_partie(B, M, W, 1.5, 2.6, 1.6, 3.2, M.t_zinc7, .40); tole_partie(B, M, C_, 1.0, 2.1, 12.85, 13.7, M.t_zinc7, .30); tole_partie(B, M, FY(-2.0, 3.5), 1.2, 2.1, .9, 2.2, M.t_zinc7, .35)
    [vitre(B, M, f, u, z, q, rng) for f, u, z, q in ((F, 1.1, 4.0, .36), (F, 3.5, 3.9, .34), (F, 6.4, 3.9, .36), (C_, .9, 14.3, .34), (C_, 2.9, 14.2, .34))]; murer(B, M, F, 3.9, 4.7, 3.3, 4.6, 3, rng)
    x = -4.6; bf(B, M.creux7, FY(-1.55, x), 0, .9, 2.49, 2.615, -.01, .7); B.qo(M.gris_a, [(x, -1.60, 2.5), (x + .9, -1.60, 2.5), (x + 1.02, -1.95, 1.25), (x + .10, -1.86, 1.40)], (0, -1, 0)); B.barre(M.jaune, (x + .9, -1.6, 2.5), (x + 1.25, -2.0, .95), .06)   # caillebotis arraché, pendu à la passerelle
    lierre(B, M, W, .1, 3.3, 2.8, rng, 560); lierre(B, M, D, .05, 1.6, 1.8, rng, 260); lierre(B, M, F, .1, 1.2, 2.2, rng, 200)
    debris(B, M, rng, 251, ((6.0, 1.6), (6.1, 2.4), (-6.2, -2.8, .3), (4.9, -3.4)), ((-4.6, -4.2, .4, 1.9, .95), (4.9, -5.2, .5, 1.5, .85), (.6, 1.2, -.3, 1.6, .85)), ((-3.2, -5.6, .9, 18, M.beton), (5.6, .4, .8, 14, M.beton), (-1.0, -3.4, .6, 9, M.rouille7)), ((-3.6, -3.0, 1.2), (5.4, -1.0, 1.0)))


def potasse_e(B, M, rng):
    N = SI.matieres(BASE[0])(); [setattr(N, k, v) for k, v in vars(M).items() if not hasattr(N, k)]; rouiller(N.t_vert6, .66); ferme(SI.potasse, potasse_f, ((6.2, 1.6, 2.6, .75),), ((-6.0, -4.6), (-3.2, -2.6), (-.2, -4.4), (2.9, -4.4), (2.8, .4), (.6, -.6 + 1.2), (5.9, -1.6), (4.2, -5.4), (1.3, -2.0)), lambda x, y: y < 2.4)(B, N, rng)


def potasse_f(B, M, rng):
    cloture(B, M, (((-7.0, -6.75), (-3.6, -6.75)), ((.6, -6.75), (3.4, -6.75)), ((6.7, -6.75), (6.9, -6.75)), ((6.9, -6.6), (6.9, 2.5))), 3.4, 6.7, bas=(((-3.6, -6.75), (.6, -6.75)),)); xm = -4.4 + 1.6 * .65 + 12 * .74 - .6; porte_pend(B, M, FY(2.6, xm), .5, .5 + min(2.6, (7.4 - xm) * .5), 3.0, M.t_anth)
    T = pan((-7.7, -7.1, 4.35), (1, 0, 0), (0, 3.8, 1.67)); tole_partie(B, M, T, 1.5, 2.9, 1.2, 3.0, M.toit_f, .55); tole_partie(B, M, T, 7.0, 7.9, .1, 1.5, M.toit_f, .45); tole_partie(B, M, FY(-3.9, -4.85), .5, 1.4, 6.5, 8.0, M.t_gris, .35); tole_partie(B, M, FX(-2.95, -3.9), .4, 1.2, 6.6, 7.9, M.t_gris, .30)
    W = FX(7.4, 2.6); [vitre(B, M, W, u, z, q, rng) for u, z, q in ((1.0, 2.9, .36), (2.0, 2.6, .32), (3.7, 3.0, .34))]; murer(B, M, W, 2.4, 3.4, 2.1, 3.5, 3, rng); bande(B, M, (-4.35, -3.6, 5.45), (.1, -1, 0), 2.3, .8)
    lierre(B, M, W, .1, 4.4, 2.6, rng, 760); lierre(B, M, FY(2.6, xm), .0, .45, 2.4, rng, 120); lierre(B, M, FX(2.05, -6.0), 3.6, 5.6, 1.7, rng, 240)
    debris(B, M, rng, 71, ((3.4, .6), (4.0, 1.1), (3.0, -1.2, .3), (6.2, -.4)), ((-2.4, -5.4, .4, 1.9, .95), (4.3, -3.6, -.4, 1.8, .9), (-6.0, -3.4, .3, 1.6, .85)), ((-3.9, -2.4, 1.3, 26, M.beton), (4.2, -5.4, .7, 12, M.br_r), (6.0, 1.6, .7, 12, M.br_r)), ((-.8, -4.0, 1.2), (5.2, -2.0, 1.2)))


def matieres_m(base):
    M = BA.matieres_b(base); lis = lambda n, c, r=.45, **k: S(n, c, r, bevel=0, **k)
    M.rouille7 = C.mat_metal('rou7', (.125, .052, .030), .8, bruit=.5); M.rouille7b = C.mat_metal('rou7b', (.13, .105, .09), .8, bruit=.5); M.t_rouil7 = U.mat_tole('trou7', (.17, .08, .05), salete=.4, rouille=.5); M.noir7 = lis('noi7', (.045, .047, .05), .5); M.cab_r = lis('cabr7', (.42, .045, .03), .35)
    M.t_fer7 = U.mat_tole('tfer7', (.27, .095, .06), salete=.3); M.gris_a = lis('gria7', (.17, .185, .195), .5)
    M.end_or7 = L.mat_enduit('endor7', (.58, .43, .24), (.53, .39, .21), salete=.25); M.or_b = lis('orb7', (.62, .37, .06), .4); M.blanc_a = lis('bla7', (.66, .66, .63), .5)
    M.bleu_z = lis('blz7', (.085, .145, .205), .5); M.t_zinc7 = U.mat_tole('tzi7', (.23, .31, .38), salete=.25); M.cuve_z = lis('cuz7', (.13, .235, .33), .4); M.mousse7 = U.mat_sol('mou7', (.50, .53, .55), .5, 1.0); M.eau_z = lis('eaz7', (.10, .15, .165), .1)
    M.sel_s = U.mat_sol('sels7', (.52, .50, .44), .5, .6); M.blanc_u = lis('blu7', (.46, .46, .42), .7); M.herbe7 = lis('herbe7', (.21, .22, .06), .9); M.vase7 = U.mat_sol('vase7', (.17, .15, .115), .9, 1.0); return M


EPU = {'charbon7_epu': ferme(charbon, charbon_f, ((6.2, -5.7, 2.6, .75),), ((-1.0, -5.8), (.6, -3.6), (2.6, -2.6), (5.6, .6), (6.0, -3.0), (.8, 1.2), (4.2, -6.0), (-2.6, -5.0)), lambda x, y: (x + 3.9) ** 2 + (y + 1.2) ** 2 > 14 and not (x > 3.5 and y > 2.6)),
       'fer7_epu': ferme(fer, fer_f, ((-5.4, -3.8, 3.0, .9), (5.8, -5.6, 2.4, .7)), ((-3.6, -5.2), (-1.0, -4.2), (.8, -4.6), (4.0, -3.0), (5.9, .4), (-6.0, .6), (-3.6, 1.8), (2.2, -1.0), (-6.2, -6.0)), lambda x, y: y < 2, lambda M: ENDUIT.__setitem__(0, 12.9)),
       'or7_epu': ferme(or_nu, or_f, ((-3.6, -3.4, 2.6, .8),), ((-5.8, -5.6), (-1.4, -5.0), (-5.6, -.4), (.6, -2.4), (3.0, -2.6), (5.8, -4.6), (1.6, 1.4), (6.0, 1.6), (-1.0, .6)), lambda x, y: y < 2.4),
       'zinc7_epu': ferme(zinc, zinc_f, ((-5.6, -3.4, 2.8, .85),), ((-3.8, -5.0), (-2.4, -2.8), (5.6, -5.4), (4.9, -3.0), (4.6, .8), (6.2, 1.4), (-6.2, -5.8), (-1.4, -4.0)), lambda x, y: y < 2 and (x - 1.7) ** 2 + (y + 4.3) ** 2 > 9.5, lambda M: setattr(M, 'mousse7', M.vase7)),
       'potasse7_epu': potasse_e}
LOTS = {'charbon7': (1, 1, charbon, 560), 'fer7': (1, 1, fer, 560), 'or7': (1, 1, or_, 560), 'zinc7': (1, 1, zinc, 560), 'sel7_epu': (1, 1, sel_epu, 560), **{k: (1, 1, f, 560) for k, f in EPU.items()}}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=30); ap.add_argument('--out', default='/dev/shm/g1'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); BA.LOTS.update(LOTS); base = U.matieres; BASE[0] = base; U.matieres = lambda: matieres_m(base)
    for i in (a.id.split(',') if a.id else list(LOTS)):
        try: BA.rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
