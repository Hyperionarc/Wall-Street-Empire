"""Grands sites et bâtiments de bord de mer, génération v7 : centrale nucléaire 3×3, terminal à conteneurs 2×2, capitainerie, voilerie, mine de potasse (une case = 16 m).
Usage : python3 blender_sites_v7.py [--id nucleaire7,port7,port7_x,capitainerie7,voilerie7,potasse7] [--ppc 560] [--samples 30] --out DIR   ->  u5_<id>.png / .json
port7 : quai et bande d'eau du côté −Y ; port7_x : le même terminal, mer au-delà du bord +X (cas réel de la carte du jeu), sans eau dans la parcelle."""
import argparse, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_reseau_v7 as R7
import blender_usines_v5 as U
import blender_ville_v6 as W6
import blender_mines_v6 as MI
import blender_publics_v6 as PU
import blender_bat_lib as L
from mathutils import Vector as V
S, Loc, FX, FY, bf = U.S, U.Loc, U.FX, U.FY, U.boite_f
AERO = [33.5]


# ------------------------------------------------------------------------------------------------ centrale nucléaire
def coque(nom, c):   # béton de coque : teinte continue, coulures verticales de pluie, reprises de levée horizontales (pas de joint de placage)
    m = S(nom, c, .85, bevel=0); nt = m.node_tree; N, K = nt.nodes, nt.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); q = p.inputs['Base Color']; [K.remove(k) for k in list(q.links)]
    g = N.new('ShaderNodeNewGeometry'); sc = lambda v: (lambda n: (K.new(g.outputs['Position'], n.inputs[0]), n.inputs[1].__setattr__('default_value', v), n.outputs[0])[-1])(vm())
    def vm(): n = N.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; return n
    def bruit(v, d): n = N.new('ShaderNodeTexNoise'); K.new(sc(v), n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = d; return n.outputs['Fac']
    def f(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b)): K.new(x, n.inputs[i]) if hasattr(x, 'node') else setattr(n.inputs[i], 'default_value', x)
        return n.outputs[0]
    k = f('ADD', .64, f('MULTIPLY', bruit((.9, .9, .035), 5), .42)); k = f('ADD', k, f('MULTIPLY', bruit((.13, .13, .10), 3), .30)); s = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], s.inputs[0]); k = f('SUBTRACT', k, f('MULTIPLY', f('LESS_THAN', f('FLOORED_MODULO', s.outputs[2], 3.0), .10), .20))
    v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = c; K.new(k, v.inputs['Scale']); K.new(v.outputs[0], q); return m


def tour_aero(B, M, cx, cy, R, H):   # aéroréfrigérant : coque de béton en hyperbole sur poteaux croisés, bassin au pied, viroles visibles
    f = lambda z: R * math.sqrt(1 + ((z - .75 * H) / ((.56 if z < .75 * H else .34) * H)) ** 2) / math.sqrt(1 + (.75 / .56) ** 2); N, hp = 40, 3.6
    for i in range(N):
        t0, t1 = 6.2832 * i / N, 6.2832 * (i + .5) / N; r = f(0) + .15
        for t in (t1, 2 * t0 - t1): B.barre(M.beton, (cx + r * math.cos(t0), cy + r * math.sin(t0), 0), (cx + f(hp) * math.cos(t), cy + f(hp) * math.sin(t), hp), .36)
    B.cyl(M.beton, cx, cy, 0, .5, f(0) + .7, 48); B.cyl(M.eau, cx, cy, .5, .55, f(0) + .35, 48); B.cyl(M.noir, cx, cy, .55, 3.6, f(4) * .80, 40)
    B.lathe(M.coque7, cx, cy, [(f(z), z) for z in [hp + (H - hp) * k / 26 for k in range(27)]], 144, closed=False); B.lathe(M.coque7, cx, cy, [(f(hp), hp), (f(hp) + .3, hp), (f(hp) + .3, hp + .8), (f(hp + .8), hp + .8)], 72, closed=False)
    B.lathe(M.coque7, cx, cy, [(f(H) - .02, H - 1.1), (f(H) + .38, H - 1.0), (f(H) + .38, H), (f(H) - .3, H)] + [(f(H - 1.2 * k) - .3, H - 1.2 * k) for k in range(1, 11)], 144, closed=False); B.cyl(M.noir, cx, cy, H - 11.6, H - 11.5, f(H - 11.6) - .28, 72); B.fum.append((cx, cy, H, f(H) * .8))
    for k in range(int(H / 3) - 1):   # échelle de visite à crinoline
        z = 4.6 + 3 * k; a = -1.15
        if z + 3 < H: [B.barre(M.gris_f, (cx + (f(z) + .25) * math.cos(a + s), cy + (f(z) + .25) * math.sin(a + s), z), (cx + (f(z + 3) + .25) * math.cos(a + s), cy + (f(z + 3) + .25) * math.sin(a + s), z + 3), .10) for s in (-.04, .04)]


def reacteur(B, M, cx, cy, R, h):   # enceinte de confinement : cylindre précontraint, contreforts, coupole, sas matériel
    B.cyl(M.coque7, cx, cy, 0, h, R, 56); B.lathe(M.coque7, cx, cy, [(R * math.cos(t), h + R * .58 * math.sin(t)) for t in [math.pi / 2 * k / 9 * .999 for k in range(10)]], 56, closed=False); B.cyl(M.beton_c, cx, cy, h - .5, h + .15, R + .22, 56); [B.cyl(M.beton_c, cx, cy, z, z + .16, R + .07, 56) for z in (h * .36, h * .68)]
    for a in (-2.3, -.9, .5, 1.9): d = V((math.cos(a), math.sin(a), 0)); B.barre(M.beton_c, V((cx, cy, 0)) + d * (R + .12), V((cx, cy, h)) + d * (R + .12), .8)
    B.cyl(M.galva, cx, cy, h + R * .58 - .05, h + R * .58 + .5, .5, 14); B.barre(M.gris_f, (cx, cy, h + R * .58), (cx, cy, h + R * .58 + 2.6), .10)


def nucleaire(B, M, rng, H=None):   # deux tranches de 900 MW en réduction : aéroréfrigérants, enceintes, salle des machines, canal d'amenée et station de pompage, poste, double clôture
    a, H = 24.0, H or AERO[0]; U.sol_plat(B, M.gaz7, -a, a, -a, a, 0); U.sol_plat(B, M.gravier, -23.0, 18.3, -22.9, -20.9, .012); U.sol_plat(B, M.enrobe, -22.2, 17.6, -20.6, -16.4, .014); U.sol_plat(B, M.dalle, -22.4, 17.6, -16.4, 2.4, .012); U.sol_plat(B, M.enrobe, -2.0, 3.4, -24, -20.4, .02); [U.bande(B, M.pb, x, x + 1.6, -18.55, -18.42) for x in range(-21, 5, 3)]
    tour_aero(B, M, -12.2, 12.1, 10.9, H); tour_aero(B, M, 11.5, 12.1, 10.9, H)
    # îlot nucléaire : deux enceintes, bâtiments auxiliaires, cheminée de ventilation
    for x in (-16.6, -4.6): reacteur(B, M, x, -3.4, 4.5, 15.5)
    x0, x1, y0, y1, h = -11.9, -9.2, -7.4, -.2, 11.0; U.murs(B, M, M.beton_c, x0, x1, y0, y1, h, M.beton, 1.0); U.plat(B, M, M.beton_c, x0, x1, y0, y1, h, .5); U.chem_acier(B, M, -10.5, -1.6, 32.0, .7, h - .4, fumee=False)
    for x in (-21.9, .2): U.murs(B, M, M.beton_c, x, x + (.9 if x < 0 else 4.2), -7.0, .6, 8.2, M.beton, 1.0); U.plat(B, M, M.beton_c, x, x + (.9 if x < 0 else 4.2), -7.0, .6, 8.2, .4)
    U.cta(B, M, 1.6, -4.6, 8.2, 2.2, 1.4, 1.2); [B.cyl(M.inox, 6.2, y, 0, 4.4, 1.05, 24) for y in (-5.8, -3.2)]; [B.lathe(M.inox, 6.2, y, [(1.05, 4.4), (.6, 4.8), (.02, 4.95)], 24, closed=False) for y in (-5.8, -3.2)]
    # salle des machines
    x0, x1, y0, y1, h = -21.8, 8.2, -15.6, -8.0, 9.0; A, D = FY(y0, x0), FX(x1, y0); W = x1 - x0; U.murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.2); U.pignon(B, M, M.t_clair, x0, x1, y0, y1, h, 1.3, 'x', M.toit_f, sky=8); bf(B, M.t_bleu, A, 0, W, h - 1.7, h - .1, -.08, 0); bf(B, M.t_bleu, D, 0, y1 - y0, h - 1.7, h - .1, -.08, 0)
    U.vitrage_atelier(B, M, A, .8, W - .8, 5.0, 6.7, rng, -.03, None, .9, .9); U.bandeau_fen(B, M, D, .8, 6.8, 5.0, 6.7, rng, 1.4, M.v_shed); [U.rideau(B, M, A, u, u + 3.6, 4.2, M.t_bleu, .02) for u in (4.0, 19.4)]; [U.porte(B, M, A, u, 1.0, 2.2, M.t_anth) for u in (10.4, 27.4)]
    [U.conduite(B, M.galva, [(x + s, -5.0, 9.6), (x + s, -9.6, 9.6)], .28) for x in (-16.6, -4.6) for s in (-.8, .8)]   # tuyauteries de vapeur, de l'enceinte à la turbine
    # poste électrique
    U.sol_plat(B, M.gravier, 9.4, 17.9, -16.0, -4.4, .02)
    for X in (11.7, 15.9):
        T = R7.transfo(B, M, X, -13.4)
        for i in range(3):
            u = X - 1.1 + 1.1 * i; p = V((u, -5.8, 9.0)); q = V((u, -7.0, 8.7)); R7.isolateur(B, M.verre7, p, q, .17, 6, .4); y = -9.4; R7.chassis(B, M, u, y, 2.0); R7.isolateur(B, M.porc7, (u, y, 2.1), (u, y, 4.0), .19, 7, .5, M.galva); R7.fil(B, M.cuivre7, q, (u, y, 4.1), .1, .07); R7.fil(B, M.cuivre7, (u, y, 4.1), T[i], -.1, .07)
    R7.portique(B, M, (9.9, 13.8, 17.6), -5.6, 9.7); B.cub(M.beton, 13.62, 13.98, -15.6, -11.6, 0, 4.2)
    # canal d'amenée et station de pompage
    cx0, cx1 = 19.5, 22.7; U.sol_plat(B, M.eau, cx0, cx1, -24, -3.4, .06); [B.cub(M.beton, x, x + .4, -24, -3.0, 0, .5) for x in (cx0 - .4, cx1)]; B.cub(M.beton, cx0 - .4, cx1 + .4, -3.4, -3.0, 0, .5); U.murs(B, M, M.beton_c, 19.2, 23.0, -3.0, 1.0, 5.0, M.beton, .8); U.plat(B, M, M.beton_c, 19.2, 23.0, -3.0, 1.0, 5.0, .4); F = FY(-3.0, 19.2)
    [bf(B, M.noir, F, .5 + 1.05 * i, 1.35 + 1.05 * i, 0, 2.0, -.03, 0) for i in range(3)]; [[bf(B, M.galva, F, .55 + 1.05 * i + .13 * k, .59 + 1.05 * i + .13 * k, .05, 2.0, -.10, -.04) for k in range(7)] for i in range(3)]; B.cub(M.galva, 19.1, 23.1, -4.1, -3.0, 2.15, 2.27); U.garde(B, M.jaune, 19.1, 23.1, -4.1, -3.0, 2.27, 1.0, False); U.bandeau_fen(B, M, FX(23.0, -3.0), .5, 3.5, 2.8, 3.9, rng, 1.3)
    [B.barre(M.jaune, (x, -3.8, 2.27), (x, -3.8, 5.4), .16) for x in (19.6, 22.6)]; B.barre(M.jaune, (19.4, -3.8, 5.4), (22.8, -3.8, 5.4), .24); B.cub(M.gris_f, 20.8, 21.4, -4.05, -3.55, 4.7, 5.3)   # portique du dégrilleur
    # accès : poste de garde, barrières, parking ; double clôture tout autour
    gx = 4.0; B.cub(M.enduit, gx, gx + 3.4, -22.7, -20.9, 0, 2.9); B.cub(M.t_anth, gx - .3, gx + 3.7, -23.0, -20.6, 2.9, 3.12); bf(B, M.v_sombre, FY(-22.7, gx), .3, 3.1, 1.1, 2.3, -.05, 0); bf(B, M.v_sombre, FX(gx + 3.4, -22.7), .3, 1.5, 1.1, 2.3, -.05, 0)
    for y in (-23.3, -21.2): B.cub(M.gris_f, 3.55, 3.9, y - .2, y + .2, 0, 1.05); [B.barre(M.blanc if i % 2 else M.rouge, (3.6 - .92 * i, y, .95), (3.6 - .92 * (i + 1), y, .95), .12) for i in range(6)]
    n = 6; U.sol_plat(B, M.enrobe, 7.9, 18.0, -20.8, -16.3, .016); [U.bande(B, M.pb, 8.1 + 1.95 * k - .05, 8.1 + 1.95 * k + .05, -20.7, -16.9) for k in range(6)]; [U.voiture(B, M, 9.1 + 1.95 * k, -18.8, rng.choice((1, 3)), rng) for k in (0, 1, 3, 4)]
    R7.grillage(B, M, [(-2.2, -23.6), (-23.6, -23.6), (-23.6, 23.6), (23.6, 23.6), (23.6, -23.6), (23.1, -23.6)], 2.8, (0, 3)); R7.grillage(B, M, [(7.6, -23.6), (19.0, -23.6), (19.0, -4.2)], 2.8, (0, 1)); R7.grillage(B, M, [(-2.2, -21.0), (-22.8, -21.0), (-22.8, .2)], 2.4, (0,)); R7.grillage(B, M, [(7.6, -21.0), (18.3, -21.0), (18.3, -.6)], 2.4, (0, 1))
    for x, y in ((-22.9, -22.3), (-12.0, -22.3), (-3.0, -22.3), (13.0, -22.3), (18.65, -14), (18.65, -5)): B.barre(M.galva, (x, y, 0), (x, y, 6.4), .16); B.cub(M.blanc, x - .3, x + .3, y - .14, y + .14, 6.4, 6.62)


# ------------------------------------------------------------------------------------------------ terminal à conteneurs
def portique_quai(B, M, x, e, leve, c, k=0):   # portique de quai : portail sur rails, flèche au-dessus de l'eau, haubans, chariot, cabine, palonnier
    y0, y1, w, hz, gz = e + 1.5, e + 8.2, 3.7, 14.6, 1.3; J = M.rouge7
    for s in (-1, 1):
        for y in (y0, y1): B.barre(J, (x + s * w, y, gz), (x + s * w, y, hz), .72); [B.cub(M.gris_f, x + s * w + d - .38, x + s * w + d + .38, y - .3, y + .3, .12, .85) for d in (-.55, .55)]; B.cub(J, x + s * w - 1.0, x + s * w + 1.0, y - .34, y + .34, .8, 1.4)
        B.barre(J, (x + s * w, y0, 8.6), (x + s * w, y1, 8.6), .6); B.barre(J, (x + s * w, y0, 8.6), (x + s * w, y1, hz), .3); B.barre(J, (x + s * w, y0, hz), (x + s * w, y1, hz), .62)
        B.barre(J, (x + s * w, y0, hz), (x + s * 1.3, y0, hz + 6.6), .42); B.barre(J, (x + s * w, y1, hz), (x + s * 1.3, y0, hz + 6.6), .28)
    for y in (y0, y1): B.barre(J, (x - w, y, 8.6), (x + w, y, 8.6), .6); B.barre(J, (x - w, y, hz), (x + w, y, hz), .7); B.barre(J, (x - w, y, gz + .3), (x + w, y, gz + .3), .5) if y == y1 else None
    B.barre(J, (x - 1.5, y0, hz + 6.6), (x + 1.5, y0, hz + 6.6), .45); zz, ch = hz + .75, e + .6; Lf = 13.0; an = math.radians(74) if leve else 0; F = lambda t, s, dz=0: V((x + s, ch - t * math.cos(an) - dz * math.sin(an) * 0, zz + t * math.sin(an) + dz))
    for s in (-1.25, 1.25):
        B.barre(J, (x + s, e + 13.4, zz), (x + s, ch, zz), .52); B.barre(J, F(0, s), F(Lf, s), .48); up = V((0, math.sin(an), math.cos(an))) * 1.1
        [B.barre(J, F(Lf * i / 8, s) + (up if i % 2 else V((0, 0, 0))), F(Lf * (i + 1) / 8, s) + (V((0, 0, 0)) if i % 2 else up), .13) for i in range(8)]; B.barre(J, F(Lf / 8, s) + up, F(Lf * 7 / 8, s) + up, .16)
        top = V((x + s, y0, hz + 6.6)); B.barre(M.gris_f, top, V((x + s, e + 12.6, zz + .2)), .14)
        if not leve: [B.barre(M.gris_f, top, F(t, s, .2), .13) for t in (6.4, 12.0)]
        else: B.barre(M.gris_f, top, F(7.4, s), .13)
    [B.barre(J, F(t, -1.25), F(t, 1.25), .3) for t in (4.4, 8.8, 13.0)]; [B.barre(J, (x - 1.25, y, zz), (x + 1.25, y, zz), .3) for y in (e + 4.6, e + 10.6, e + 13.4)]
    B.cub(M.t_clair, x - 1.7, x + 1.7, e + 9.6, e + 13.0, zz + .3, zz + 2.7); B.cub(M.gris_f, x - 1.8, x + 1.8, e + 9.5, e + 13.1, zz + 2.7, zz + 2.85)
    B.cub(M.gris_f, x - 1.5, x + 1.5, c - 1.1, c + 1.1, zz + .28, zz + .8); B.cub(M.blanc, x + .3, x + 1.9, c + 1.2, c + 2.7, zz - 2.3, zz - .3); B.cub(M.v_sombre, x + .26, x + 1.94, c + 1.15, c + 2.1, zz - 1.8, zz - .75)
    zb = 7.2 if not leve else 11.2; [B.barre(M.noir, (x + a, c + b, zz), (x + a * 1.5, c + b, zb + .4), .06) for a in (-1.2, 1.2) for b in (-.7, .7)]; B.cub(M.jaune, x - 3.0, x + 3.0, c - 1.1, c + 1.1, zb + .1, zb + .42)
    if not leve: U.conteneur(B, M, x - 3.05, c, 0, zb - 2.55, k)
    [B.barre(M.galva, (x + w + .52, y1 + d, 1.4), (x + w + .52, y1 + d, hz + .3), .08) for d in (-.24, .24)]; [B.barre(M.galva, (x + w + .52, y1 - .24, 1.7 + .5 * i), (x + w + .52, y1 + .24, 1.7 + .5 * i), .05) for i in range(26)]   # échelle d'accès sur le pied arrière


def cavalier(B, M, x, y, k):   # chariot cavalier : portique sur pneus qui enjambe une rangée et porte un conteneur
    J = M.vert_c7
    for s in (-1, 1):
        B.barre(J, (x - 3.2, y + s * 1.95, .95), (x + 3.2, y + s * 1.95, .95), .5); [Loc(B, x + u, y + s * 1.95, 0).roue(M.noir, 0, 0, .62, .42, M.galva) for u in (-2.7, -1.0, 1.0, 2.7)]; [B.barre(J, (x + u, y + s * 1.95, 1.0), (x + u, y + s * 1.95, 9.4), .42) for u in (-2.6, 2.6)]; B.barre(J, (x - 3.0, y + s * 1.95, 9.4), (x + 3.0, y + s * 1.95, 9.4), .5)
    [B.barre(J, (x + u, y - 1.95, 9.4), (x + u, y + 1.95, 9.4), .46) for u in (-2.6, 0, 2.6)]; B.cub(M.gris_f, x - 2.4, x - .4, y - 1.4, y + 1.4, 9.6, 10.7); B.cub(M.blanc, x + 2.0, x + 3.4, y - 2.5, y - 1.2, 8.2, 9.9); B.cub(M.v_sombre, x + 2.3, x + 3.44, y - 2.54, y - 1.16, 8.6, 9.6)
    B.cub(M.jaune, x - 3.0, x + 3.0, y - 1.1, y + 1.1, 6.1, 6.4); [B.barre(M.noir, (x + u, y + v, 6.4), (x + u, y + v, 9.3), .06) for u in (-2, 2) for v in (-.8, .8)]; U.conteneur(B, M, x - 3.05, y, 0, 3.5, k)


def lisses(B, M, pts, h):   # clôture de fond à lisses pleines : sur fond transparent, un fil de moins d'un pixel ou une maille prendrait la couleur de l'objet voisin (la grue rouge)
    for a, b in zip(pts, pts[1:]): a, b, up = V((*a, 0)), V((*b, 0)), V((0, 0, 1)); n = max(1, round((b - a).length / 2.4)); [B.barre(M.gris_f, a + (b - a) * i / n, a + (b - a) * i / n + up * (h + .08), .11) for i in range(n + 1)]; [B.barre(M.gris_f, a + up * h * t, b + up * h * t, .10) for t in (.08, .36, .68, 1)]


def port(eau):
    def f(B, M, rng):   # terminal à conteneurs 2×2 : quai, deux portiques, piles, chariot cavalier, voie des camions, bureaux et portail
        a = 16.0; e = -10.6 if eau else -15.7; q0 = e if eau else -a; U.sol_plat(B, M.dalle, -a, a, q0, a, 0)
        if eau:   # l'eau est 1,3 m sous le quai ; son bord projeté tombe exactement sur le bord de la case
            h = 1.3; d = h * 1.2247; B.qo(M.eau_m7, [(-a - d, -a + d, -h), (a - d, -a + d, -h), (a - d, e, -h), (-a - d, e, -h)], (0, 0, 1)); B.qo(M.eau_m7, [(-a - d, e, -h), (-a, e, -h), (-a, e + d, -h), (-a - d, e + d, -h)], (0, 0, 1)); B.qo(M.beton, [(-a, e, -h), (a - d, e, -h), (a, e, 0), (-a, e, 0)], (0, -1, 0)); B.qo(M.beton, [(-a, e, -h), (-a, e + d, -h), (-a, e + d, 0), (-a, e, 0)], (-1, 0, 0)); B.qo(M.algue7, [(-a, e - .01, -h), (a - d, e - .01, -h), (a - d * .73, e - .01, -h + .35), (-a, e - .01, -h + .35)], (0, -1, 0))
            for x in range(-14, 16, 4): B.cub(M.noir, x - .35, x + .35, e - .38, e, -1.15, -.1)
        B.cub(M.beton_c, -a, a, e, e + .7, 0, .16); U.bande(B, M.pj, -a, a, e + .95, e + 1.1); [B.cub(M.acier, -a, a, y - .05, y + .05, 0, .05) for y in (e + 1.5, e + 8.2)]; [(B.cyl(M.gris_f, x, e + .35, .16, .55, .17, 12), B.cyl(M.gris_f, x, e + .35, .55, .68, .27, 12)) for x in range(-14, 16, 4)]
        portique_quai(B, M, -8.4, e, False, e + 4.9, 4); portique_quai(B, M, 8.4, e, True, e + 4.9, 2)
        [U.bande(B, M.pb, x, x + 1.4, e + 6.3, e + 6.42) for x in range(-15, 15, 3)]; U.camion(B, M, -12.2, e + 4.9, 0, M.cont[0], M.caisses[0], 6.2); U.camion(B, M, 2.6, e + 4.9, 0, M.cont[1], M.caisses[3], 6.2)
        yb = e + 10.6 if eau else e + 11.0; n = int((14.6 - yb) / 2.62) + 1   # piles : deux conteneurs bout à bout, allée, une travée devant les bureaux
        for i in range(2):
            for j in range(n):
                if eau is False and j == 4: continue
                for k in range(rng.choice((2, 3, 3, 4) if j > 1 else (1, 2, 2, 3))): U.conteneur(B, M, -15.3 + 6.3 * i, yb + 2.62 * j, 0, 2.6 * k, rng.randrange(5))
        for j in range(2): [U.conteneur(B, M, 4.6, yb + 2.62 * 2 * j, 0, 2.6 * k, rng.randrange(5)) for k in range(2 - j)]
        cavalier(B, M, 7.7, yb + 5.24, 3)
        U.sol_plat(B, M.enrobe, -2.2, 3.4, yb - 1.4, a, .012); [U.bande(B, M.pb, .5, .62, y, y + 1.6) for y in [yb + 3 * k for k in range(6)] if y < 14.6]; U.camion(B, M, 2.0, 14.4, 3, M.cont[3], M.caisses[4], 6.2) if not eau else None
        U.bureaux(B, M, rng, 5.0, 14.4, 10.6 if eau else 9.8, 15.0, 2, M.t_clair, 3.2, True, M.memb_c)
        # portail au fond, côté rue : guérite et barrière
        B.cub(M.enduit, 3.6, 4.7, 13.4, 15.2, 0, 2.7); B.cub(M.t_anth, 3.4, 4.9, 13.2, 15.4, 2.7, 2.88); [B.barre(M.blanc if i % 2 else M.rouge, (3.4 - .9 * i, 15.3, 1.0), (3.4 - .9 * (i + 1), 15.3, 1.0), .12) for i in range(6)]
        (R7.grillage(B, M, [(3.6, 15.8), (15.8, 15.8), (15.8, e + 9.4)], 2.4, (1,)) if eau else lisses(B, M, [(3.6, 15.8), (15.8, 15.8), (15.8, e + 9.4)], 2.4)); R7.grillage(B, M, [(-2.4, 15.8), (-15.8, 15.8), (-15.8, e + 9.4)], 2.4)
        for x, y in ((3.9, yb - 1.0), (-15.4, yb - 1.2), (15.3, 5.2 if eau else 4.6)): B.barre(M.galva, (x, y, 0), (x, y, 17.0), .26); [B.cub(M.blanc, x + d - .35, x + d + .35, y - .22, y + .22, 16.9, 17.15) for d in (-.6, .6)]
        R7.passant(B, M, -2.0, e + 2.4, 60, M.jaune, M.bas7[0], rng); R7.passant(B, M, 11.6, e + 9.6, 160, M.orange7, M.bas7[1], rng)
        if not eau:   # tourné d'un quart de tour : le quai passe du côté +X
            for sl in B.g.values(): sl['v'][:] = [(-y, x, z) for x, y, z in sl['v']]
    return f


# ------------------------------------------------------------------------------------------------ port de plaisance
def voilier(B, M, x, y, r, l, coque, z=1.55):   # voilier de croisière sur ber : carène à quille, roof, mât haubané, voile ferlée sous taud
    q = Loc(B, x, y, r); b = l * .165; n = 16; sec = []
    for i in range(n + 1):
        t = i / n; u = -l / 2 + l * t; w = b * (.70 + .30 * math.sin(min(1, t / .45) * math.pi / 2)) * (1 - max(0, (t - .45) / .55) ** 2.1) + .02; fr = z + 1.28 + .34 * t ** 2.2; fo = z + .55 * max(0, (t - .62) / .38) ** 2 * 1.5 + .22 * max(0, (.25 - t) / .25)
        sec.append([V(q.p(u + (.28 * t ** 6 if k in (0, 8) else 0), s * w * a, fo + (fr - fo) * h)) for k, (s, a, h) in enumerate(((-1, 1, 1), (-1, .97, .62), (-1, .82, .30), (-1, .45, .07), (1, 0, 0), (1, .45, .07), (1, .82, .30), (1, .97, .62), (1, 1, 1)))])
    for i, (P, Q) in enumerate(zip(sec, sec[1:])):
        c = sum(P + Q, V((0, 0, 0))) / 18 + V((0, 0, .3)); [B.qo(M.antif7 if 1 < k < 6 else coque, [P[k], Q[k], Q[k + 1], P[k + 1]], (P[k] + Q[k + 1]) / 2 - c, True) for k in range(8)]; B.qo(M.teck7 if i < 5 else M.pont7, [P[0], Q[0], Q[8], P[8]], (0, 0, 1)); B.barre(M.blanc, P[0], Q[0], .06); B.barre(M.blanc, P[8], Q[8], .06)
    B.qo(coque, sec[0], V(q.p(-1, 0, 0)) - V(q.p(0, 0, 0))); q.profil(M.antif7, [(-.75, z + .15), (.85, z + .15), (.55, z - 1.05), (-.55, z - 1.05)], -.09, .09); q.box(M.antif7, -.75, .7, -.17, .17, z - 1.25, z - 1.02); q.profil(M.antif7, [(-l * .44, z + .3), (-l * .38, z + .3), (-l * .40, z - .7), (-l * .435, z - .7)], -.05, .05)
    d = z + 1.30; q.profil(M.blanc, [(-l * .12, d), (l * .24, d + .06), (l * .14, d + .46), (-l * .12, d + .56)], -b * .52, b * .52); q.box(M.v_sombre, -l * .08, l * .11, -b * .53, b * .53, d + .20, d + .37); q.box(M.gris_f, -l * .121, -l * .115, -.3, .3, d + .05, d + .5); [q.box(M.blanc, -l * .40, -l * .14, s * b * .62 - .07, s * b * .62 + .07, d - .02, d + .26) for s in (-1, 1)]
    mu, hm = l * .06, l * 1.12; m0 = q.p(mu, 0, d + .4); B.cyl(M.alu7, m0[0], m0[1], d + .4, d + hm, .075, 10); B.barre(M.alu7, q.p(mu, 0, d + 1.25), q.p(-l * .34, 0, d + 1.2), .12); U.cylh(B, M.bleu5, q.p(mu - .15, 0, d + 1.42), q.p(-l * .33, 0, d + 1.36), .15, 10)
    for zz in (.45, .72): B.barre(M.alu7, q.p(mu, -b * .42, d + hm * zz), q.p(mu, b * .42, d + hm * zz), .05)
    top = q.p(mu, 0, d + hm - .1); [B.barre(M.gris_f, top, p, .025) for p in (q.p(l * .5, 0, d + .3), q.p(-l * .49, 0, d))]
    for s in (-1, 1): p = [q.p(mu, s * b * .95, d), q.p(mu, s * b * .42, d + hm * .45), q.p(mu, s * b * .42, d + hm * .72), top]; [B.barre(M.gris_f, i, j, .025) for i, j in zip(p, p[1:])]
    B.barre(M.blanc, q.p(l * .5, 0, d + .35), V(q.p(mu, 0, d + hm - .5)).lerp(V(q.p(l * .5, 0, d + .35)), .1), .10); [B.barre(M.galva, q.p(u, s * w, d), q.p(u, s * w, d + .62), .035) for u, w in ((-l * .46, b * .66), (-l * .2, b * .93), (l * .2, b * .9), (l * .38, b * .55)) for s in (-1, 1)]
    for s in (-1, 1): p = [q.p(-l * .46, s * b * .66, d + .6), q.p(-l * .2, s * b * .93, d + .6), q.p(l * .2, s * b * .9, d + .62), q.p(l * .38, s * b * .55, d + .66), q.p(l * .5, 0, d + .8)]; [B.barre(M.galva, i, j, .028) for i, j in zip(p, p[1:])]
    J = M.bleu5; [q.box(J, -l * .3, l * .3, s * b * .9 - .07, s * b * .9 + .07, .08, .22) for s in (-1, 1)]   # ber : longerons, traverses, chandelles à patins
    for u in (-l * .26, 0, l * .26): q.box(J, u - .08, u + .08, -b, b, .08, .22); [(B.barre(J, q.p(u, s * b * .9, .15), q.p(u, s * b * .72, z + .30), .10), q.box(M.noir, u - .16, u + .16, min(s * b * .62, s * b * .84), max(s * b * .62, s * b * .84), z + .22, z + .36)) for s in (-1, 1)] if u else None
    q.box(M.bois5, -.6, .6, -.22, .22, .2, z - 1.23)


def parasol(B, M, x, y, z, m, r=1.35):
    B.cyl(M.bois5, x, y, z, z + 2.45, .04, 8); N = 8; P = [(x + r * math.cos(6.2832 * i / N + .39), y + r * math.sin(6.2832 * i / N + .39), z + 2.0) for i in range(N)]
    for i in range(N): B.qo(m, [P[i], P[(i + 1) % N], (x, y, z + 2.5)], (0, 0, 1)); B.qo(m, [P[i], P[(i + 1) % N], (P[(i + 1) % N][0], P[(i + 1) % N][1], z + 1.84), (P[i][0], P[i][1], z + 1.84)], (P[i][0] - x, P[i][1] - y, 0))
    B.cyl(M.beton_c, x, y, z, z + .1, .28, 14)


def table(B, M, x, y, z):   # guéridon et quatre chaises
    B.cyl(M.blanc, x, y, z + .70, z + .74, .42, 18); B.cyl(M.gris_f, x, y, z, z + .70, .04, 8)
    for a in range(4):
        dx, dy = ((.72, 0), (0, .72), (-.72, 0), (0, -.72))[a]; B.cub(M.bois7, x + dx - .2, x + dx + .2, y + dy - .2, y + dy + .2, z + .42, z + .47); [B.barre(M.gris_f, (x + dx + p, y + dy + q, z), (x + dx + p, y + dy + q, z + .42), .03) for p in (-.17, .17) for q in (-.17, .17)]
        B.cub(M.bois7, x + dx + (.17 if dx > 0 else -.2), x + dx + (.2 if dx > 0 else -.17), y - .2, y + .2, z + .5, z + .86) if dx else B.cub(M.bois7, x - .2, x + .2, y + dy + (.17 if dy > 0 else -.2), y + dy + (.2 if dy > 0 else -.17), z + .5, z + .86)


def oyats(B, M, rng, x0, x1, y0, y1, n):   # graminées de dune en massif
    B.cub(M.sable7, x0, x1, y0, y1, 0, .08); [R7.touffe(B, M.oyat7, rng.uniform(x0 + .15, x1 - .15), rng.uniform(y0 + .15, y1 - .15), rng.uniform(.5, .95), rng, 12, .12) for _ in range(n)]


def sol_marina(B, M):   # terre-plein de dalles claires, joint au ras du trottoir voisin
    U.sol_plat(B, M.trot, -8, 8, -8, 8, 0)


def capitainerie(B, M, rng):   # capitainerie : socle de bois clair et de verre, terrasse publique, vigie vitrée en retrait, mât de signaux
    sol_marina(B, M); x0, x1, y0, y1, h = -6.6, 3.4, -.8, 6.4, 3.5; A, D = FY(y0, x0), FX(x1, y0); W, Q = x1 - x0, y1 - y0; bl = M.blanc
    U.murs(B, M, M.cedre7, x0, x1, y0, y1, h, M.beton_c, .25)
    for F, a, b, n in ((A, 3.4, 9.6, 5), (D, .6, 3.4, 2)):   # grandes baies
        bf(B, M.gris_f, F, a - .08, b + .08, .1, 2.86, -.05, 0); [bf(B, M.verre if i % 2 else M.vit_ciel, F, a + (b - a) * i / n + .05, a + (b - a) * (i + 1) / n - .05, .18, 2.78, -.08, 0) for i in range(n)]
    U.porte(B, M, A, 1.8, 1.1, 2.4, M.v_allumee, False); bf(B, bl, A, 1.18, 1.24, .2, 2.5, -.03, 0); [bf(B, M.verre, D, 4.4 + 1.2 * i, 5.2 + 1.2 * i, 1.2, 2.4, -.05, 0) for i in range(2)]
    B.cub(bl, x0 - .35, x1 + .35, y0 - .95, y1 + .35, h, h + .34); B.cub(M.lames7, x0 - .15, x1 + .15, y0 - .75, y1 + .15, h + .34, h + .40)   # dalle débordante et platelage de la terrasse haute
    gx = [(x0 - .2, y0 - .8), (x1 + .2, y0 - .8), (x1 + .2, 5.7)]; G = FY(y0 - .8, x0); bf(B, M.bleu5, G, 1.7, 8.7, h + .46, h + 1.32, -.10, -.04); PU.lettres(B, M, G, 5.2, h + .62, 'CAPITAINERIE', .54, -.11)
    for p, q in zip(gx, gx[1:]): a, b = V((*p, h + .40)), V((*q, h + .40)); u = V((0, 0, 1)); B.qo(M.verre_c7, [a, b, b + u * .95, a + u * .95], (b - a).cross(u)); B.barre(bl, a + u, b + u, .07); n = round((b - a).length / 1.3); [B.barre(bl, a + (b - a) * i / n, a + (b - a) * i / n + u, .05) for i in range(n + 1)]
    vx0, vx1, vy0, vy1, z = -5.6, -1.0, 1.2, 5.6, h + .40; B.cub(M.cedre7, vx0, vx1, vy0, vy1, z, z + .95)   # vigie
    for F, w in ((FY(vy0, vx0), vx1 - vx0), (FX(vx1, vy0), vy1 - vy0)):
        bf(B, M.vit_ciel, F, 0, w, z + .95, z + 2.75, -.01, 0); n = 4; [bf(B, bl, F, max(0, w * i / n - .05), min(w, w * i / n + .05), z + .95, z + 2.75, -.07, 0) for i in range(n + 1)]; bf(B, bl, F, 0, w, z + .9, z + 1.02, -.08, 0)
    B.cub(M.zinc5, vx0 - .85, vx1 + .85, vy0 - .85, vy1 + .85, z + 2.75, z + 2.97); B.cub(M.lames7, vx0 - .8, vx1 + .8, vy0 - .8, vy1 + .8, z + 2.70, z + 2.76)
    mx, my, mz = -3.3, 3.4, z + 2.97; B.cyl(bl, mx, my, mz, mz + 3.4, .06, 8); B.barre(bl, (mx - 1.1, my, mz + 2.4), (mx + 1.1, my, mz + 2.4), .06); [(B.barre(M.noir, (mx + d, my, mz + 2.4), (mx + d, my, mz + 2.75), .03), B.sphere(M.noir, mx + d, my, mz + 2.8, .09, 8)) for d in (-1.0, 1.0)]; B.barre(M.gris_f, (mx - 1.5, my + .8, mz), (mx - 1.5, my + .8, mz + 1.6), .05); B.cub(bl, mx - 2.1, mx - .9, my + .74, my + .86, mz + 1.5, mz + 1.62)   # anémomètre, antenne radar
    for i in range(12): B.cub(M.lames7, x1 + .40, x1 + 1.55, 1.0 + .40 * i, 1.4 + .40 * i, .30 * i + .22, .30 * i + .30)
    [B.barre(M.gris_f, (x1 + s, 1.0, .12), (x1 + s, 5.8, 3.74), .14) for s in (.45, 1.5)]; B.barre(bl, (x1 + 1.5, 1.0, 1.2), (x1 + 1.5, 5.8, 4.8), .06); [B.barre(bl, (x1 + 1.5, 1.0 + 1.2 * k, .22 + .9 * k), (x1 + 1.5, 1.0 + 1.2 * k, 1.2 + .9 * k), .05) for k in range(5)]; B.cub(M.lames7, x1 + .15, x1 + 1.55, 5.8, 6.7, 3.74, 3.90); [B.barre(M.gris_f, (x1 + 1.45, y, 0), (x1 + 1.45, y, 3.74), .10) for y in (5.9, 6.6)]   # escalier extérieur
    B.cub(M.lames7, -6.8, 3.6, -5.2, -.85, 0, .22); [B.cub(M.bois5, -6.8, 3.6, y, y + .03, .22, .225) for y in [-5.1 + .3 * k for k in range(14)]]; [(table(B, M, x, y, .22), parasol(B, M, x + .02, y, .22, m)) for x, y, m in ((-4.9, -3.2, M.toc7), (-1.4, -3.5, M.bleu_v7), (2.0, -3.1, M.toc7))]
    oyats(B, M, rng, -7.5, -.4, -7.2, -6.2, 60); oyats(B, M, rng, 6.0, 7.4, 2.0, 7.2, 50)
    B.cyl(bl, 5.6, -5.4, 0, 1.15, .06, 8); F = FY(-5.45, 5.6); [B.barre(M.orange7 if i % 4 else bl, (5.6 + .34 * math.cos(6.2832 * i / 16), -5.5, 1.35 + .34 * math.sin(6.2832 * i / 16)), (5.6 + .34 * math.cos(6.2832 * (i + 1) / 16), -5.5, 1.35 + .34 * math.sin(6.2832 * (i + 1) / 16)), .11) for i in range(16)]; B.cub(bl, 5.18, 6.02, -5.44, -5.38, .9, 1.8)   # bouée de sauvetage
    PU.banc(B, M, 1.6, -7.0, 0); R7.passant(B, M, 4.6, -3.4, 200, M.vet7[2], M.bas7[3], rng); R7.passant(B, M, -4.6, -1.5, 90, M.vet7[0], M.bas7[2], rng); R7.passant(B, M, 1.6, 1.4, -60, M.blanc, M.bas7[0], rng, z0=h + .4); R7.passant(B, M, 5.4, -1.8, 120, M.vet7[7], M.bas7[1], rng, jupe=True)


def voilerie(B, M, rng):   # voilerie et atelier : halle de bois à grande porte ouverte, voile étalée sur la table de coupe, voilier sur ber, râtelier de kayaks
    sol_marina(B, M); x0, x1, y0, y1, h = -7.2, 1.6, .2, 7.0, 4.9; A, D = FY(y0, x0), FX(x1, y0); W, Q = x1 - x0, y1 - y0; m = M.bleu_l7
    B.cub(M.dalle, x0, x1, y0, y1, 0, .06); B.cub(M.lames5, x0 + .2, x1 - .2, y1 - .2, y1, 0, h); B.cub(M.lames5, x0, x0 + .2, y0 + .2, y1, 0, h); [B.barre(M.bois7, (x0 + .3, y0 + 1.2 + 1.9 * i, 0), (x0 + .3, y0 + 1.2 + 1.9 * i, h), .18) for i in range(4)]
    B.cub(m, x1 - .2, x1, y0, y1, 0, h); a, b, d = 1.0, 6.6, 4.1; B.cub(m, x0, x0 + a, y0, y0 + .2, 0, h); B.cub(m, x0 + b, x1 - .2, y0, y0 + .2, 0, h); B.cub(m, x0 + a, x0 + b, y0, y0 + .2, d, h); U.pignon(B, M, m, x0, x1, y0, y1, h, 1.7, 'y', M.zinc5, faitage=False) ; [bf(B, M.blanc, A, *k, -.06, 0) for k in ((a - .14, a, 0, d + .14), (b, b + .14, 0, d + .14), (a - .14, b + .14, d, d + .14))]
    for i, u in ((0, a - 2.55), (1, b + .05)):   # vantaux coulissants ouverts sur leur rail
        if i: bf(B, M.blanc, A, u + .1, u + 2.05, .1, d, -.16, -.08); [bf(B, M.bleu5, A, u + .1 + .16, u + 1.89, z, z + .1, -.2, -.16) for z in (.3, 2.0, 3.8)]; B.barre(M.bleu5, A.p(u + .3, .4, -.18), A.p(u + 1.85, 1.95, -.18), .09); B.barre(M.bleu5, A.p(u + .3, 2.15, -.18), A.p(u + 1.85, 3.75, -.18), .09)
    B.barre(M.gris_f, A.p(a - .2, d + .22, -.12), A.p(W - .05, d + .22, -.12), .09)
    B.cub(M.lampe, -5.6, -5.4, 1.2, 5.8, h - .35, h - .28); B.cub(M.lampe, -2.2, -2.0, 1.2, 5.8, h - .35, h - .28); B.cub(M.bois7, -5.8, -.9, 1.5, 3.7, .78, .88); [B.cub(M.bois7, x, x + .12, y, y + .12, 0, .78) for x in (-5.7, -3.4, -1.1) for y in (1.6, 3.5)]; B.qo(M.toile7, [(-5.6, 1.6, .90), (-1.3, 1.55, .90), (-2.4, 3.6, .90), (-4.9, 3.5, .90)], (0, 0, 1)); [B.cub(M.rouge7, -4.9 + .9 * k, -4.4 + .9 * k, 1.8, 2.6, .905, .91) for k in range(2)]
    B.qo(M.toile7, [(-6.6, 6.3, .8), (-3.0, 6.3, .8), (-5.9, 6.3, 4.6)], (0, -1, 0)); [U.cylh(B, c, (-2.6, 6.2 - .02, .5 + .5 * k), (-.2, 6.2, .5 + .5 * k), .2, 12) for k, c in enumerate((M.toile7, M.bleu5, M.rouge7, M.toile7))]   # voiles suspendues et rouleaux de toile
    U.vitrage_atelier(B, M, D, .8, 3.0, 1.2, 3.0, rng, -.03, M.blanc); U.vitrage_atelier(B, M, D, 3.8, 6.0, 1.2, 3.0, rng, -.03, M.blanc); B.cub(M.beton_c, x0 + a, x0 + b, -.5, .2, 0, .05)
    voilier(B, M, 4.9, -.6, 3, 8.6, M.blanc, 1.55); sx, sy = 3.0, .6; B.barre(M.alu7, (2.95, 1.5, 0), (3.62, 1.5, 2.95), .05); B.barre(M.alu7, (2.95, 1.9, 0), (3.62, 1.9, 2.95), .05); [B.barre(M.alu7, (2.95 + .067 * k, 1.5, .295 * k), (2.95 + .067 * k, 1.9, .295 * k), .035) for k in range(1, 10)]   # échelle d'accès
    for x in (-6.9, -3.5): B.barre(M.bois5, (x, -5.0, 0), (x, -5.0, 2.25), .12); [B.barre(M.bois5, (x, -5.0, z), (x, -5.85, z + .06), .09) for z in (.45, 1.05, 1.65, 2.2)]; B.barre(M.bois5, (x, -4.4, 0), (x, -5.0, 1.6), .09); B.cub(M.beton, x - .2, x + .2, -5.9, -4.3, 0, .08)
    B.barre(M.bois5, (-6.9, -5.0, 2.1), (-3.5, -5.0, 2.1), .08)
    for z, c in zip((.74, 1.34, 1.94, 2.5), (M.jaune, M.rouge7, M.bleu_v7, M.vert_c7)): R7.anneaux(B, c, (-7.5, -5.45, z), (-2.9, -5.45, z), [(.01, 0), (.10, .06), (.20, .22), (.25, .5), (.20, .78), (.10, .94), (.01, 1)], 12); B.cub(M.noir, -5.6, -4.8, -5.62, -5.28, z + .19, z + .255)   # kayaks
    B.cub(M.bois7, -1.6, .4, -3.2, -2.5, .72, .80); [B.barre(M.bois7, (x, y, 0), (x, y, .72), .08) for x in (-1.5, .3) for y in (-3.1, -2.6)]; B.cub(M.rouge7, -1.4, -.9, -3.0, -2.7, .80, 1.05); B.cyl(M.galva, -.2, -2.85, .80, 1.02, .12, 10); [B.cyl(c, .9 + .32 * k, -2.7, 0, .36, .14, 12) for k, c in enumerate((M.bleu5, M.blanc, M.rouge7))]   # établi, pots de peinture
    R7.passant(B, M, -3.6, .95, 90, M.vet7[2], M.bas7[0], rng, tab=M.tab7[1]); R7.passant(B, M, 1.9, -4.3, 120, M.vet7[1], M.bas7[3], rng); R7.passant(B, M, -.8, -2.1, -90, M.vet7[3], M.bas7[1], rng); oyats(B, M, rng, -7.4, -3.4, -7.4, -6.7, 34)
    for x in (-.6, 5.4): [B.barre(M.bois5, (x, -6.2 + s * .35, 0), (x, -6.2, .85), .08) for s in (-1, 1)]; B.barre(M.bois5, (x, -6.6, .85), (x, -5.8, .85), .12)   # mât en réparation sur tréteaux
    U.cylh(B, M.alu7, (-1.6, -6.2, 1.0), (7.2, -6.2, 1.0), .11, 10); [B.barre(M.alu7, (x, -6.75, 1.0), (x, -5.65, 1.0), .05) for x in (2.2, 4.6)]


# ------------------------------------------------------------------------------------------------ mine de potasse
def chargement(B, m, x, y, r, l):   # minerai en dôme dans la benne
    q = Loc(B, x, y, r); n = 3; P = [[(.12, -1.12, 2.74), (.12, 1.12, 2.74)]]
    for k in range(n): u = .9 + (l - 1.8) * k / (n - 1); P.append([(u, 0, 3.32 - .12 * (k % 2))])
    E = [(l - .12, -1.12, 2.74), (l - .12, 1.12, 2.74)]; c = [p[0] for p in P[1:]]; W = lambda p: q.p(*p)
    B.qo(m, [W(P[0][0]), W(P[0][1]), W(c[0])], (0, 0, 1)); B.qo(m, [W(E[0]), W(E[1]), W(c[-1])], (0, 0, 1))
    for s in (-1, 1):
        lo = [(.12, s * 1.12, 2.74)] + [((c[i][0] + c[i + 1][0]) / 2, s * 1.12, 2.74) for i in range(n - 1)] + [(l - .12, s * 1.12, 2.74)]
        for i in range(n): B.qo(m, [W(lo[i]), W(lo[i + 1]), W(c[i])], (0, 0, 1))
        for i in range(n - 1): B.qo(m, [W(c[i]), W(c[i + 1]), W(lo[i + 1])], (0, 0, 1))


def potasse(B, M, rng):   # mine de potasse : chevalement à molettes et câbles, machine d'extraction, convoyeur capoté, tas rose sous halle ouverte, camion chargé
    m = MI.m_(M, 'potasse7', (.56, .25, .185), .3); M.mineral[2] = m; MI.site(B, M, MI.m_(M, 'potasses7', (.315, .245, .195)), 71, None, .05, 84, False); U.sol_plat(B, M.dalle, -7.2, -.9, 1.0, 7.0, .09); U.sol_plat(B, M.enr_rep, 3.4, 7.2, -7.3, 2.0, .10)
    MI.chevalement(B, M, -4.4, 4.2, 12.0, M.t_vert6, 0, 1.6); xm = -4.4 + 1.6 * .65 + 12 * .74; MI.bati(B, M, rng, xm - .6, 7.4, 2.6, 7.2, 4.2, M.br_r, M.toit, 1.3, 'y')
    # halle de stockage, ouverte devant et à droite
    x0, x1, y0, y1, h = -7.2, 2.2, -6.4, -.2, 4.4; ym = (y0 + y1) / 2; [(B.barre(M.gris_f, (x, y, 0), (x, y, h), .26), B.cub(M.beton, x - .32, x + .32, y - .32, y + .32, 0, .3)) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, y1)]; B.cub(M.beton, x0 + .15, x1 - .15, y1 - .3, y1 - .05, 0, 2.2); B.cub(M.beton, x0 + .02, x0 + .28, y0 + .4, y1 - .3, 0, 2.2)
    for x in (x0, (x0 + x1) / 2, x1): [B.barre(M.gris_f, (x, y, h), (x, ym, h + 1.5), .2) for y in (y0 - .4, y1 + .4)]; B.barre(M.gris_f, (x, y0, h), (x, y1, h), .16); B.barre(M.gris_f, (x, ym, h), (x, ym, h + 1.4), .12)
    [B.plaque_haut(M.toit_f, M.gris_f, [(x0 - .5, y, h - .05), (x1 + .5, y, h - .05), (x1 + .5, ym, h + 1.62), (x0 - .5, ym, h + 1.62)], .12) for y in (y0 - .7, y1 + .7)]; [B.barre(M.gris_f, (x0, y, h), (x1, y, h), .18) for y in (y0, y1)]
    MI.tas(B, m, -4.2, -3.6, 3.1, 3.5, 8); MI.tas(B, m, -.6, -3.7, 2.7, 2.7, 5); MI.tapis(B, M, (-4.4, 3.4, 9.3), (-3.9, -2.4, 7.9), 1.0, (.42,), M.t_vert6, True); B.cub(M.t_gris, -4.85, -2.95, -3.9, -2.3, 5.4, 8.7); B.cub(M.gris_f, -4.95, -2.85, -4.0, -2.2, 8.7, 8.85)   # convoyeur et tête de jetée au faîtage
    U.camion(B, M, 5.4, -7.0, 1, M.t_gris, M.caisses[3], 5.6, 'benne'); chargement(B, m, 5.4, -7.0, 1, 5.6); q = Loc(B, 5.4, -7.0, 1); [q.box(M.noir, 5.6 + 2.45, 5.6 + 2.6, s * 1.42 - .06, s * 1.42 + .06, 1.75, 2.45) for s in (-1, 1)]; [q.box(M.jaune, -.06, -.02, s * .95 - .2, s * .95 + .2, .72, .9) for s in (-1, 1)]; R7.passant(B, M, 3.2, -1.8, -60, M.jaune, M.bas7[0], rng)


# ------------------------------------------------------------------------------------------------ puits de pétrole, puits de gaz, phosphate
def decale(B, dessin, o, k=1.0, dz=0.0, pente=0.0, axe=0.0):   # pose un engin dessiné autour de `o` (x, y) : échelle k, altitude dz, tangage `pente` (radians) dans la direction `axe`
    n0 = {q: len(sl['v']) for q, sl in B.g.items()}; dessin(); ux, uy, c, s_ = math.cos(axe), math.sin(axe), math.cos(pente), math.sin(pente)
    for q, sl in B.g.items():
        for i in range(n0.get(q, 0), len(sl['v'])):
            x, y, z = sl['v'][i]; x, y, z = (x - o[0]) * k, (y - o[1]) * k, z * k; a, b = x * ux + y * uy, -x * uy + y * ux; a, z = a * c - z * s_, a * s_ + z * c; sl['v'][i] = (o[0] + a * ux - b * uy, o[1] + a * uy + b * ux, z + dz)


def plaque_xz(B, m, pts, y0, y1):   # tôle verticale découpée dans le plan x-z, épaisseur y0..y1
    P = [V((x, 0, z)) for x, z in pts]; c = sum(P, V((0, 0, 0))) / len(P)
    for y, s_ in ((y0, -1), (y1, 1)): [B.qo(m, [V((a.x, y, a.z)), V((b.x, y, b.z)), V((c.x, y, c.z))], (0, s_, 0)) for a, b in zip(P, P[1:] + P[:1])]
    for a, b in zip(P, P[1:] + P[:1]): d = b - a; n = V((d.z, 0, -d.x)); n = n if n.dot((a + b) / 2 - c) > 0 else -n; B.qo(m, [V((a.x, y0, a.z)), V((b.x, y0, b.z)), V((b.x, y1, b.z)), V((a.x, y1, a.z))], n)


def pompe(B, M, xp, y, zp, g):   # chevalet de pompage : balancier, tête de cheval, chevalet, manivelles à contrepoids, bielles, réducteur, moteur ; tige polie à l'aplomb du puits
    R, an = 4.5, math.radians(9); f = lambda u, w: (xp + u * math.cos(an) + w * math.sin(an), zp - u * math.sin(an) + w * math.cos(an)); W = lambda u, w, v=0: V((f(u, w)[0], y + v, f(u, w)[1]))
    B.cub(M.beton, xp - 5.4, xp + 6.0, y - 1.25, y + 1.25, 0, .28); [B.cub(g, xp - 2.2, xp + 5.6, y + s_ * .85 - .14, y + s_ * .85 + .14, .28, .62) for s_ in (-1, 1)]; [B.cub(g, xp + u - .1, xp + u + .1, y - .85, y + .85, .32, .58) for u in (-2.0, .6, 2.2, 3.8, 5.4)]
    for s_ in (-1, 1):
        for u in (-1.7, 1.5): B.barre(g, (xp + u, y + s_ * .95, .6), (xp + (.12 if u > 0 else -.12), y + s_ * .30, zp - .25), .24)
        for t in (.33, .64): a, b = V((xp - 1.7, y + s_ * .95, .6)).lerp(V((xp - .12, y + s_ * .30, zp - .25)), t), V((xp + 1.5, y + s_ * .95, .6)).lerp(V((xp + .12, y + s_ * .30, zp - .25)), t); B.barre(g, a, b, .13)
    B.cub(g, xp - .45, xp + .45, y - .42, y + .42, zp - .42, zp - .2); U.cylh(B, M.galva, (xp, y - .45, zp), (xp, y + .45, zp), .17, 14)
    for w0, w1, e in ((.12, .22, .26), (.62, .72, .26), (.22, .62, .07)): plaque_xz(B, g, [f(-3.55, w0), f(3.3, w0), f(3.3, w1), f(-3.55, w1)], y - e, y + e)   # balancier en I
    arc = [(-R * math.cos(t), R * math.sin(t)) for t in [math.radians(-19 + 38 * i / 10) + an for i in range(11)]]; Q = lambda u, w: (xp + u, zp + w); plaque_xz(B, M.or_p7, [Q(*p) for p in arc] + [f(-3.35, 1.05), f(-3.35, -.25)], y - .24, y + .24)   # tête de cheval : arc centré sur l'axe
    xw = xp - R - .04; [B.barre(M.noir, (xw, y + v, zp + R * .10), (xw, y + v, 2.55), .05) for v in (-.14, .14)]; B.cub(M.galva, xw - .16, xw + .16, y - .26, y + .26, 2.4, 2.58); B.barre(M.inox, (xw, y, 2.4), (xw, y, 1.4), .08)
    B.cyl(M.rouge7, xw, y, .28, .75, .34, 16); B.cyl(M.rouge7, xw, y, .75, 1.35, .19, 14); [B.cyl(M.rouge7, xw, y, z, z + .1, .32, 16) for z in (.72, 1.3)]; B.barre(M.rouge7, (xw - .7, y, 1.02), (xw + .7, y, 1.02), .16); U.cylh(B, M.jaune, (xw + .45, y - .42, 1.02), (xw + .45, y - .36, 1.02), .2, 14); B.barre(M.jaune, (xw + .45, y - .4, 1.02), (xw + .45, y, 1.02), .05)
    xg, zg = xp + 3.15, 2.15; B.cub(M.gris_f, xg - .75, xg + .85, y - .5, y + .5, .62, 2.6); U.cylh(B, M.galva, (xg, y - .85, zg), (xg, y + .85, zg), .14, 12); am = math.radians(205); pin = (xg + .95 * math.cos(am), zg + .95 * math.sin(am))
    for s_ in (-1, 1):   # manivelles, contrepoids en éventail, bielles
        c, d = math.cos(am), math.sin(am); q = lambda a, b: (xg + a * c - b * d, zg + a * d + b * c); y0, y1 = sorted((y + s_ * .66, y + s_ * .80)); plaque_xz(B, M.gris_f, [q(-.3, -.22), q(1.75, -.2), q(1.75, .2), q(-.3, .22)], y0, y1)
        y0, y1 = sorted((y + s_ * .80, y + s_ * 1.06)); plaque_xz(B, M.jaune, [q(1.0, -.85), q(1.45, -.72), q(1.75, -.38), q(1.85, 0), q(1.75, .38), q(1.45, .72), q(1.0, .85), q(.85, .3), q(.85, -.3)], y0, y1); B.barre(g, (pin[0], y + s_ * 1.12, pin[1]), W(3.15, .1, s_ * .62), .17)
    B.barre(g, W(3.15, .1, -.7), W(3.15, .1, .7), .26); B.cub(M.t_bleu, xp + 4.55, xp + 5.5, y - .45, y + .45, .62, 1.45); U.cylh(B, M.bleu5, (xp + 4.5, y - .62, 1.3), (xp + 5.55, y - .62, 1.3), .01, 6); y0 = y - .78; plaque_xz(B, M.jaune, [(xg - .1, 1.5), (xg + .1, 2.7), (xg + .6, 2.75), (xp + 5.3, 1.6), (xp + 5.3, .75), (xp + 4.7, .75), (xg + .3, 1.35)], y0 + .1, y0 + .24)   # carter de courroie


def torchere(B, M, x, y, h, feu=True):   # torchère fine à haubans, petite flamme à la tête
    B.cub(M.beton, x - .4, x + .4, y - .4, y + .4, 0, .25); B.cyl(M.galva, x, y, .25, h, .10, 12); B.cyl(M.gris_f, x, y, h - .7, h, .16, 14); U.cylh(B, M.gris_f, (x + .3, y - .9, .75), (x + .3, y + .1, .75), .3, 14)
    if feu: B.lathe(M.flamme7, x + .05, y, [(.02, h - .05), (.17, h + .16), (.20, h + .36), (.13, h + .72), (.02, h + 1.15)], 12, closed=False)


def bac7(B, M, x, y, r, h, m):   # bac de stockage soudé : viroles, toit conique, évent
    B.cyl(M.beton_c, x, y, 0, .3, r + .22, 40); B.cyl(m, x, y, .3, h, r, 48); B.frustum(m, x, y, h, h + .42, r + .05, .2, 48); [B.cyl(m, x, y, z, z + .05, r + .035, 48) for z in (h * .36, h * .68, h - .12)]; B.cyl(M.galva, x, y, h + .35, h + .8, .12, 10); B.cyl(M.galva, x, y, h + .8, h + .88, .22, 12); U.cylh(B, M.galva, (x, y - r - .25, .8), (x, y - r + .1, .8), .13, 12)


def petrole(B, M, rng):   # puits de pétrole : chevalet de pompage, réchauffeur, deux bacs dans leur cuvette, poste de chargement avec camion-citerne, torchère
    vide = getattr(M, 'vide', False); MI.site(B, M, MI.m_(M, 'petrol7s', (.36, .315, .245), .35, .8), 139, None, .04, 84, False); U.sol_plat(B, M.enr_rep, -6.5, 6.5, -6.3, -3.3, .10); U.sol_plat(B, M.dalle, -3.6, 1.4, -6.2, -3.5, .115); [U.sol_plat(B, M.pj, *k, .125) for k in ((-3.6, 1.4, -6.2, -6.1), (-3.6, 1.4, -3.6, -3.5), (-3.6, -3.5, -6.2, -3.6), (1.3, 1.4, -6.2, -3.6))]
    pompe(B, M, -2.0, 4.6, 6.0, M.vert_p); y = 4.6
    x0, x1, y0, y1 = 4.35, 7.0, 1.0, 6.5; [B.cub(M.beton_c, *k, 0, .75) for k in ((x0, x1, y0, y0 + .18), (x0, x1, y1 - .18, y1), (x0, x0 + .18, y0 + .18, y1 - .18), (x1 - .18, x1, y0 + .18, y1 - .18))]; U.sol_plat(B, M.dalle, x0 + .18, x1 - .18, y0 + .18, y1 - .18, .10)
    bac7(B, M, 5.68, 2.4, 1.12, 3.7, M.creme7); bac7(B, M, 5.68, 5.0, 1.12, 3.7, M.creme7); U.echelle(B, M.jaune, 5.68, 1.22, .3, 3.8); U.garde(B, M.jaune, 5.15, 6.2, 1.45, 2.3, 3.8, .8, False)
    for z in (.62,): U.cylh(B, M.galva, (-6.2, .9, 1.5), (-2.6, .9, 1.5), .78, 28, .4); [B.cub(M.beton, x - .2, x + .2, .25, 1.55, 0, .95) for x in (-5.4, -3.4)]; B.cyl(M.galva, -5.4, .9, 2.2, 4.6, .17, 14); B.cyl(M.galva, -5.4, .9, 4.6, 4.7, .3, 14); B.cyl(M.galva, -3.6, .9, 2.2, 2.6, .2, 12); [B.cyl(M.galva, x, .9, 1.45, 1.55, .8, 4) for x in ()]
    U.conduite(B, M.vert_c7, [(-6.5, 4.0, 1.02), (-6.9, 3.2, .5), (-6.9, .9, .5), (-6.3, .9, 1.4)], .11); U.conduite(B, M.vert_c7, [(-2.4, .9, 1.3), (-1.4, .9, .45), (3.4, .9, .45), (3.4, 2.4, .95), (4.7, 2.4, .95)], .11); U.conduite(B, M.vert_c7, [(5.2, 1.4, .95), (5.2, .3, .95), (5.2, -1.2, .45), (-.9, -1.2, .45), (-.9, -2.9, .45)], .11); [B.cub(M.beton_c, x - .12, x + .12, y_ - .18, y_ + .18, 0, .34) for x, y_ in ((.6, .9), (2.6, .9), (.8, -1.2), (3.2, -1.2))]; vanne(B, M, 1.6, .9, .45); vanne(B, M, 2.2, -1.2, .45); U.conduite(B, M.galva, [(-5.4, -.0, 1.2), (-5.4, -.9, .4), (-6.5, -1.4, .4)], .08)
    torchere(B, M, -6.8, -1.6, 7.6, not vide)
    # bras de chargement
    B.cub(M.beton, -1.3, -.5, -3.3, -2.6, 0, .2); B.cyl(M.galva, -.9, -2.95, .2, 4.5, .12, 12); U.conduite(B, M.galva, [(-.9, -2.95, 4.45), (-.9, -4.75, 4.45), (-.9, -4.75, 3.75)], .09); B.barre(M.noir, (-.9, -4.75, 3.8), (-.9, -4.75, 3.3), .13); B.cub(M.galva, -3.0, -1.5, -3.35, -2.5, 2.9, 3.0); U.garde(B, M.jaune, -3.0, -1.5, -3.35, -2.5, 3.0, .95, False); [B.barre(M.galva, (x, y_, 0), (x, y_, 2.9), .1) for x in (-2.95, -1.55) for y_ in (-3.3, -2.55)]
    for i in range(9): B.cub(M.galva, -3.0 - .28 * (9 - i), -3.0 - .28 * (8 - i), -3.3, -2.6, .32 * i + .2, .32 * i + .26)
    [B.barre(M.galva, (-5.5, y_, .1), (-3.0, y_, 2.95), .09) for y_ in (-3.3, -2.6)]; B.barre(M.jaune, (-5.5, -3.3, 1.05), (-3.0, -3.3, 3.95), .05)
    U.camion(B, M, -4.6, -4.9, 0, M.blanc, M.caisses[0], 6.2, 'citerne'); R7.passant(B, M, -2.2, -2.95, -90, M.orange7, M.bas7[1], rng, z0=3.0); R7.passant(B, M, 2.3, -.1, 150, M.jaune, M.bas7[0], rng)
    B.cub(M.t_gris, 4.6, 6.2, -.9, -.2, .05, 1.9); [bf(B, M.gris_f, FY(-.9, 4.6), u, u + .03, .15, 1.8, -.02, 0) for u in (.53, 1.06)]; B.cub(M.rouge7, 3.0, 3.4, -2.5, -2.2, .1, 1.1)   # armoire électrique, coffre d'extincteurs


def tete_gaz(B, M, x, y):   # tête de puits de gaz : cuvelage, vannes maîtresses, croix, brides et volants
    if getattr(M, 'vide', False):   # puits obturé : cuvelage coupé court, bride pleine boulonnée, plaque
        B.cub(M.beton, x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0, .3); B.cyl(M.rouge7, x, y, .3, 1.15, .36, 18); B.cyl(M.galva, x, y, 1.15, 1.35, .62, 24); [B.cyl(M.gris_f, x + .5 * math.cos(6.2832 * i / 8), y + .5 * math.sin(6.2832 * i / 8), 1.35, 1.45, .07, 6) for i in range(8)]; B.cub(M.jaune, x - .28, x + .28, y - .42, y - .38, .55, .95); return
    B.cub(M.beton, x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0, .3); B.cyl(M.rouge7, x, y, .3, 1.0, .42, 18); B.cyl(M.rouge7, x, y, 1.0, 3.7, .2, 16); [B.cyl(M.galva, x, y, z, z + .13, .4, 18) for z in (.95, 1.5, 2.05, 2.75, 3.35)]; [B.cub(M.rouge7, x - .3, x + .3, y - .3, y + .3, z, z + .36) for z in (1.63, 2.18, 2.9)]; B.cyl(M.jaune, x, y, 3.7, 3.95, .28, 14)
    for z in (1.8, 2.36): U.cylh(B, M.jaune, (x, y - .62, z), (x, y - .56, z), .27, 16); B.barre(M.galva, (x, y - .6, z), (x, y, z), .07)
    for s_ in (-1, 1): U.cylh(B, M.rouge7, (x, y, 3.08), (x + s_ * .95, y, 3.08), .13, 12); U.cylh(B, M.galva, (x + s_ * .92, y, 3.08), (x + s_ * 1.0, y, 3.08), .26, 14); U.cylh(B, M.jaune, (x + s_ * .6, y - .42, 3.08), (x + s_ * .6, y - .36, 3.08), .22, 14); B.barre(M.galva, (x + s_ * .6, y - .4, 3.08), (x + s_ * .6, y, 3.08), .05)


def vanne(B, M, x, y, z):   # vanne à volant sur conduite jaune
    B.cub(M.gris_f, x - .16, x + .16, y - .16, y + .16, z - .2, z + .22); B.barre(M.galva, (x, y, z), (x, y, z + .55), .05); B.cyl(M.rouge7, x, y, z + .53, z + .58, .2, 14)


def gaz(B, M, rng):   # puits de gaz : deux têtes de puits, séparateurs, colonne de déshydratation, sphère de stockage, réseau jaune, local de commande
    MI.site(B, M, MI.m_(M, 'gaz7s', (.45, .42, .37), .3, .9), 149, None, .03, 84, False); J = M.jaune; U.sol_plat(B, M.enr_rep, 1.6, 5.6, -7.2, -3.4, .10); U.sol_plat(B, M.dalle, -4.0, 7.1, -2.6, 6.9, .09)
    for y in (5.2, 1.6): tete_gaz(B, M, -5.7, y)
    cx, cy, r, zc = 4.0, 3.6, 2.75, 4.5; B.lathe(M.blanc_g7, cx, cy, [(max(.01, r * math.sin(math.pi * i / 24)), zc - r * math.cos(math.pi * i / 24)) for i in range(25)], 56, closed=False); N = 10   # sphère sur béquilles
    for i in range(N): a, b = 6.2832 * (i + .5) / N, 6.2832 * (i + 1.5) / N; P = lambda t, z, q=r: V((cx + q * math.cos(t), cy + q * math.sin(t), z)); B.barre(M.blanc_g7, P(a, .1), P(a, zc + .1), .3); B.cyl(M.beton_c, *P(a, 0)[:2], 0, .35, .32, 12); B.barre(M.gris_f, P(a, .6), P(b, 2.9), .06); B.barre(M.gris_f, P(b, .6), P(a, 2.9), .06)
    B.cyl(M.galva, cx, cy, zc + r - .02, zc + r + .1, .95, 24); C_ = [V((cx + .9 * math.cos(6.2832 * i / 12), cy + .9 * math.sin(6.2832 * i / 12), zc + r + .1)) for i in range(12)]; [(B.barre(J, a, a + V((0, 0, .9)), .05), B.barre(J, a + V((0, 0, .9)), b + V((0, 0, .9)), .05)) for a, b in zip(C_, C_[1:] + C_[:1])]; B.cyl(M.rouge7, cx, cy, zc + r, zc + r + .7, .16, 12)
    for i in range(14):   # escalier hélicoïdal le long de la sphère
        t0, t1 = -2.5 + .105 * i, -2.5 + .105 * (i + 1); z0, z1 = .2 + .50 * i, .2 + .50 * (i + 1); q = lambda z: max(1.0, math.sqrt(max(0, r * r - (z - zc) ** 2)) if z > zc else r) + .5; a, b = P(t0, z0, q(z0)), P(t1, z1, q(z1)); B.barre(M.galva, a, b, .2); B.barre(J, a + V((0, 0, .95)), b + V((0, 0, .95)), .05); B.barre(J, a, a + V((0, 0, .95)), .04)
    for y in (5.7, 3.5): U.cylh(B, M.blanc_g7, (-3.1, y, 1.65), (.2, y, 1.65), .74, 28, .4); [B.cub(M.beton_c, x - .18, x + .18, y - .6, y + .6, 0, 1.05) for x in (-2.4, -.5)]; B.cyl(M.galva, -1.5, y, 2.3, 2.9, .16, 12); [U.cylh(B, M.gris_f, (x, y, 1.65), (x + .06, y, 1.65), .765, 28) for x in (-2.95, 0)]
    B.cyl(M.beton_c, -1.4, .4, 0, .35, .95, 24); B.cyl(M.blanc_g7, -1.4, .4, .35, 7.4, .58, 28); B.lathe(M.blanc_g7, -1.4, .4, [(.58, 7.4), (.42, 7.72), (.05, 7.9)], 28, closed=False); [B.cyl(M.galva, -1.4, .4, z, z + .1, .72, 24) for z in (2.2, 4.0, 5.8)]; U.echelle(B, J, -1.4, -.62, .4, 6.6); B.cyl(M.galva, -1.4, .4, 6.55, 6.65, 1.05, 24); K = [V((-1.4 + 1.0 * math.cos(6.2832 * i / 12), .4 + 1.0 * math.sin(6.2832 * i / 12), 6.65)) for i in range(12)]; [(B.barre(J, a, a + V((0, 0, .9)), .05), B.barre(J, a + V((0, 0, .9)), b + V((0, 0, .9)), .05), B.barre(J, a + V((0, 0, .45)), b + V((0, 0, .45)), .035)) for a, b in zip(K, K[1:] + K[:1])]
    # réseau jaune
    vide = getattr(M, 'vide', False); vide or U.conduite(B, J, [(-4.7, 5.2, 3.08), (-4.1, 5.2, 3.08), (-4.1, 5.2, 1.65), (-3.2, 5.7, 1.65)], .14); vide or U.conduite(B, J, [(-4.7, 1.6, 3.08), (-4.1, 1.6, 3.08), (-4.1, 1.6, 1.65), (-3.9, 3.5, 1.65), (-3.2, 3.5, 1.65)], .14); U.conduite(B, J, [(.3, 5.7, 1.65), (.9, 5.7, 1.65), (.9, 3.5, 1.65), (.3, 3.5, 1.65)], .14); U.conduite(B, J, [(.9, 3.5, 1.65), (.9, .4, 1.65), (-.8, .4, 1.65)], .14)
    U.conduite(B, J, [(-1.4, -.2, 1.0), (-1.4, -1.6, 1.0), (4.0, -1.6, 1.0), (4.0, 1.0, 1.0), (4.0, 3.0, 1.0), (4.0, 3.6, 1.8)], .16); U.conduite(B, J, [(.6, -1.6, 1.0), (.6, -2.2, 1.0), (.6, -2.2, .6), (6.6, -2.2, .6), (6.6, -3.0, .6), (6.6, -3.0, -.1)], .16); U.conduite(B, J, [(2.2, -1.6, 1.0), (2.2, -2.2, .6)], .13); [vanne(B, M, *k) for k in ((-.4, -1.6, 1.0), (1.5, -1.6, 1.0), (3.2, -1.6, 1.0), (1.4, -2.2, .6), (3.4, -2.2, .6), (5.2, -2.2, .6))]; [B.cub(M.beton_c, x - .12, x + .12, -1.75, -1.45, 0, .86) for x in (-1.0, .9, 2.7)]; [B.cub(M.beton_c, x - .12, x + .12, -2.35, -2.05, 0, .45) for x in (2.8, 4.4, 6.0)]
    # local de commande
    x0, x1, y0, y1, h = -6.7, -3.0, -5.4, -2.8, 2.8; U.murs(B, M, M.enduit, x0, x1, y0, y1, h, M.beton, .3); B.cub(M.t_anth, x0 - .2, x1 + .2, y0 - .2, y1 + .2, h, h + .2); F = FY(y0, x0); porte_pend(B, M, F, .6, .95) if vide else U.porte(B, M, F, .5, .95, 2.1, M.t_vert6, False); bf(B, M.gris_f, F, 2.0, 3.2, 1.1, 2.1, -.05, 0); bf(B, M.v_sombre, F, 2.08, 3.12, 1.18, 2.02, -.07, 0); bf(B, M.gris_f, FX(x1, y0), .6, 2.0, .9, 2.1, -.05, 0); [bf(B, M.galva, FX(x1, y0), .65, 1.95, z, z + .07, -.09, 0) for z in [1.0 + .16 * i for i in range(7)]]
    U.sol_plat(B, M.dalle, -6.7, 1.6, -6.4, -5.4, .09)
    if vide: return
    R7.fourgonnette(B, M, 3.5, -5.2, 1, M.blanc_g7, False); R7.passant(B, M, .3, -3.2, 60, M.orange7, M.bas7[1], rng); R7.passant(B, M, -1.2, -5.9, 170, M.jaune, M.bas7[0], rng)
    R7.grillage(B, M, [(1.5, -6.8), (-6.1, -6.8), (-6.9, -6.0), (-6.9, 6.7)], 2.0); R7.grillage(B, M, [(5.7, -6.8), (6.1, -6.8), (6.95, -6.0), (6.95, 5.9), (6.1, 6.8)], 2.0); [B.barre(M.gris_f, (x, -6.8, 0), (x, -6.8, 2.3), .14) for x in (1.5, 5.7)]


def fosse(x, y):   # altitude de la fosse : gradins montants dans le coin du fond, deux gradins sous le terrain naturel, rampe à droite
    b = MI.bruit; d = min(x + 7.7, 7.7 - y) + .45 * b(x, y, .55, 11) + .12 * b(x, y, 2.2, 4); e = min(5.3 - x, y + 3.9) + .35 * b(x, y, .6, 23); st = lambda q, r: max(0, min(1, (q - r) / .34))
    if e < 0 and d > 3.0: z = 0
    else:
        av = max(0, min(1, (e + .1) / 1.6)) if d < 3.2 else 1; hz = 2.7 - 1.35 * st(d, 1.2) - 1.35 * st(d, 2.45); hz *= av if hz > 0 else 1; z = hz - 1.35 * st(d, 3.7) * st(e, .05) - 1.35 * st(d, 4.95) * st(e, 1.15)
    if x > .8:   # rampe d'accès des camions
        q = max(-2.7, min(0, -2.7 + (x - 1.4) * .47)); w = abs(y - .1) + .10 * b(x, y, 1.1, 8); t = max(0, min(1, (1.75 - w) / .3)); z = z + (min(z, q) - z) * t if x > 5 else z + (q - z) * t
    return z


def ouvrier(B, M, x, y, a, haut, bas, rng, z0=0.0):   # personnage des sites, casque de chantier jaune
    R7.passant(B, M, x, y, a, haut, bas, rng, z0=z0); B.sphere(M.jaune, x, y, z0 + 1.76, .16, 14, 1, 1, .82); B.cyl(M.jaune, x, y, z0 + 1.71, z0 + 1.74, .20, 16)


def phosphate(B, M, rng, ferme=False):   # mine de phosphate à ciel ouvert : fosse en gradins, banc beige sous la découverte brune, pelle, tombereau sur la rampe, tas et convoyeur
    n = 168; g = 83; P = []; roche = M.phos_v7 if ferme else M.phos_r7; terre = M.frich7 if ferme else M.phos_t7
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n; q = max(abs(u), abs(v)); t = math.atan2(v, u) if q else 0; k = q * MI.contour(t, g) / math.hypot(u, v) if q else 0; x, y = u * k, v * k; z = fosse(x, y); z += .06 * MI.bruit(x, y, 1.7, 5) + .025 * MI.bruit(x, y, 6, 2); P.append((x, y, max(z, .02) if q == 1 else z))
    F = {0: [], 1: []}
    for j in range(n):
        for i in range(n):
            f = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i); zz = [P[k][2] for k in f]; F[0 if min(zz) > (-.35 if not (P[f[0]][0] < -5.0 or P[f[0]][1] > 5.0) else 1.9) and (max(zz) - min(zz) < .12) else 1].append(f)
    for k, m in ((0, terre), (1, roche)):
        ix = {}; vs = []; fs = []
        for f in F[k]: fs.append(tuple(ix.setdefault(a, len(ix)) for a in f))
        B.add(m, [P[a] for a in ix], fs, False)
    E = [i for i in range(n + 1)] + [j * (n + 1) + n for j in range(1, n + 1)] + [n * (n + 1) + i for i in range(n - 1, -1, -1)] + [j * (n + 1) for j in range(n - 1, 0, -1)]
    [B.qo(roche, [P[a], P[b], (P[b][0], P[b][1], 0), (P[a][0], P[a][1], 0)], (P[a][0], P[a][1], 0)) for a, b in zip(E, E[1:] + E[:1]) if max(P[a][2], P[b][2]) > .1]
    if ferme: return P
    o = (-1.5, -.9); decale(B, lambda: pelle7(B, M, o[0], o[1], 1, .74), o, 1, -2.66)
    m = M.phos_m7; decale(B, lambda: MI.tas(B, m, -3.6, 2.4, 1.15, 1.1, 3), (-3.6, 2.4), 1, -2.68)
    o = (4.3, .1); decale(B, lambda: (MI.tombereau(B, M, o[0], o[1], 0, m), chargement_t(B, m, *o)), o, .74, -1.12, math.atan(.47), 0)
    # au bord : trémie, convoyeur et tas de produit
    B.cub(M.beton, -6.6, -4.4, -6.5, -4.7, 0, .3); [B.barre(M.gris_f, (x, y, .3), (x, y, 1.6), .16) for x in (-6.3, -4.7) for y in (-6.3, -4.9)]; B.frustum(M.jaune, -5.5, -5.6, 1.1, 2.5, .7, 1.45, 4, rot=.785, smooth=False); B.frustum(m, -5.5, -5.6, 2.42, 2.85, 1.2, .3, 4, rot=.785, smooth=False)
    MI.tapis(B, M, (-5.4, -5.6, .85), (1.3, -5.5, 3.6), .8, (.42, .8), M.gris_a if hasattr(M, 'gris_a') else M.gris_f); MI.tas(B, m, 1.6, -5.4, 2.15, 2.6, 4, 48, 14); decale(B, lambda: MI.chargeuse(B, M, 5.3, -5.7, 2, None, m), (5.3, -5.7), .74); ouvrier(B, M, 3.9, -3.2, 120, M.orange7, M.bas7[1], rng)


def chargement_t(B, m, x, y):   # dôme de minerai dans la benne du tombereau
    q = Loc(B, x, y, 0); n, k = 10, 6; P = [q.p(-3.1 + 3.5 * i / n, -1.1 + 2.2 * j / k, 2.62 + .85 * math.sin(math.pi * i / n) ** .7 * math.sin(math.pi * j / k) ** .7) for i in range(n + 1) for j in range(k + 1)]; B.add(m, P, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], False)


def phosphate_e(B, M, rng):   # la même fosse, fermée : fond en eau, banquettes reprises par l'herbe et les arbres, clôture et portail
    import blender_mines_v7 as MV
    rouiller(M); phosphate(B, M, rng, True); U.sol_plat(B, M.eau_z, -5.2, 3.2, -3.0, 5.2, -1.95); xs = lambda x, y: fosse(x, y)
    for x, y, h, r in ((-6.7, 6.6, 3.0, .9), (-3.4, 6.9, 2.5, .8), (1.5, 6.8, 2.8, .85), (-6.8, 1.5, 2.6, .8), (6.4, 4.6, 3.0, .9), (6.3, -4.9, 2.6, .8), (-5.2, 3.4, 1.9, .6), (2.6, 5.0, 1.8, .6)): decale(B, lambda: MI.arbres(B, M, rng, [(x, y, h, r)]), (x, y), 1, xs(x, y) - .03)
    for _ in range(26): x, y = rng.uniform(-7, 7), rng.uniform(-6.2, 6.8); z = xs(x, y); (z > -1.5 and not (x > 1 and abs(y - .1) < 1.7)) and decale(B, lambda: U.buisson(B, M, x, y, rng.uniform(.25, .5), rng), (x, y), 1, z)
    for _ in range(420):
        x, y = rng.uniform(-7.2, 7.2), rng.uniform(-6.9, 7.0); z = xs(x, y)
        if z > -1.7 and math.hypot(x, y) < MI.contour(math.atan2(y, x), 83) - .2: k = rng.uniform(.18, .5); [B.barre(M.herbe7, (x, y, z), (x + rng.uniform(-.14, .14), y + rng.uniform(-.14, .14), z + k), .035) for _ in range(3)]
    for _ in range(60): a = rng.uniform(0, 6.28); x, y = -.3 + 3.4 * math.cos(a), .4 + 3.0 * math.sin(a); -2.1 > xs(x, y) > -2.75 and (x < 1.0 or abs(y - .1) > 1.8) and [B.barre(M.herbe7, (x + d, y, -2.0), (x + d * 1.4, y, -1.95 + rng.uniform(.5, .95)), .045) for d in (-.1, 0, .1)]
    # laissés sur place : trémie, convoyeur rompu en son milieu (chaque moitié sur ses pieds), pelle les chenilles dans l'eau
    B.cub(M.beton, -6.6, -4.4, -6.3, -4.5, 0, .3); [B.barre(M.gris_f, (x, y, .3), (x, y, 1.6), .16) for x in (-6.3, -4.7) for y in (-6.1, -4.7)]; B.frustum(M.jaune, -5.5, -5.4, 1.1, 2.5, .7, 1.45, 4, rot=.785, smooth=False); B.cub(M.noir, -6.35, -4.65, -6.25, -4.55, 2.47, 2.53)
    MI.tapis(B, M, (-5.4, -5.4, .85), (-1.7, -5.35, 2.65), .8, (.45, .86), M.gris_f); MI.tapis(B, M, (-1.3, -5.3, 1.75), (1.5, -5.2, .35), .8, (.12,), M.gris_f)
    decale(B, lambda: pelle7(B, M, -1.8, -.5, 1, .86), (-1.8, -.5), 1, -2.66); fut(B, M, 3.0, -4.4, xs); fut(B, M, 3.8, -4.1, xs, None, M.rouge7); fut(B, M, 3.4, -5.2, xs, .6, M.bleu5); tole(B, M, .4, -4.2, xs, .4); tole(B, M, -2.9, -4.3, xs, 1.2, .8, 0, M.t_anth); gravats(B, M, -3.6, -6.1, rng, xs); flaque(B, M, 3.2, -5.9, 1.1, .45, .12); lierre(B, M, rng, -4.7, -6.1, .3, 1.7, 9, .2, .1); lierre(B, M, rng, -3.75, -5.6, .1, 1.5, 7, .15, .1)
    cloture_u(B, M, 1.6, 4.8, -4.4, 3.0, (-3.2, -.9), xd=6.2)


def petrole_e(B, M, rng):   # le même puits, arrêté : pompe passée, bacs rouillés, torchère éteinte, camion parti, clôture et portail
    import blender_mines_v7 as MV
    def apres(B, M, rng):
        cloture_u(B, M, 2.8, 6.0, 3.0, 3.4, (-4.8, -2.4)); fut(B, M, 2.6, -2.2); fut(B, M, 3.3, -1.75, SOL0, None, M.rouge7); fut(B, M, 1.6, -2.6, SOL0, .4, M.bleu5); fut(B, M, 3.1, 4.6, SOL0, 1.9, M.vert_c7); tole(B, M, -1.2, -4.8, SOL0, .4); tole(B, M, .1, -4.3, SOL0, 1.4, .8, 0, M.t_anth); flaque(B, M, 3.9, -4.4, 1.5, .8, .15); flaque(B, M, -4.6, -5.5, .9, .5, .15, 4); gravats(B, M, -5.9, -3.6, rng)
        lierre(B, M, rng, 4.75, 1.6, .1, 3.2, 14, .35, .4); lierre(B, M, rng, -1.5, -3.3, .1, 2.8, 10, .1, .1); lierre(B, M, rng, -5.4, .3, .6, 2.3, 8, .4, .1); [bf(B, M.noir, FY(-.9, 4.6), .56, 1.04, .15, 1.8, -.03, 0), tole(B, M, 5.3, -1.6, SOL0, .1, .55, 0, M.t_gris)]
    MV.ferme(MV.SI.petrole, apres, ((-6.0, 6.7, 2.6, .8), (6.0, 5.4, 3.0, .9), (-3.9, -1.3, 1.9, .6)), ((-6.1, -5.2), (-1.8, 2.6), (2.6, 3.2), (4.6, 3.6), (2.6, -2.4), (5.6, -4.8), (-.8, -5.4), (-4.4, 6.6), (.8, 6.7)), lambda x, y: not (x > 3.3 and -2 < y < 2.6), rouiller)(B, M, rng)


def strates(nom, c, d, verte=0.0):   # paroi de phosphate : banc beige, lits plus sombres par altitude, traces de lame ; `verte` : part reprise par l'herbe
    m = S(nom, c, .95, bevel=0); nt = m.node_tree; N, K = nt.nodes, nt.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); q = p.inputs['Base Color']; [K.remove(k) for k in list(q.links)]; g = N.new('ShaderNodeNewGeometry')
    def bruit(v, dt): a = N.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY'; K.new(g.outputs['Position'], a.inputs[0]); a.inputs[1].default_value = v; n = N.new('ShaderNodeTexNoise'); K.new(a.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = dt; return n.outputs['Fac']
    def f(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op; [K.new(x, n.inputs[i]) if hasattr(x, 'node') else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return n.outputs[0]
    lim = lambda x: f('MINIMUM', f('MAXIMUM', x, 0), 1); mel = lambda t, a, b: (lambda n: (K.new(t, n.inputs[0]), K.new(a, n.inputs[6]) if hasattr(a, 'node') else setattr(n.inputs[6], 'default_value', (*a, 1)), K.new(b, n.inputs[7]) if hasattr(b, 'node') else setattr(n.inputs[7], 'default_value', (*b, 1)), n.outputs[2])[-1])(U._n(nt, 'ShaderNodeMix', data_type='RGBA'))
    lit = lim(f('MULTIPLY', f('SUBTRACT', bruit((.10, .10, 3.1), 3), .50), 7)); col = mel(lit, c, d)
    if verte: col = mel(lim(f('MULTIPLY', f('SUBTRACT', bruit((.55, .55, .55), 6), 1 - verte), 11)), col, (.092, .118, .034))
    k = f('ADD', .70, f('MULTIPLY', bruit((2.4, 2.4, 2.4), 6), .60)); v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; K.new(col, v.inputs[0]); K.new(k, v.inputs['Scale']); K.new(v.outputs[0], q); return m


# ------------------------------------------------------------------------------------------------ sites épuisés : rouille et délabrement, communs à toutes les versions fermées de ce fichier
ACIERS = 'alu alu_c fer acier galva inox gris_f jaune bleu5 vertg orange5 galva7 gris7 gris7b alu7 vert7 orange7 rouge7 vert_c7 bleu_v7 vert_p or_p7 blanc_g7 creme7 t_bleu7 acier7 noir7 cab7 gris_a blanc_a bleu_z cuve_z caisses antif7 grille'.split()
TOLES = 't_gris t_clair t_anth t_bleu t_sable t_vert t_vert6 t_rouge toit toit_y toit_f toit_ox t_fer7 t_zinc7 cont'.split()
BETONS = 'beton beton_c beton_t beton_p dalle enduit enr_rep brique_g7 end_or7 bardage7 tuile7 brique7'.split()


def rouille_m(m, genre, part=.0):   # rouille posée sur la peinture d'origine : plaques, coulures, davantage en bas, aux assemblages et sous les rebords
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p or m.get('rouil7'): return
    m['rouil7'] = 1; N = lambda t, **k: U._n(nt, t, **k); K = lambda a, b: U._lk(nt, a, b); A = lambda o, a, b=None: U._mth(nt, o, a, b); geo = N('ShaderNodeNewGeometry')
    def bruit(sc, ech, det, vec=None): v = N('ShaderNodeVectorMath', operation='MULTIPLY'); K(vec or geo.outputs['Position'], v.inputs[0]); v.inputs[1].default_value = sc; t = N('ShaderNodeTexNoise'); K(v.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value = ech; t.inputs['Detail'].default_value = det; t.inputs['Roughness'].default_value = .62; return t.outputs['Fac']
    pl, co, gr = bruit((1, 1, .8), 1.15, 6), bruit((2.6, 2.6, .16), 1.0, 4), bruit((1, 1, 1), 5.0, 5); z = N('ShaderNodeSeparateXYZ'); K(geo.outputs['Position'], z.inputs[0]); bas = A('MAXIMUM', A('SUBTRACT', 1, A('DIVIDE', z.outputs[2], 3.2)), 0); nz = N('ShaderNodeSeparateXYZ'); K(geo.outputs['Normal'], nz.inputs[0]); sous = A('MULTIPLY', A('MAXIMUM', A('MULTIPLY', nz.outputs[2], -1), 0), .10)
    ao = N('ShaderNodeAmbientOcclusion', samples=4); ao.inputs['Distance'].default_value = .5; joint = A('MULTIPLY', A('SUBTRACT', 1, ao.outputs['AO']), .16); clamp = lambda v, hi=1: A('MINIMUM', A('MAXIMUM', v, 0), hi)
    if genre == 'beton': f = clamp(A('MULTIPLY', A('SUBTRACT', A('ADD', A('ADD', A('MULTIPLY', co, .75), A('MULTIPLY', pl, .25)), A('MULTIPLY', joint, .8)), .505), 4.5), .62); c1, c2 = (.075, .062, .048, 1), (.23, .10, .042, 1)
    else:
        kp, kc, seuil = (.62, .38, .475) if genre == 'acier' else (.48, .52, .475); v = A('ADD', A('ADD', A('MULTIPLY', pl, kp), A('MULTIPLY', co, kc)), A('ADD', A('ADD', A('MULTIPLY', bas, .035), sous), A('ADD', joint, A('MULTIPLY', A('SUBTRACT', gr, .5), .10)))); f = clamp(A('MULTIPLY', A('SUBTRACT', v, seuil - part), 13), .95); c1, c2 = (.115, .042, .018, 1), (.345, .118, .034, 1)
    ro = N('ShaderNodeMix', data_type='RGBA'); K(clamp(A('MULTIPLY', A('SUBTRACT', gr, .36), 3.6)), ro.inputs[0]); ro.inputs[6].default_value, ro.inputs[7].default_value = c1, c2; b = p.inputs['Base Color']; mx = N('ShaderNodeMix', data_type='RGBA'); K(f, mx.inputs[0]); K(ro.outputs[2], mx.inputs[7])
    pa = N('ShaderNodeMix', data_type='RGBA'); pa.inputs[0].default_value = .22 if genre != 'beton' else 0; pa.inputs[7].default_value = (.27, .25, .21, 1); K(pa.outputs[2], mx.inputs[6])   # peinture passée
    if b.links: K(b.links[0].from_socket, pa.inputs[6])
    else: pa.inputs[6].default_value = b.default_value[:]
    K(mx.outputs[2], b)
    if genre != 'beton':
        for cle, but in (('Metallic', 0), ('Roughness', .9), ('Coat Weight', 0)):
            q = p.inputs.get(cle)
            if q and not q.links: w = q.default_value; K(A('ADD', A('MULTIPLY', A('SUBTRACT', 1, f), w), A('MULTIPLY', f, but)), q)


def rouiller(M, part=.0):   # toute la palette : aciers, tôles, bétons ; lampes éteintes
    for noms, genre in ((ACIERS, 'acier'), (TOLES, 'tole'), (BETONS, 'beton')):
        for k in noms:
            q = getattr(M, k, None)
            for m in (q if isinstance(q, (list, tuple)) else [q]): m is not None and hasattr(m, 'node_tree') and rouille_m(m, genre, part + (.03 if k in ('jaune', 'orange7') else 0))
    M.v_allumee = M.v_jour = M.v_shed; M.lampe = M.gris_f; M.rouilx = S('rouilx', (.20, .075, .028), .92, bevel=0); M.flaque7 = S('flaq7', (.085, .06, .04), .05, bevel=0)


SOL0 = lambda x, y: .1


def fut(B, M, x, y, h=SOL0, couche=None, m=None):   # fût de 200 litres rouillé, debout ou renversé
    m = m or M.t_bleu7; r_, l = .34, 1.0
    if couche is None: engin(B, lambda: (B.cyl(m, x, y, 0, l, r_, 18), [B.cyl(M.rouilx, x, y, z, z + .05, r_ + .025, 18) for z in (.0, .32, .64, .95)]), x, y, h)
    else: engin(B, lambda: (U.cylh(B, m, (x - l / 2, y, r_), (x + l / 2, y, r_), r_, 18), [U.cylh(B, M.rouilx, (x + d, y, r_), (x + d + .05, y, r_), r_ + .025, 18) for d in (-.5, -.18, .14, .45)]), x, y, h, 1, couche)


def tole(B, M, x, y, h=SOL0, rot=0.0, k=1.0, pente=0.0, m=None):   # tôle ondulée tombée : cinq plis
    m = m or M.t_gris; engin(B, lambda: [B.cub(m, x - .8, x + .8, y - .5 + .2 * i, y - .32 + .2 * i, .02 + .05 * (i % 2), .06 + .05 * (i % 2)) for i in range(5)], x, y, h, k, rot, .02, pente)


def gravats(B, M, x, y, rng, h=SOL0, n=7, r_=.8, m=None):   # béton cassé
    import blender_mines_v7 as MV
    for _ in range(n): a, d, q = rng.uniform(0, 6.28), rng.uniform(0, r_), rng.uniform(.10, .26); u, v = x + d * math.cos(a), y + d * math.sin(a); MV.bloc(B, m or M.beton_c, u, v, q, rng, h(u, v) - .04)


def flaque(B, M, x, y, rx, ry, z, g=1): B.add(M.flaque7, [(x + rx * math.cos(6.2832 * i / 28) * (1 + .22 * MI.bruit(math.cos(6.2832 * i / 28) * 2, math.sin(6.2832 * i / 28) * 2, 1, g)), y + ry * math.sin(6.2832 * i / 28) * (1 + .22 * MI.bruit(math.cos(6.2832 * i / 28) * 2, math.sin(6.2832 * i / 28) * 2, 1, g)), z) for i in range(28)], [tuple(range(28))], False)


def lierre(B, M, rng, x, y, z0, z1, n=9, dx=.5, dy=.0):   # lierre qui grimpe : petites touffes serrées, plus larges en bas
    for i in range(n): t = i / max(1, n - 1); e = 1 - .6 * t; u, v = x + rng.uniform(-dx, dx) * e, y + rng.uniform(-dy, dy) * e; engin(B, lambda: U.buisson(B, M, u, v, rng.uniform(.20, .30) * (1.15 - .4 * t), rng), u, v, lambda a, b: z0 + (z1 - z0) * t)


def percer(B, o, u, w, n, a, b):   # ouvre un rectangle dans les faces planes de la dalle située juste sous (o, u, w)
    S0, T0, fait = o.dot(u), o.dot(w), False
    for q in list(B.g):
        sl = B.g[q]
        for i in range(len(sl['f']) - 1, -1, -1):
            f = sl['f'][i]
            if len(f) != 4: continue
            P = [V(sl['v'][k]) for k in f]; D = [(p - o).dot(n) for p in P]
            if max(D) - min(D) > .02 or not -.5 < D[0] < .08: continue
            S_, T_ = [p.dot(u) for p in P], [p.dot(w) for p in P]; s0, s1, t0, t1 = min(S_), max(S_), min(T_), max(T_)
            u0, u1, v0, v1 = max(s0, S0), min(s1, S0 + a), max(t0, T0), min(t1, T0 + b)
            if u1 - u0 < .01 or v1 - v0 < .01: continue
            nf = (P[1] - P[0]).cross(P[2] - P[1]); del sl['f'][i], sl['s'][i]; fait = True; z = lambda s_, t: o + u * (s_ - S0) + w * (t - T0) + n * D[0]
            for x0, x1, y0, y1 in ((s0, s1, t0, v0), (s0, s1, v1, t1), (s0, u0, v0, v1), (u1, s1, v0, v1)): x1 - x0 > .001 and y1 - y0 > .001 and B.qo(q, [z(x0, y0), z(x1, y0), z(x1, y1), z(x0, y1)], nf)
    return fait


def trou(B, M, o, u, w, a, b, souleve=True):   # tôles manquantes : toit réellement ouvert, chants, pannes rouillées, une tôle soulevée au bord
    o, u, w = V(o), V(u).normalized(), V(w).normalized(); n = u.cross(w); n = -n if n.z < 0 else n; o = o + n * .03; assert percer(B, o, u, w, n, a, b), 'trou hors du toit'
    C = [o, o + u * a, o + u * a + w * b, o + w * b]; ce = sum(C, V((0, 0, 0))) / 4; [B.qo(M.gris_f, [p - n * .12, q - n * .12, q - n * .36, p - n * .36], ce - (p + q) / 2) for p, q in zip(C, C[1:] + C[:1])]; [B.barre(M.rouilx, o + w * b * t - n * .30, o + u * a + w * b * t - n * .30, .11) for t in (.12, .5, .88)]
    if souleve: q = o + u * a; B.qo(M.t_gris, [q + n * .42, q + u * .85 + n * .03, q + u * .85 + w * b + n * .03, q + w * b + n * .30], n); B.qo(M.rouilx, [q + n * .40, q + w * b + n * .28, q + w * b, q], -u)


def carreaux(B, M, F, u, v, r_=.28, prof=-.12): B.qo(M.noir, [F.p(u + r_ * k * math.cos(a), v + r_ * k * math.sin(a), prof) for a, k in ((0, 1), (.8, .45), (1.5, 1.1), (2.3, .5), (3.2, .95), (4.0, .5), (4.8, 1.05), (5.6, .45))], F.n)   # vitre brisée


def porte_pend(B, M, F, u, l=1.0, h=2.1, mat=None):   # baie noire, vantail sorti de son gond du haut
    bf(B, M.gris_f, F, u - l / 2 - .09, u + l / 2 + .09, 0, h + .09, -.05, 0); bf(B, M.noir, F, u - l / 2, u + l / 2, .02, h, -.07, 0); a = .9; P = lambda t, z, e=0: F.p(u - l / 2 + t * math.cos(a) + z * .10, z, -.08 - t * math.sin(a) - e); B.qo(mat or M.t_vert6, [P(0, .02), P(l, .02), P(l, h - .12), P(0, h)], F.n); B.qo(M.rouilx, [P(0, .02, -.05), P(0, h, -.05), P(l, h - .12, -.05), P(l, .02, -.05)], -F.n)


def cloture_u(B, M, g0, g1, haut_g=-3.0, haut_d=1.5, penche=(-6.75, -4.6), xg=-6.75, xd=6.7):   # clôture à l'avant avec un panneau couché vers l'intérieur, portail fermé et panneau
    import blender_mines_v7 as MV
    a, b = penche; S_ = [((x, -6.75), (y, -6.75)) for u, v in ((xg, g0), (g1, xd)) for x, y in (((u, a), (b, v)) if u <= a and b <= v else ((u, v),)) if y - x > .4]
    haut_g is not None and lisses(B, M, [(-6.75, haut_g), (-6.75, -6.75)], 1.9); cd = xd < 6.6; MV.cloture(B, M, tuple(q for q in S_ if not cd or q[1][0] != xd) + (() if cd else (((6.75, -6.6), (6.75, haut_d)),)), g0, g1); cd and MV.brisee(B, M, (next(q[0] for q in S_ if q[1][0] == xd), (xd, -6.75), (6.75, -6.1), (6.75, haut_d))); decale(B, lambda: U.cloture(B, M, (a, -6.75), (b, -6.75), 1.9), (a, -6.75), 1, 0, -.62, math.pi / 2)


# ------------------------------------------------------------------------------------------------ carrières et mines à ciel ouvert : un relief et une méthode par matière
def engin(B, dessin, x, y, h, k=1.0, rot=0.0, dz=0.0, pente=0.0):   # engin posé sur le relief h(x, y) : échelle, rotation, tangage dans le sens de la marche
    n0 = {q: len(sl['v']) for q, sl in B.g.items()}; dessin(); c, s_, cp, sp, z0 = math.cos(rot), math.sin(rot), math.cos(pente), math.sin(pente), h(x, y) + dz
    for q, sl in B.g.items():
        for i in range(n0.get(q, 0), len(sl['v'])): a, b, z = sl['v'][i]; a, b, z = (a - x) * k, (b - y) * k, z * k; a, z = a * cp - z * sp, a * sp + z * cp; sl['v'][i] = (x + a * c - b * s_, y + a * s_ + b * c, z + z0)


def relief(B, h, haut, paroi, g, n=156, seuil=.11, classe=None):   # terrain au contour irrégulier ; `haut` : surfaces plates, `paroi` : faces raides ; classe(x, y, z, raide) -> matière, au besoin
    P = []; F = {}
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n; q = max(abs(u), abs(v)); t = math.atan2(v, u) if q else 0; k = q * MI.contour(t, g) / math.hypot(u, v) if q else 0; x, y = u * k, v * k; z = h(x, y) + .05 * MI.bruit(x, y, 1.7, 5) + .022 * MI.bruit(x, y, 6, 2); P.append((x, y, max(z, .02) if q == 1 else z))
    for j in range(n):
        for i in range(n):
            f = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i); zz = [P[k][2] for k in f]; ra = max(zz) - min(zz) > seuil; m = (classe and classe(P[f[0]][0], P[f[0]][1], zz[0], ra)) or (paroi if ra else haut); F.setdefault(m, []).append(f)
    for m, L_ in F.items(): ix = {}; fs = [tuple(ix.setdefault(a, len(ix)) for a in f) for f in L_]; B.add(m, [P[a] for a in ix], fs, False)
    E = [i for i in range(n + 1)] + [j * (n + 1) + n for j in range(1, n + 1)] + [n * (n + 1) + i for i in range(n - 1, -1, -1)] + [j * (n + 1) for j in range(n - 1, 0, -1)]
    [B.qo(paroi, [P[a], P[b], (P[b][0], P[b][1], 0), (P[a][0], P[a][1], 0)], (P[a][0], P[a][1], 0)) for a, b in zip(E, E[1:] + E[:1]) if max(P[a][2], P[b][2]) > .1]


def helice(x, y, cx, cy, rx, ry, p, H, a0, g=3, f0=.24):   # (tour, part de tour) d'une piste en hélice ; altitude comptée en tours : 0 au bord, croissante vers le centre
    X, Y = (x - cx) / rx, (y - cy) / ry; r_ = math.hypot(X, Y) * (1 + .05 * MI.bruit(x, y, .45, g) + .02 * MI.bruit(x, y, 1.9, g)); t = ((math.atan2(Y, X) - a0) / 6.28318) % 1; w = (1 - r_) / p - t
    if w < 0: return 0.0
    k = math.floor(w); f = w - k; v = k + t; av = k - 1 + t if k else 0; return av + (v - av) * min(1, f / f0)


def friche(B, M, rng, h, arb, nb=24, nh=380, ok=lambda x, y, z: True):   # végétation qui revient, posée sur le relief : arbres, buissons, herbes hautes
    for x, y, ha, ra in arb: engin(B, lambda: MI.arbres(B, M, rng, [(x, y, ha, ra)]), x, y, h, 1, 0, -.05)
    for _ in range(nb):
        x, y, q = rng.uniform(-7, 7), rng.uniform(-6.3, 6.9), rng.uniform(.24, .5)
        if ok(x, y, h(x, y)): engin(B, lambda: U.buisson(B, M, x, y, q, rng), x, y, h, 1, 0, -.04)
    for _ in range(nh):
        x, y = rng.uniform(-7.2, 7.2), rng.uniform(-6.9, 7.0); z = h(x, y); k = rng.uniform(.18, .5)
        if ok(x, y, z): [B.barre(M.herbe7, (x, y, z), (x + rng.uniform(-.14, .14), y + rng.uniform(-.14, .14), z + k), .035) for _ in range(3)]


def cloture_site(B, M, g0, g1, haut_g=-3.0, haut_d=1.5, xg=-6.75, xd=6.7):   # clôture d'un site épuisé, panneau couché au milieu de la plus longue travée
    a, b = max(((xg, g0), (g1, xd)), key=lambda q: q[1] - q[0]); c = (a + b) / 2; cloture_u(B, M, g0, g1, haut_g, haut_d, (c - 1.15, c + 1.15), xg, xd)


def pelle7(B, M, x, y, r=0, k=1.0, leve=0.0):   # pelle sur chenilles, godet rétro à dents bien lisible au bout du bras
    q = Loc(B, x, y, r); m = M.jaune; bx = lambda mt, a, b, c, d, e, f: q.box(mt, a * k, b * k, c * k, d * k, e * k, f * k); p = lambda a, b, c: q.p(a * k, b * k, c * k)
    [bx(M.noir, -1.7, 1.7, s_ * 1.05 - .28, s_ * 1.05 + .28, .05, .85) for s_ in (-1, 1)]; bx(m, -1.7, 1.1, -1.15, 1.15, .95, 2.0); bx(M.gris_f, -1.9, -1.5, -1.1, 1.1, 1.0, 2.1); bx(M.v_sombre, .1, 1.15, .2, 1.12, 1.95, 3.0); bx(m, .05, 1.2, .15, 1.17, 3.0, 3.12)
    g = lambda z: z + leve; P = [p(1.0, -.3, 1.7), p(3.0, -.3, 4.0 + leve * .35), p(4.9, -.3, g(3.2)), p(5.1, -.3, g(1.45))]; [B.barre(m, P[i], P[i + 1], w * k) for i, w in enumerate((.5, .42, .34))]; B.barre(M.galva, p(1.3, -.3, 1.5), p(2.5, -.3, 3.2), .16 * k); B.barre(M.galva, p(4.0, -.3, 3.75 + leve * .68), p(4.75, -.3, g(1.7)), .13 * k)
    q.profil(M.gris_f, [(a * k, g(b) * k) for a, b in ((4.55, 1.65), (5.35, 1.65), (5.72, 1.2), (5.62, .55), (5.1, .16), (4.3, .22), (4.62, .75))], -1.0 * k, .4 * k); [bx(M.galva, 4.0, 4.36, v, v + .18, g(.18), g(.32)) for v in (-.98, -.58, -.18, .20)]


PTS_PELLE = ((-1.6, -1.2), (-1.6, 1.2), (1.6, -1.2), (1.6, 1.2), (4.4, -.9), (4.4, .3), (5.6, -.9), (5.6, .3)); PTS_BENNE = ((-3.5, -1.2), (-3.5, 1.2), (0, -1.2), (0, 1.2), (3.1, -1.1), (3.1, 1.1))


def plateau(h, c, rx, ry, a, n):   # milieu de la n-ième banquette rencontrée en allant du bord vers le centre sous l'angle a
    P = lambda q: (c[0] + rx * q * math.cos(a), c[1] + ry * q * math.sin(a)); G = [[]]
    for i in range(100, 5, -1): q = i / 100; G[-1].append(q) if abs(h(*P(q)) - h(*P(q - .01))) < .035 else G[-1] and G.append([])
    G = [g for g in G if len(g) >= 6]; g = G[min(n, len(G) - 1)]; return P((g[0] + g[-1]) / 2)


def poser(h, x, y, k, pref, pts):   # orientation la plus proche de `pref` où tous les appuis restent sur le même palier, l'engin pouvant reculer un peu
    best = None
    for dx in (-.4, -.2, 0, .2, .4):
        for dy in (-.4, -.2, 0, .2, .4):
            z = h(x + dx, y + dy)
            for i in range(48): t = pref + (i - 24) * .131; c, s_ = math.cos(t), math.sin(t); e = sum(min(1.0, abs(h(x + dx + k * (a * c - b * s_), y + dy + k * (a * s_ + b * c)) - z)) for a, b in pts) * 10 + abs(i - 24) * .06 + .5 * math.hypot(dx, dy); best = min(best or (1e9,), (e, x + dx, y + dy, t))
    return best[1:]


def concasseur7(B, M, x, y, r=0, sortie=(), m=None):   # celui des mines v7 : trémie portée par son châssis à quatre pieds
    import blender_mines_v7 as MV
    MV.concasseur(B, M, x, y, r, sortie, m or M.t_vert6)


def epave_pelle(B, M, x, y, h, k, rot, sens=0): engin(B, lambda: pelle7(B, M, x, y, sens), x, y, h, k, rot, -.04)


def epave_benne(B, M, x, y, h, k, rot, m): engin(B, lambda: (MI.tombereau(B, M, x, y, 0, m), chargement_t(B, m, x, y)), x, y, h, k, rot, -.04)


def tombereau7(B, M, x, y, h, k, rot, m, pente=0.0): engin(B, lambda: (MI.tombereau(B, M, x, y, 0, m), chargement_t(B, m, x, y)), x, y, h, k, rot, 0, pente)


def h_cuivre(x, y): return max(-3.45, -1.28 * helice(x, y, 0, .2, 7.5, 7.2, .25, 1, -.95, 3)) + .5 * max(0, min(1, (y - x - 7.5) / 3))


PLACES_CU = ((1.95, 1, .46), (3.6, 1, .44)), ((2.75, 1, .42), (1.0, 1, .44))   # tombereaux puis pelles : angle, palier, échelle


def cuivre(B, M, rng, ferme=False):   # cuivre : grande fosse ronde, piste en hélice jusqu'au fond, roche ocre tachée de vert-de-gris, eau turquoise au fond, cathodes au bord
    import blender_mines_v7 as MV
    r_ = strates('cur7', (.40, .255, .155), (.115, .285, .225), .42 if ferme else 0); t_ = M.frich7 if ferme else MI.m_(M, 'cut7', (.30, .215, .145), .4, .9); f_ = MI.m_(M, 'cuf7', (.335, .235, .155), .4, .9); h = h_cuivre; m = MI.m_(M, 'cum7', (.12, .27, .20), .4, .8); eau = S('eaucu7', (.03, .27, .27), .12, bevel=0)
    relief(B, h, t_, r_, 53, 170, .13, lambda x, y, z, ra: None if ra or z > -.25 else (t_ if ferme and MI.bruit(x, y, .7, 9) > -.12 else f_))
    R = 4.2 if ferme else 2.6; ze = -2.35 if ferme else -3.22; P = [(.0 + R * 1.05 * math.cos(6.2832 * i / 48), .2 + R * math.sin(6.2832 * i / 48), ze) for i in range(48)]; B.add(eau, P, [tuple(range(48))], False)
    if ferme: friche(B, M, rng, h, ((-5.6, 5.9, 2.9, .9), (-.6, 7.0, 2.6, .8), (6.3, 5.6, 3.0, .9), (-6.7, 1.2, 2.5, .8), (6.8, -2.4, 2.4, .75), (-5.0, 2.8, 1.7, .55)), 30, 420, lambda x, y, z: z > ze + .3); Q = lambda a, q: (7.5 * q * math.cos(a), .2 + 7.2 * q * math.sin(a)); G0 = lambda x, y: 0; (lambda q: epave_benne(B, M, q[0], q[1], h, .5, q[2], m))(poser(h, *plateau(h, (0, .2), 7.5, 7.2, 1.95, 1), .5, 1.95 - math.pi / 2, PTS_BENNE)); (lambda q: epave_pelle(B, M, q[0], q[1], h, .46, q[2]))(poser(h, *plateau(h, (0, .2), 7.5, 7.2, 1.15, 1), .46, 1.15 - math.pi / 2, PTS_PELLE)); engin(B, lambda: MI.chargeuse(B, M, 3.0, -5.5, 0, None, m), 3.0, -5.5, lambda x, y: .03, .72); MV.tas(B, m, 5.45, -5.35, 1.2, 1.45, 5); MV.tas(B, m, -5.3, -4.2, 1.3, 1.4, 8); fut(B, M, 6.2, -3.7, h); fut(B, M, 6.25, -3.0, h, None, M.rouge7); fut(B, M, -3.0, -6.0, h, .5, M.vert_c7); tole(B, M, -3.4, -4.9, h, .3); tole(B, M, 1.6, -6.0, h, 1.2, .8, 0, M.t_anth); gravats(B, M, 6.2, -4.7, rng, h); return cloture_u(B, M, -2.4, .8, -2.6, .3, (-6.0, -3.7))
    P = lambda a, q: (7.5 * q * math.cos(a), .2 + 7.2 * q * math.sin(a))
    for a, n, k in PLACES_CU[0]: x, y, t = poser(h, *plateau(h, (0, .2), 7.5, 7.2, a, n), k, a - math.pi / 2, PTS_BENNE); tombereau7(B, M, x, y, h, k, t, m)
    for a, n, k in PLACES_CU[1]: x, y, t = poser(h, *plateau(h, (0, .2), 7.5, 7.2, a, n), k, a - math.pi / 2, PTS_PELLE); engin(B, lambda: pelle7(B, M, x, y), x, y, h, k, t)
    MV.tas(B, m, 5.6, -5.5, 1.7, 2.0, 5); MV.tas(B, m, -5.7, -5.7, 1.55, 1.8, 8)
    engin(B, lambda: MI.chargeuse(B, M, 2.6, -6.5, 0, None, m), 2.6, -6.6, lambda x, y: 0, .58); ouvrier(B, M, -3.4, -6.2, 40, M.orange7, M.bas7[1], rng)


def h_nickel(x, y):
    X, Y = x + 2.0, y - 2.3; q = math.hypot(X, Y) * (1 + .15 * MI.bruit(x, y, .33, 7) + .025 * MI.bruit(x, y, 1.6, 2)); t = ((math.atan2(Y, X) + 1.15) / 6.28318) % 1; w = q / 1.8 - t; k = math.floor(w); f = w - k; z = lambda k: min(4.9, 4.9 - 1.42 * (k + t)); v = z(k - 1) + (z(k) - z(k - 1)) * min(1, f / .22); return max(0, v)


def nickel(B, M, rng, ferme=False):   # nickel : butte de latérite rouge décapée en gradins, piste qui monte en hélice, filon vert de garniérite à la base, crible et tas vert
    import blender_mines_v7 as MV
    r1 = strates('nir7', (.33, .135, .07), (.42, .21, .11), .5 if ferme else 0); r2 = strates('niv7', (.34, .39, .215), (.36, .21, .115), .4 if ferme else 0); t_ = M.frich7 if ferme else MI.m_(M, 'nit7', (.315, .165, .095), .4, .9); h = h_nickel; m = MI.m_(M, 'nim7', (.31, .37, .18), .4, .8); ve = MI.m_(M, 'bav7', (.085, .135, .035), .8)
    relief(B, h, t_, r1, 59, 170, .13, lambda x, y, z, ra: r2 if ra and z < 1.75 else (ve if z > 4.2 and not ra else None))
    A = ((-2.6, 3.0, 2.0, .62), (-1.5, 2.7, 1.7, .55), (-2.3, 2.0, 1.5, .5)); ferme or [engin(B, lambda: MI.arbres(B, M, rng, [a]), a[0], a[1], h, 1, 0, -.05) for a in A]
    if ferme: friche(B, M, rng, h, ((-1.6, 1.8, 3.0, .95), (-4.4, 3.0, 2.4, .75), (1.0, 3.6, 2.4, .75), (-5.3, 1.0, 2.2, .7), (6.2, 5.6, 3.0, .9), (-6.6, 6.3, 2.8, .85), (6.7, -2.6, 2.4, .75), (5.0, 3.0, 1.9, .6)), 44, 460); Q = lambda a, q: (-2.0 + q * math.cos(a), 2.3 + q * math.sin(a)); G0 = lambda x, y: 0; (lambda q: epave_pelle(B, M, q[0], q[1], h, .46, q[2]))(poser(h, *plateau(h, (-2.0, 2.3), 7, 7, -.45, 1), .46, -.45 - math.pi / 2, PTS_PELLE)); (lambda q: epave_benne(B, M, q[0], q[1], h, .5, q[2], m))(poser(h, *plateau(h, (-2.0, 2.3), 7, 7, -2.0, 1), .5, -2.0 - math.pi / 2, PTS_BENNE)); engin(B, lambda: concasseur7(B, M, 2.6, -5.0, 0, []), 2.6, -5.0, G0, .82); MI.tapis(B, M, (5.2, -4.9, 1.5), (6.25, -4.8, .3), .7, (.1,), M.gris_f); fut(B, M, -5.4, -5.6, h); fut(B, M, -4.7, -5.3, h, None, M.rouge7); fut(B, M, -5.4, -4.5, h, .6, M.bleu5); tole(B, M, .4, -6.0, h, .3); tole(B, M, -.9, -5.1, h, 1.3, .8, 0, M.t_anth); lierre(B, M, rng, 1.5, -6.0, .1, 1.9, 9, .2, .1); flaque(B, M, 4.9, -6.1, 1.1, .4, .14); return cloture_site(B, M, -3.4, -.2, -2.4, 3.0)
    C_ = lambda a, q: (-2.0 + q * math.cos(a), 2.3 + q * math.sin(a))
    N1 = lambda a: plateau(h, (-2.0, 2.3), 7, 7, a, 1)
    for a, sg in ((-.22, 1), (-1.65, -1)): x, y, t = poser(h, *N1(a), .46, a + sg * math.pi / 2, PTS_BENNE); tombereau7(B, M, x, y, h, .46, t, m); C = (x - .74 * math.cos(t), y - .74 * math.sin(t)) if sg > 0 else C
    x, y = N1(-.84); engin(B, lambda: pelle7(B, M, x, y, 0, 1, 3.5), x, y, h, .42, math.atan2(C[1] - y, C[0] - x) + .06)   # elle charge le tombereau
    engin(B, lambda: concasseur7(B, M, 2.6, -5.3, 0, [((3.4, 0 - 5.3, 2.0), (6.6, -4.4, 3.3))]), 2.6, -5.3, lambda x, y: 0, .82); MV.tas(B, m, 6.0, -4.4, 1.55, 2.0, 5); MV.tas(B, m, -5.6, -5.7, 1.5, 1.6, 8); ouvrier(B, M, 4.2, -6.7, 120, M.orange7, M.bas7[1], rng)


def h_bauxite(x, y):
    b = MI.bruit; q = y + .55 * b(x, y, .35, 17) + .14 * b(x, y, 1.8, 3); st = lambda a: max(0, min(1, (q - a) / .38)); z = 1.25 * st(1.7) + 1.25 * st(4.1) + 1.2 * st(5.7); f = max(0, min(1, (y + 3.7 + .2 * b(x, y, .8, 5)) / .38)); e = max(0, min(1, (min(x + 7.0, 5.3 - x) + .3 * b(x, y, .7, 8)) / .45)); z -= .95 * f * (1 - st(1.7)) * e
    if x > 1.0 and y < 1.8: a = max(0, min(1, (1.55 - abs(y + 2.6)) / .3)); z += (max(-.95, min(0, -.95 + (x - 1.6) * .28)) - z) * a if z < 0 else 0
    return z


def trommel(B, M):   # tambour laveur : trémie d'alimentation et goulotte à gauche, moteur et couronne d'entraînement côté rue
    U.cylh(B, M.t_bleu, (-5.0, -5.4, 2.3), (-1.7, -5.4, 1.9), .74, 28); [U.cylh(B, M.gris_f, (x, -5.4, z), (x + .22, -5.4, z - .03), .84, 28) for x, z in ((-4.55, 2.245), (-2.35, 1.98))]; [B.barre(M.gris_f, (x, y, 0), (x, y, 1.45), .16) for x in (-4.45, -2.25) for y in (-6.1, -4.7)]; [B.barre(M.gris_f, (x, -6.1, 1.4), (x, -4.7, 1.4), .16) for x in (-4.45, -2.25)]; B.barre(M.gris_f, (-4.45, -6.1, 1.1), (-2.25, -6.1, .95), .14)
    [B.barre(M.gris_f, (x, y, 0), (x, y, 3.4), .16) for x in (-6.72, -5.48) for y in (-5.95, -4.85)]; B.frustum(M.jaune, -6.1, -5.4, 2.6, 3.75, .55, 1.2, 4, rot=.785, smooth=False); B.cub(M.noir, -6.8, -5.4, -6.1, -4.7, 3.74, 3.78); B.barre(M.jaune, (-6.0, -5.4, 2.75), (-4.8, -5.4, 2.25), .5)
    B.cub(M.gris_f, -3.9, -2.9, -6.75, -6.0, .62, .74); [B.barre(M.gris_f, (x, -6.65, 0), (x, -6.65, .65), .12) for x in (-3.8, -3.0)]; U.cylh(B, M.t_vert, (-3.85, -6.4, 1.02), (-3.15, -6.4, 1.02), .28, 18); U.cylh(B, M.gris_f, (-3.52, -5.4, 2.12), (-3.36, -5.4, 2.10), .92, 28); U.cylh(B, M.noir, (-3.1, -6.4, 1.02), (-2.98, -6.4, 1.02), .2, 14); B.barre(M.noir, (-3.44, -6.4, 1.25), (-3.44, -6.2, 1.75), .14)


def bauxite(B, M, rng, ferme=False):   # bauxite : longues banquettes rouge vif taillées droit dans un plateau boisé, trommel laveur bleu, bassin de boues rouges
    import blender_mines_v7 as MV
    r_ = strates('bar7', (.46, .125, .05), (.56, .235, .10), .40 if ferme else 0); t_ = MI.m_(M, 'bat7', (.40, .125, .058), .35, .9); v = M.frich7; ve = MI.m_(M, 'bav7', (.085, .135, .035), .8); h = h_bauxite; m = MI.m_(M, 'bam7', (.44, .115, .045), .35, .8)
    relief(B, h, t_, r_, 127, 170, .12, lambda x, y, z, ra: None if ra else (ve if z > 3.4 or (ferme and MI.bruit(x, y, .6, 9) > -.2) else None))
    A = [(x, y, rng.uniform(2.2, 3.1), rng.uniform(.7, .9)) for x, y in ((-6.6, 6.7), (-4.5, 7.0), (-2.4, 6.6), (-.2, 7.1), (2.0, 6.6), (4.2, 7.0), (6.3, 6.5))]
    if ferme:   # reboisement en rangs sur les banquettes
        for yb, n in ((5.05, 7),): A += [(-6.3 + 2.1 * i, yb, 1.5, .48) for i in range(n)]
        A += [(-6.0 + 2.1 * i, 3.1, 1.5, .48) for i in (0, 1, 2, 6)] + [(4.0, .2, 1.3, .42), (6.2, .3, 1.4, .45)] + [(1.7, -2.9, 1.2, .40), (4.4, -2.4, 1.2, .40)]; friche(B, M, rng, h, A, 22, 420); trommel(B, M); MI.tapis(B, M, (-1.8, -5.4, 1.1), (.5, -5.5, .3), .6, (.12,), M.gris_f); MI.bassin(B, M, 2.0, 6.6, -6.0, -4.2, M.flaque7, .24, .24); epave_pelle(B, M, -5.1, -2.2, h, .70, 0, 1); epave_benne(B, M, -.9, .2, h, .72, math.pi, m); fut(B, M, 1.2, -4.6, h); fut(B, M, 1.9, -3.8, h, None, M.vert_c7); fut(B, M, 1.4, -5.8, h, .5, M.bleu5); tole(B, M, -.4, -4.3, h, .4); tole(B, M, -1.4, -6.4, h, .1, .8, 0, M.t_anth); lierre(B, M, rng, -5.4, -6.0, .1, 1.7, 8, .15, .1); return cloture_site(B, M, 2.6, 5.8, -3.0, 1.0)
    for a in A: engin(B, lambda: MI.arbres(B, M, rng, [a]), a[0], a[1], h, 1, 0, -.05)
    engin(B, lambda: pelle7(B, M, -5.1, -2.2, 1), -5.1, -2.2, h, .70); tombereau7(B, M, -1.35, .55, h, .62, math.pi, m); tombereau7(B, M, 3.35, -2.75, h, .64, 0, m, math.atan(.28)); engin(B, lambda: pelle7(B, M, 1.6, 3.0), 1.6, 3.0, h, .55)
    trommel(B, M); MI.tapis(B, M, (-1.8, -5.4, 1.1), (.5, -5.5, 2.2), .6, (), M.gris_f); [B.barre(M.gris_f, (-.4, y, 1.36), (-.4, y, 0), .13) for y in (-5.72, -5.18)]; MV.tas(B, m, .85, -5.55, 1.2, 1.5, 1)
    MI.bassin(B, M, 2.5, 6.6, -6.9, -4.75, M.boue_r7, .24, .24); ouvrier(B, M, -.7, -6.5, 60, M.orange7, M.bas7[1], rng)


BASSINS = ((-7.0, -.5, 2.6, 7.1, (.028, .15, .235)), (.4, 7.0, 2.6, 7.1, (.035, .235, .29)), (-7.0, -3.0, -2.0, 1.7, (.07, .34, .33)), (-2.1, 1.9, -2.0, 1.7, (.23, .43, .27)), (-7.0, -1.5, -6.9, -2.9, (.60, .56, .27)))


def h_lithium(x, y):
    z = .10
    for x0, x1, y0, y1, _ in BASSINS:
        d = min(x - x0, x1 - x, y - y0, y1 - y) + .07 * MI.bruit(x, y, 1.3, 5); z = max(z, .52 * min(1, max(0, (d + .85) / .5))) if d < 0 else z
        if d >= 0: return .52 - .95 * min(1, d / .75)
    return z


def lithium(B, M, rng, ferme=False):   # lithium : bassins d'évaporation à digues de sel, du bleu profond au jaune, puits de saumure, récolte du sel, atelier et réservoirs
    import blender_mines_v7 as MV
    h = h_lithium; w = MI.m_(M, 'lis7', (.80, .785, .74), .1, .4); t_ = MI.m_(M, 'lit7', (.60, .555, .46), .2, .6); dg = MI.m_(M, 'lid7', (.70, .665, .585), .15, .5); fr = M.frich7; relief(B, h, t_, dg, 131, 170, .05, lambda x, y, z, ra: w if z < .02 and not ra else dg if z > .3 else None)
    for i, (x0, x1, y0, y1, c) in enumerate(BASSINS):
        if ferme and i in (2, 3, 4): continue
        z = -.12 if ferme else .22 - .05 * (i == 4) * 2; e = .42 if not ferme else .62; U.sol_plat(B, S('lie%d' % i, tuple(.5 * a + .5 * b for a, b in zip(c, (.30, .33, .24))) if ferme else c, .10, bevel=0), x0 + e, x1 - e, y0 + e, y1 - e, z)
    x0, x1, y0, y1, hb = 2.9, 6.9, -1.9, 1.3, 3.0; U.murs(B, M, M.t_clair, x0, x1, y0, y1, hb, M.beton, .4); U.pignon(B, M, M.t_clair, x0, x1, y0, y1, hb, .9, 'x', M.toit_f); F, G = FY(y0, x0), FX(x1, y0); U.rideau(B, M, F, .4, 2.2, 2.4, M.t_bleu, .02); U.porte(B, M, F, 2.8, .9, 2.0, M.t_anth, False); U.bandeau_fen(B, M, G, .5, 2.7, 1.3, 2.3, rng, 1.1)
    [(B.cyl(M.beton, 6.1, y, 0, .2, 1.0, 28), B.cyl(M.blanc_g7, 6.1, y, .2, 2.6, .82, 32), B.frustum(M.blanc_g7, 6.1, y, 2.6, 2.95, .85, .15, 32)) for y in (-3.3, -5.4)]; U.conduite(B, M.bleu_v7, [(6.1, -4.1, .6), (6.1, -4.6, .6)], .1); U.conduite(B, M.bleu_v7, [(5.2, -3.3, .6), (3.9, -3.3, .6), (3.9, -1.9, .6)], .1)
    U.conduite(B, M.bleu_v7, [(2.4, -2.2, .72), (2.4, 2.1, .72), (1.2, 2.1, .72), (1.2, 3.0, .60)], .09); U.conduite(B, M.bleu_v7, [(-2.5, -2.4, .72), (-2.5, 2.1, .72), (-1.2, 2.1, .72), (-1.2, 3.0, .5)], .09); U.conduite(B, M.bleu_v7, [(-.05, 2.9, .72), (-.05, 5.4, .72), (1.0, 5.4, .55)], .09)
    if ferme: friche(B, M, rng, h, ((6.4, 6.0, 1.9, .6), (2.4, -5.2, 2.2, .7), (.3, -3.9, 1.6, .5)), 16, 260, lambda x, y, z: (z < .02 and rng.random() < .35) or (z > .2 and rng.random() < .18) or .05 < z < .2 and not (x0 - .3 < x < x1 + .3 and y0 - .3 < y < y1 + .3)); ym = (y0 + y1) / 2; k = .9 / (ym - y0); trou(B, M, (3.3, y0 + .1, hb + .1 * k + .16), (1, 0, 0), (0, 1, k), 1.5, 1.2); carreaux(B, M, G, 1.0, 1.85, .36, -.12); MV.planches(B, M, F, .4, 2.2, 2.4); engin(B, lambda: MI.chargeuse(B, M, -3.8, -4.6, 2, None, M.rouilx), -3.8, -4.6, h, .74, .2); tole(B, M, 2.6, -3.0, h, .5); tole(B, M, 4.2, -2.9, h, 1.2, .8, 0, M.t_anth); fut(B, M, 3.9, -4.6, h); fut(B, M, 4.6, -4.9, h, None, M.rouge7); fut(B, M, 3.4, -5.4, h, .5, M.vert_c7); lierre(B, M, rng, 6.95, .6, .1, 2.6, 10, .1, .4); lierre(B, M, rng, 5.6, -5.9, .2, 2.0, 9, .2, .1); return cloture_site(B, M, .4, 3.6, None, -1.0, -6.0, 6.2)
    MV.tas(B, w, .5, -4.3, 1.35, 1.6, 4); MV.tas(B, w, -4.9, -4.9, .95, .75, 9); engin(B, lambda: MI.chargeuse(B, M, -2.9, -4.7, 2, None, w), -2.9, -4.7, h, .52); R7.fourgonnette(B, M, 1.9, -6.1, 0, M.blanc_g7, False); ouvrier(B, M, 1.0, -2.7, 200, M.orange7, M.bas7[1], rng)


def h_silice(x, y):
    b = MI.bruit; q = math.hypot((x + 2.7) / 5.0, (y - 1.9) / 4.9) + .09 * b(x, y, .5, 5); z = -1.6 * max(0, min(1, (1 - q) / .30)); d = min(x + 8, 8 - y) + .5 * b(x, y, .4, 8); t = max(0, min(1, (2.6 - d) / 2.4)); return z + 1.7 * t * t * (3 - 2 * t) * max(0, min(1, (q - 1) / .16)) * max(0, min(1, (y + 4) / 4)) + .06 * b(x, y, 1.6, 4) * (q > 1)


def silice(B, M, rng, ferme=False):   # sable de silice : lac d'extraction turquoise, drague suceuse et sa conduite flottante, tour de cyclones, grands cônes de sable presque blanc
    import blender_mines_v7 as MV
    h = h_silice; m = MI.m_(M, 'sim7', (.80, .755, .64), .1, .5); t_ = strates('sit7e', (.74, .665, .50), (.70, .62, .455), .47) if ferme else MI.m_(M, 'sit7', (.74, .665, .50), .2, .6); fr = M.frich7; relief(B, h, t_, strates('sir7', (.76, .69, .54), (.66, .55, .38), .42 if ferme else 0), 103, 156, .16, lambda x, y, z, ra: fr if not ferme and z > 1.25 and not ra else None)
    eau = S('eausi7', (.045, .30, .33) if not ferme else (.035, .15, .185), .10, bevel=0); P = [(-2.7 + 5.0 * .97 * math.cos(6.2832 * i / 60), 1.9 + 4.9 * .97 * math.sin(6.2832 * i / 60), -.42) for i in range(60)]; B.add(eau, P, [tuple(range(60))], False)
    x, y, z = -3.6, 2.2, -.42; o = M.orange7   # drague : deux flotteurs, cabine, treuil, élinde à l'avant
    engin(B, lambda: ([B.cub(o, x - 2.0, x + 2.0, y + s * .95 - .36, y + s * .95 + .36, 0, .55) for s in (-1, 1)], B.cub(M.gris_f, x - 1.9, x + 1.9, y - 1.3, y + 1.3, .55, .66), B.cub(M.blanc_g7, x + .5, x + 1.7, y - .65, y + .65, .66, 2.2), B.cub(M.v_sombre, x + .46, x + 1.74, y - .69, y + .69, 1.35, 1.95), B.cub(M.blanc_g7, x + .4, x + 1.8, y - .75, y + .75, 2.2, 2.32), B.cub(M.t_bleu, x - .9, x + .3, y - .5, y + .5, .66, 1.5), [B.barre(M.jaune, (x - 1.2, y + s * .8, .66), (x - 2.0, y + s * .25, 3.0), .16) for s in (-1, 1)], B.barre(M.jaune, (x - 2.0, y - .3, 3.0), (x - 2.0, y + .3, 3.0), .18), B.barre(M.gris_f, (x - .6, y, .9), (x - 3.4, y, -.1), .30), B.barre(M.noir, (x - 2.0, y, 3.0), (x - 3.0, y, .1), .05), U.garde(B, M.jaune, x - 1.9, x + 1.9, y - 1.3, y + 1.3, .66, .75, False)), x, y, lambda a, b: z - .1 * ferme, .92, -.35, 0, .13 * ferme)
    if not ferme: L_ = [(-1.7, 1.5), (-.7, .9), (.3, .9), (1.2, 1.5), (2.1, 2.1), (2.9, 2.4)]; U.conduite(B, M.noir, [(a, b, -.18 if a < 1.6 else .35) for a, b in L_], .13); [U.cylh(B, o, (a, b, -.24), (a + .34, b + .05, -.24), .24, 12) for a, b in ((-1.3, 1.25), (-.4, .88), (.7, 1.15))]
    tx, ty = 4.5, 2.6; [B.barre(M.gris_f, (tx + a, ty + b, 0), (tx + a, ty + b, 5.2), .2) for a in (-1.1, 1.1) for b in (-1.0, 1.0)]; [B.barre(M.gris_f, (tx - 1.1, ty + b, .3), (tx + 1.1, ty + b, 3.2), .1) for b in (-1.0, 1.0)]; [B.barre(M.gris_f, (tx + a, ty - 1.0, .3), (tx + a, ty + 1.0, 3.2), .1) for a in (-1.1, 1.1)]; B.cub(M.galva, tx - 1.3, tx + 1.3, ty - 1.2, ty + 1.2, 3.3, 3.42); U.garde(B, M.jaune, tx - 1.3, tx + 1.3, ty - 1.2, ty + 1.2, 3.42, .9, False)   # tour des cyclones
    [(B.frustum(M.bleu5, tx + a, ty, 3.9, 5.6, .14, .48, 18), B.cyl(M.bleu5, tx + a, ty, 5.6, 6.2, .48, 18)) for a in (-.55, .55)]; ferme or U.conduite(B, M.noir, [(2.9, 2.4, .35), (tx - 1.4, ty, .35), (tx - 1.4, ty, 6.0), (tx - .9, ty, 6.0)], .13); B.frustum(M.galva, tx, ty, 2.2, 3.3, .5, 1.0, 4, rot=.785, smooth=False)
    if ferme:
        for _ in range(110):
            a = rng.uniform(0, 6.28); x, y = -2.7 + 5.0 * .84 * math.cos(a), 1.9 + 4.9 * .84 * math.sin(a); (math.sin(a * 3) > -.2) and [B.barre(M.herbe7, (x + d, y + d * .6, -.6), (x + d * 1.5, y + d * .6, rng.uniform(.1, .6)), .045) for d in (-.12, 0, .12)]
        friche(B, M, rng, h, ((-6.9, 6.8, 3.2, .85), (-4.4, 7.1, 2.8, .8), (-7.0, 4.0, 2.7, .75), (3.9, 6.2, 3.2, .9), (6.4, 4.4, 2.6, .8), (6.8, -1.0, 2.4, .75), (6.2, -4.6, 2.6, .8), (-6.4, -4.6, 2.4, .75)), 26, 420, lambda x, y, z: z > -.1); MI.tapis(B, M, (4.5, 2.2, 1.7), (4.3, -.4, 3.2), .7, (.8,), M.gris_f); MI.tapis(B, M, (4.2, -1.2, 1.5), (3.9, -3.7, .3), .7, (.1,), M.gris_f); fut(B, M, 1.6, -4.6, h); fut(B, M, 2.3, -4.9, h, None, M.rouge7); fut(B, M, 1.2, -5.5, h, .5, M.vert_c7); tole(B, M, 2.7, -2.4, h, .4); tole(B, M, 5.4, -3.0, h, 1.2, .8, 0, M.t_anth); lierre(B, M, rng, 5.6, 1.6, .1, 3.2, 12, .1, .1); return cloture_site(B, M, 1.6, 4.8, -2.4, 3.0)
    MI.tapis(B, M, (4.5, 2.2, 1.7), (4.0, -3.4, 5.0), .7, (.55,)); MV.tas(B, m, 3.9, -3.9, 2.95, 4.0, 4); 
    benne_chargee(B, M, -6.9, -5.5, m, .74); engin(B, lambda: MI.chargeuse(B, M, 1.2, -6.2, 0, None, m), 1.2, -6.2, lambda a, b: .05, .60, .55)


def benne_chargee(B, M, x, y, m, k=.85, cab=2, rot=0.0):   # ensemble tracteur et benne chargé de la matière m
    old = M.mineral[2]; M.mineral[2] = m; engin(B, lambda: (U.camion(B, M, x, y, 0, M.t_gris, M.caisses[cab], 5.0, 'benne'), chargement(B, m, x, y, 0, 5.0)), x, y, lambda a, b: .06, k, rot); M.mineral[2] = old


def h_argile(x, y):
    b = MI.bruit; q = min(x + 7.0, 1.2 - x, y + 4.0, 6.9 - y) + .5 * b(x, y, .4, 13); z = -sum(.72 * (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (q - a) / .75))) for a in (0, 1.25, 2.4)); z += .05 * math.sin(x * 9 + b(x, y, .5, 2) * 2) * (z < -.3)
    if y < .4: a = max(0, min(1, (1.25 - abs(x + 3.4)) / .4)); z += (max(-2.16, min(0, (-4.0 - y) * .74)) - z) * a if y > -4.3 else 0
    return z


def argile(B, M, rng, ferme=False):   # argile : fouille basse aux flancs lissés par le godet, ocre orangé, broyeur à mottes, hangar de maturation couvert de tuiles, briques sur palettes
    import blender_mines_v7 as MV
    h = h_argile; m = MI.m_(M, 'arm7', (.44, .20, .085), .25, .6); r_ = strates('arr7', (.47, .225, .10), (.36, .20, .115), .45 if ferme else 0); t_ = M.frich7 if ferme else MI.m_(M, 'art7', (.36, .215, .125), .4, .8); f_ = MI.m_(M, 'arf7', (.42, .195, .09), .3, .6)
    relief(B, h, t_, r_, 109, 156, .075, lambda x, y, z, ra: r_ if z < -.12 and ferme else (f_ if z < -.12 else None))
    x0, x1, y0, y1, hh = 1.7, 7.0, 2.0, 6.9, 3.6; B.cub(M.bardage7, x0, x1, y1 - .2, y1, 0, hh); [B.barre(M.bois5, (x, y0 + .15, 0), (x, y0 + .15, hh), .24) for x in (x0 + .15, 3.5, 5.2, x1 - .15)]; [B.barre(M.bois5, (x, 4.4, 0), (x, 4.4, hh), .22) for x in (x0 + .15, x1 - .15)]; B.barre(M.bois5, (x0, y0 + .15, hh - .12), (x1, y0 + .15, hh - .12), .2); U.pignon(B, M, M.bardage7, x0, x1, y0, y1, hh, 1.5, 'x', M.tuile7); [B.cub(M.beton, x0 + .1, x1 - .1, y1 - .45, y1 - .2, 0, 1.6)]
    if ferme:
        U.sol_plat(B, S('eauar7', (.13, .135, .075), .12, bevel=0), -5.4, -.6, -2.6, 5.2, -1.30); friche(B, M, rng, h, ((-6.8, 6.7, 3.0, .85), (-6.9, .4, 2.6, .8), (.9, 6.6, 2.4, .75), (6.6, -.2, 2.4, .75), (-4.8, 4.9, 1.6, .5), (2.0, -.6, 1.9, .6)), 28, 400, lambda x, y, z: z > -1.1 and not (x > 1.5 and y > 1.8)); epave_pelle(B, M, -2.9, .35, h, .70, .0, 1); G0 = lambda x, y: 0; engin(B, lambda: concasseur7(B, M, 4.3, -4.5, 0, [], M.t_vert6), 4.3, -4.5, G0, .7); MI.tapis(B, M, (6.3, -4.5, 1.15), (5.55, -.9, 2.1), .7, (.35, .85), M.gris_f); ym = (y0 + y1) / 2; k = 1.5 / (ym - y0); trou(B, M, (2.3, y0 + .5, hh + .5 * k + .16), (1, 0, 0), (0, 1, k), 1.5, 1.4, False); [tole(B, M, a, b, G0, c, .7, 0, M.tuile7) for a, b, c in ((2.6, 1.0, .4), (3.4, 1.4, 1.2))]; trou(B, M, (5.1, y0 + .1, hh + .1 * k + .16), (1, 0, 0), (0, 1, k), 1.1, .9, False); fut(B, M, .6, -5.2, h); fut(B, M, 1.3, -5.5, h, None, M.rouge7); fut(B, M, .3, -4.4, h, .5, M.bleu5); gravats(B, M, -6.2, -5.4, rng, h, 9, .7, M.brique7); tole(B, M, 5.9, -5.8, h, .3); lierre(B, M, rng, 6.9, 2.1, .1, 3.4, 12, .12, .1); lierre(B, M, rng, 2.6, -5.2, .1, 1.8, 8, .2, .1); return cloture_site(B, M, -5.0, -1.8, -3.0, 1.4)
    MV.tas(B, m, 4.3, 4.5, 2.0, 2.2, 2); engin(B, lambda: pelle7(B, M, -2.9, .35, 1), -2.9, .35, h, .68, .0); tombereau7(B, M, -2.5, -5.35, lambda x, y: .03, .68, 0, m)
    engin(B, lambda: concasseur7(B, M, 4.3, -4.5, 0, [], M.t_vert6), 4.3, -4.5, lambda x, y: 0, .7); MI.tapis(B, M, (6.3, -4.5, 1.15), (5.2, 2.6, 3.0), .7, (.35, .7)); MV.tas(B, m, 1.0, -5.9, 1.0, 1.0, 6)
    for i in range(1):   # briques cuites sur palettes
        for j in range(2): z = .12 + 1.05 * j; B.cub(M.bois5, -6.9 + 1.15 * i, -5.9 + 1.15 * i, -6.5, -5.5, z - .1, z); B.cub(M.brique7, -6.87 + 1.15 * i, -5.93 + 1.15 * i, -6.47, -5.53, z, z + .9)
    ouvrier(B, M, 2.1, -6.3, 20, M.orange7, M.bas7[1], rng)


def h_calcaire(x, y):
    b = MI.bruit; q = y + .30 * b(x, y, .5, 19) + .10 * b(x, y, 2.4, 3) + .10 * abs(math.sin(x * 3.1)); a = max(0, min(1, (3.3 + .5 * b(x, y, .5, 4) - x) / .7)); st = lambda c: max(0, min(1, (q - c) / .24)); return a * (3.5 * st(2.7) + 2.9 * st(5.2)) + .12 * b(x, y, 1.4, 6) * (q > 5.4) * a


def calcaire(B, M, rng, ferme=False):   # calcaire : haute paroi blanche abattue à l'explosif, foreuse sur la banquette, blocs au pied, concasseur, four à chaux
    import blender_mines_v7 as MV
    h = h_calcaire; m = MI.m_(M, 'cam7', (.70, .675, .60), .2, .7); r_ = strates('car7', (.71, .685, .61), (.56, .515, .43), .30 if ferme else 0); t_ = MI.m_(M, 'cat7', (.56, .525, .45), .25, .7); v = M.frich7; relief(B, h, t_, r_, 97, 170, .16, lambda x, y, z, ra: v if (z > 5.6 and not ra) or (ferme and not ra and MI.bruit(x, y, .55, 9) > -.12) else None)
    [MV.bloc(B, m, x, y, r, rng) for x, y, r in ((-6.6, 1.7, .55), (-5.4, 2.1, .4), (-1.0, 1.9, .5), (.4, 2.0, .62), (1.5, 1.6, .38), (-6.9, .5, .36), (2.4, 2.1, .45))]
    B.cyl(M.beton, 5.6, 4.9, 0, .4, 2.0, 32); B.lathe(M.beton_c, 5.6, 4.9, [(1.75, .4), (1.6, 4.6), (1.25, 7.6)], 36, closed=False); [B.cyl(M.gris_f, 5.6, 4.9, z, z + .14, q, 32) for z, q in ((1.6, 1.74), (3.2, 1.68), (4.8, 1.60))]; B.cyl(M.galva, 5.6, 4.9, 5.6, 5.72, 2.15, 28); K = [V((5.6 + 2.1 * math.cos(6.2832 * i / 14), 4.9 + 2.1 * math.sin(6.2832 * i / 14), 5.72)) for i in range(14)]; [(B.barre(M.jaune, a, a + V((0, 0, .95)), .05), B.barre(M.jaune, a + V((0, 0, .95)), b + V((0, 0, .95)), .05)) for a, b in zip(K, K[1:] + K[:1])]; B.cyl(M.t_gris, 5.6, 4.9, 7.6, 8.8, 1.45, 28); B.frustum(M.gris_f, 5.6, 4.9, 8.8, 9.3, 1.5, .4, 28); bf(B, M.noir, FY(3.2, 4.9), 0, 1.4, .4, 1.9, -.02, .3)   # four à chaux droit
    MI.tapis(B, M, (4.0, -.8, 1.0), (5.3, 3.4, 8.1), .7, (.42, .75)); B.cub(M.beton, 3.3, 4.7, -1.7, -.3, 0, .3); B.frustum(M.jaune, 4.0, -1.0, .3, 1.35, .45, .95, 4, rot=.785, smooth=False); U.silo(B, M, 6.4, .3, 4.8, .85, ech=False)
    if ferme: friche(B, M, rng, h, ((-6.6, 6.8, 2.8, .85), (-3.6, 7.0, 2.5, .8), (-.6, 6.8, 2.7, .8), (-5.6, 3.9, 1.7, .55), (.6, 4.0, 1.5, .5), (-5.2, -3.6, 2.8, .9), (6.2, -3.6, 2.6, .8), (-3.4, .4, 1.8, .6)), 30, 420, lambda x, y, z: not (x > 3.4 and y > -.9)); engin(B, lambda: ([B.cub(M.noir, -5.0 + a - .3, -5.0 + a + .3, 3.1, 4.9, 0, .5) for a in (-.6, .6)], B.cub(M.orange7, -5.7, -4.3, 3.5, 4.9, .5, 1.6), B.cub(M.v_sombre, -5.6, -4.9, 3.45, 4.2, 1.6, 2.4), [B.barre(M.gris_f, (-4.6 + d, 3.05, .9), (-4.6 + d, 3.05, 5.2), .1) for d in (-.22, .22)], [B.barre(M.gris_f, (-4.82, 3.05, z), (-4.38, 3.05, z + .35), .07) for z in (.95, 1.65, 2.35, 3.05, 3.75, 4.45)], B.cyl(M.galva, -4.6, 2.78, .25, 4.3, .07, 10), B.cub(M.jaune, -4.85, -4.35, 2.6, 3.0, 3.7, 4.3), B.cyl(M.noir, -4.6, 2.78, -.05, .32, .16, 12), B.barre(M.orange7, (-4.6, 3.8, 1.4), (-4.6, 3.1, 2.8), .2)), -5.0, 4.0, h, .85, 0, .02); engin(B, lambda: concasseur7(B, M, .2, -.9, 0, [], M.t_bleu), .2, -.9, lambda x, y: 0, 1.0); fut(B, M, 2.0, -3.4, h); fut(B, M, 2.7, -3.7, h, None, M.rouge7); fut(B, M, 1.8, -4.5, h, .5, M.vert_c7); tole(B, M, -2.6, -3.2, h, .4); tole(B, M, 3.7, -3.4, h, 1.2, .9, 0, M.t_anth); gravats(B, M, 4.0, -5.0, rng, h, 9); lierre(B, M, rng, 4.4, 3.4, .3, 4.6, 18, .5, .3); lierre(B, M, rng, 6.4, -.6, .1, 2.6, 9, .25, .1); flaque(B, M, -3.2, -2.0, 1.2, .7, .08); return cloture_site(B, M, -2.2, 1.0, 1.8, -.4, xd=6.2)
    engin(B, lambda: ([B.cub(M.noir, -5.0 + a - .3, -5.0 + a + .3, 3.1, 4.9, 0, .5) for a in (-.6, .6)], B.cub(M.orange7, -5.7, -4.3, 3.5, 4.9, .5, 1.6), B.cub(M.v_sombre, -5.6, -4.9, 3.45, 4.2, 1.6, 2.4), [B.barre(M.gris_f, (-4.6 + d, 3.05, .9), (-4.6 + d, 3.05, 5.2), .1) for d in (-.22, .22)], [B.barre(M.gris_f, (-4.82, 3.05, z), (-4.38, 3.05, z + .35), .07) for z in (.95, 1.65, 2.35, 3.05, 3.75, 4.45)], B.cyl(M.galva, -4.6, 2.78, .25, 4.3, .07, 10), B.cub(M.jaune, -4.85, -4.35, 2.6, 3.0, 3.7, 4.3), B.cyl(M.noir, -4.6, 2.78, -.05, .32, .16, 12), B.barre(M.orange7, (-4.6, 3.8, 1.4), (-4.6, 3.1, 2.8), .2)), -5.0, 4.0, h, .85, 0, .02)   # foreuse
    engin(B, lambda: concasseur7(B, M, .2, -.9, 0, [], M.t_bleu), .2, -.9, lambda x, y: 0, 1.0); MI.tapis(B, M, (3.3, -.9, 1.5), (3.4, -4.0, 2.9), .7, (.6,)); MV.tas(B, m, 3.5, -4.6, 2.0, 2.4, 2); MV.tas(B, m, -2.4, 1.5, 1.4, 1.5, 6)
    engin(B, lambda: pelle7(B, M, -2.4, 4.0), -2.4, 4.0, h, .60, .05); benne_chargee(B, M, -6.4, -5.3, m, .92, 1); ouvrier(B, M, .9, -6.2, 100, M.orange7, M.bas7[1], rng)


def h_graphite(x, y):
    b = MI.bruit; X, Y = x + 4.6, y - 4.6; q = math.hypot(X / 5.4, Y / 4.6) + .10 * b(x, y, .45, 7) + .03 * b(x, y, 1.7, 3); z = 5.6 * max(0, 1 - q ** 2.4) + .35 * b(x, y, .9, 4) * (q < .95); return z * max(0, min(1, (y - 1.75 - .16 * b(x, y, 1.2, 2)) / .32))


def berline(B, M, px, c, s_=0): B.frustum(M.gris_f, px, c, .5, 1.35, .72, .95, 4, rot=.785, smooth=False); [U.cylh(B, M.noir, (px + s_ * .30, c + d, .38), (px + s_ * .44, c + d, .38), .22, 12) for s_ in (-1, 1) for d in (-.4, .4)]; B.cub(M.noir, px - .55, px + .55, c - .55, c + .55, 1.33, 1.37)


def graphite(B, M, rng, ferme=False):   # graphite : galerie d'accès percée dans un massif noir, rame de berlines sur rails, atelier de flottation sombre, tas gris-noir luisant, grands sacs blancs
    import blender_mines_v7 as MV
    h = h_graphite; m = S('grm7', (.030, .032, .038), .38, metal=.35, bevel=0); r_ = strates('grr7', (.075, .075, .083), (.13, .122, .118), .40 if ferme else 0); t_ = MI.m_(M, 'grt7', (.175, .165, .155), .4, .9); v = M.frich7; relief(B, h, t_, r_, 61, 156, .15, lambda x, y, z, ra: v if (z > 5.0 and not ra) or (ferme and not ra and MI.bruit(x, y, .55, 9) > -.12) else r_ if z > .5 else None)
    px, py = -4.4, 1.35; B.cub(M.beton_c, px - 2.3, px - 1.35, py, py + 1.3, 0, 3.5); B.cub(M.beton_c, px + 1.35, px + 2.3, py, py + 1.3, 0, 3.5); B.cub(M.beton_c, px - 1.35, px + 1.35, py, py + 1.3, 2.9, 3.5); B.cub(M.beton, px - 2.5, px + 2.5, py - .12, py + 1.4, 3.5, 3.72); B.cub(M.noir, px - 1.35, px + 1.35, py + .9, py + 1.3, 0, 2.9)   # portail de béton
    U.sol_plat(B, MI.m_(M, 'ballast7', (.30, .29, .27), .4, 1.2), px - 1.05, px + 1.05, -6.7, py + .9, .08); [B.barre(M.alu_c, (px + s_ * .40, py + .9, .24), (px + s_ * .40, -6.7, .24), .12) for s_ in (-1, 1)]
    [B.cub(M.bois5, px - .85, px + .85, y, y + .26, .08, .18) for y in [py + .5 - .62 * i for i in range(14)]]
    x0, x1, y0, y1, hh = 1.0, 7.0, 2.2, 6.9, 4.4; U.murs(B, M, M.t_anth, x0, x1, y0, y1, hh, M.beton, .7); U.pignon(B, M, M.t_anth, x0, x1, y0, y1, hh, 1.4, 'x', M.toit_f, sky=0 if ferme else 3); F, G = FY(y0, x0), FX(x1, y0); U.rideau(B, M, F, 1.85, 3.75, 2.8, M.t_gris, .02); U.vitrage_atelier(B, M, F, 4.1, 5.6, 1.6, 3.3, rng, -.03); U.vitrage_atelier(B, M, G, .7, 4.0, 1.8, 3.4, rng, -.03)
    bf(B, M.beton_c, F, .10, 1.72, 2.45, 4.0, -.06, 0); bf(B, M.noir, F, .22, 1.60, 2.57, 3.9, -.08, 0); MI.tapis(B, M, (.15, -1.7, .9), (1.9, 2.25, 3.45), .7, (.5,)); [B.barre(M.gris_f, (-.3 + a, -2.1 + b, 0), (-.3 + a, -2.1 + b, 1.5), .14) for a in (-.6, .6) for b in (-.6, .6)]; B.cub(M.noir, -.95, .35, -2.75, -1.45, 1.98, 2.03); B.frustum(M.jaune, -.3, -2.1, 1.0, 2.0, .5, 1.1, 4, rot=.785, smooth=False)
    if ferme:   # galerie murée : parpaings, grille et panneau
        B.cub(M.brique_g7, px - 1.35, px + 1.35, py + .25, py + .5, 0, 2.9); [bf(B, M.beton_c, FY(py + .25, px - 1.35), 0, 2.7, z, z + .03, -.01, 0) for z in [.29 * i for i in range(1, 10)]]; bf(B, M.blanc, FY(py + .25, px), -.45, .45, 1.3, 2.0, -.05, 0); bf(B, M.rouge, FY(py + .25, px), -.35, .35, 1.53, 1.75, -.07, 0)
        friche(B, M, rng, h, ((-6.6, 5.6, 2.8, .85), (-3.4, 6.2, 2.6, .8), (-1.4, 4.4, 2.2, .7), (-6.5, -4.4, 2.4, .75), (6.2, -4.6, 2.4, .75), (6.3, -.9, 2.0, .65)), 28, 400, lambda x, y, z: not (x > .8 and y > 2) and not (abs(x - px) < 2.4 and 1.2 < y < 2.8)); berline(B, M, px, -1.0); berline(B, M, px, -2.9); engin(B, lambda: decale(B, lambda: berline(B, M, -2.3, -4.4), (-2.3, -4.4), 1, .72, -1.45, 0), -2.3, -4.4, lambda x, y: .1, 1, .5); ym = (y0 + y1) / 2; k = 1.4 / (ym - y0); trou(B, M, (3.6, y0 + .35, hh + .35 * k + .16), (1, 0, 0), (0, 1, k), 1.7, 1.4); MV.planches(B, M, F, 1.85, 3.75, 2.8); carreaux(B, M, F, 4.5, 2.3, .34, -.14); carreaux(B, M, F, 5.0, 2.8, .26, -.14); carreaux(B, M, G, 1.4, 2.5, .36, -.14); carreaux(B, M, G, 3.1, 2.8, .3, -.14); tole(B, M, 3.6, .9, h, .3); tole(B, M, 4.9, .4, h, 1.2, .8, 0, M.t_anth); fut(B, M, 1.6, -2.4, h); fut(B, M, 2.3, -2.7, h, None, M.rouge7); fut(B, M, 1.3, -3.4, h, .5, M.bleu5); lierre(B, M, rng, 6.95, 5.8, .1, 3.8, 14, .1, .5); lierre(B, M, rng, px + 1.9, py - .15, .1, 3.2, 12, .3, .1); flaque(B, M, 3.6, -4.2, 1.3, .7, .12); gravats(B, M, -1.0, -5.6, rng, h); return cloture_site(B, M, -.4, 2.8, .8, 1.6)
    [B.cub(M.lampe, px - 1.2, px - 1.05, py + .3, py + .5, 2.4, 2.6)]; ly = .1; B.cub(M.jaune, px - .55, px + .55, ly - .95, ly + .95, .45, 1.25); B.cub(M.jaune, px - .55, px + .55, ly - .1, ly + .9, 1.25, 2.1); B.cub(M.v_sombre, px - .58, px + .58, ly + .05, ly + .75, 1.45, 1.95); [U.cylh(B, M.noir, (px + s_ * .30, ly + d, .4), (px + s_ * .44, ly + d, .4), .26, 14) for s_ in (-1, 1) for d in (-.6, .6)]   # locotracteur et berlines
    for i in range(2):
        c = ly - 2.15 - 2.1 * i; berline(B, M, px, c); B.frustum(m, px, c, 1.33, 1.75, .80, .2, 4, rot=.785, smooth=False); B.barre(M.gris_f, (px, c + .65, .6), (px, c + 1.45, .6), .1)
    MV.tas(B, m, 1.3, -5.0, 1.75, 2.1, 4); engin(B, lambda: MI.chargeuse(B, M, 5.0, -4.6, 2, None, m), 4.7, -4.7, lambda x, y: 0, .82); [(B.cub(M.bois5, 4.1 + 1.05 * i, 5.0 + 1.05 * i, y, y + .9, .02, .12), B.cub(M.blanc_g7, 4.12 + 1.05 * i, 4.98 + 1.05 * i, y + .02, y + .88, .12 + .95 * j, 1.0 + .95 * j)) for i in range(3) for y in (-.2,) for j in range(2 - (i == 2))]; ouvrier(B, M, 3.2, -.6, -20, M.orange7, M.bas7[1], rng)


def gaz_e(B, M, rng):   # puits de gaz épuisé : sphère et colonne rongées par la rouille, têtes de puits obturées, local éventré, clôture couchée, portail et panneau
    import blender_mines_v7 as MV
    def apres(B, M, rng):
        cloture_u(B, M, 1.5, 5.7, 3.0, 3.4, (-3.6, -1.2)); trou(B, M, (-6.3, -5.2, 3.0), (1, 0, 0), (0, 1, 0), 1.7, 1.7); carreaux(B, M, FY(-5.4, -6.7), 2.6, 1.6, .42); tole(B, M, -2.0, -4.3, SOL0, .5); tole(B, M, -1.2, -5.0, SOL0, 1.3, .8, 0, M.t_anth)
        fut(B, M, .2, -3.9); fut(B, M, .95, -3.6, SOL0, None, M.rouge7); fut(B, M, .7, -4.8, SOL0, .5, M.vert_c7); flaque(B, M, 1.3, .9, 1.3, .8, .105); gravats(B, M, 3.4, -4.6, rng); lierre(B, M, rng, -1.4, -.25, .2, 4.6, 16, .45, .15); lierre(B, M, rng, 6.4, 2.4, .1, 3.4, 11, .3, .3); lierre(B, M, rng, -2.95, -3.6, .1, 2.6, 12, .1, .6)
    MV.ferme(MV.SI.gaz, apres, ((-6.2, -1.6, 2.4, .75), (.6, 6.6, 2.4, .75), (6.2, -5.0, 2.0, .65)), ((-5.6, 3.4), (-3.6, .2), (-1.6, -3.4), (.8, 1.8), (2.4, -.4), (5.6, -.4), (-2.2, -5.9), (6.3, 1.0)), lambda x, y: not (-6.9 < x < -2.8 and -5.6 < y < -2.6), rouiller)(B, M, rng)


CIEL = {'cuivre7': cuivre, 'nickel7': nickel, 'bauxite7': bauxite, 'lithium7': lithium, 'silice7': silice, 'argile7': argile, 'calcaire7': calcaire, 'graphite7': graphite}


PU.TR.setdefault('N', [((0, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (1, 1))])
CAT = {'nucleaire7': (3, 3, nucleaire, 350), 'port7': (2, 2, port(True), 430), 'port7_x': (2, 2, port(False), 430), 'capitainerie7': (1, 1, capitainerie, 560), 'voilerie7': (1, 1, voilerie, 560), 'potasse7': (1, 1, potasse, 560), 'petrole7': (1, 1, petrole, 560), 'petrole7_epu': (1, 1, petrole_e, 560), 'gaz7': (1, 1, gaz, 560), 'phosphate7': (1, 1, phosphate, 560), 'phosphate7_epu': (1, 1, phosphate_e, 560), 'gaz7_epu': (1, 1, gaz_e, 560), **{k: (1, 1, f, 560) for k, f in CIEL.items()}, **{k + '_epu': (1, 1, (lambda f: lambda B, M, rng: (rouiller(M), f(B, M, rng, True))[1])(f), 560) for k, f in CIEL.items()}}


def matieres(base):
    def f():
        M = R7.matieres7(base)(); s = lambda n, c, r=.6, **k: S(n + '7', c, r, bevel=0, **k); M.coque7 = coque('coque7', (.60, .585, .545)); M.gaz7 = L.C.mat_gazon('gaz7', (.105, .165, .042), (.165, .235, .065)) if hasattr(L, 'C') else M.pre7
        M.rouge7 = S('rouge7', (.42, .075, .045), .5); M.vert_c7 = S('vertc7', (.07, .27, .20), .5); M.eau_m7 = s('eaum', (.05, .12, .17), .28); M.algue7 = s('algue', (.05, .07, .04), .9); M.antif7 = s('antif', (.075, .11, .20), .7); M.teck7 = L.mat_lames('teck7', (.50, .34, .20), (.42, .28, .16), .12); M.pont7 = s('pont', (.72, .72, .69), .6)
        M.cedre7 = L.mat_lames('cedre7', (.70, .53, .35), (.62, .46, .29), .16); M.lames7 = L.mat_lames('lames7', (.56, .43, .29), (.50, .37, .24), .16); M.bleu_l7 = L.mat_lames('bleul7', (.20, .31, .37), (.17, .27, .33), .18); M.bleu_v7 = s('bleuv', (.09, .24, .38), .85); M.toc7 = s('tocr', (.76, .73, .65), .9); M.toile7 = s('voile', (.78, .78, .75), .8); M.sable7 = U.mat_sol('sable7', (.55, .46, .32), .2, .6); M.oyat7 = [s('oy%d' % i, c, .95) for i, c in enumerate(((.20, .27, .10), (.32, .37, .16), (.46, .43, .22)))]
        M.t_vert6 = U.mat_tole('t_vert6', (.13, .30, .23), salete=.4) if not hasattr(M, 't_vert6') else M.t_vert6; M.rouille6 = M.rouille if not hasattr(M, 'rouille6') else M.rouille6; return M
    return f


def pylone_net(i, ppc, sm, out, ref):
    """Pylône de blender_reseau_v7 sans herbe : massifs, structure et ombre portée seuls (l'ombre est mesurée sur un sol gris, puis posée en noir bleuté translucide). Cadrage et accroches de l'image `ref`."""
    import json, shutil; import numpy as np; from PIL import Image
    j = json.load(open(os.path.join(ref, 'u5_%s.json' % i))); ppc = ppc or j['ppc']; R7.touffe = lambda *a, **k: None; R7.SOL[0] = False; fn = R7.CAT[i][2]; mg = int(24 * ppc / 396)
    def scene(p, sm_, hm):
        cam = U.C.camera_case(U.CASE, (1, 1), p, hm, marge_px=int(24 * p / 396)); sc, co = L.preparer(cam, sm_, 5.0, .05); U.C.verifier_camera(sc, co, cam, U.CASE, (1, 1), p); M = U.matieres(); B = U.Bt(i); B.fum = []; fn(B, M, random.Random(sum(map(ord, i)) + 5)); return sc, co, cam, B
    sc, co, cam, B = scene(200, 8, 30.0); top = max(v[2] for sl in B.g.values() for v in sl['v']); sc, co, cam, B = scene(ppc, sm, top + 1.0); B.finish(sc.collection, recalc=False); W, H = cam['res']; st = [o for o in sc.collection.all_objects if o.type == 'MESH']; t = os.path.join(out, '_t_%s_' % i)
    U.C.rendre(sc, t + 'a.png'); U.G.post(t + 'a.png'); G = U.Bt('sol'); U.sol_plat(G, S('gris_mesure', (.5, .5, .5), 1.0, bevel=0), -40, 40, -40, 40, 0); G.finish(sc.collection, recalc=False)
    for o in st: o.visible_camera = False
    U.C.rendre(sc, t + 'b.png'); a = np.array(Image.open(t + 'a.png').convert('RGBA')).astype(float); b = np.array(Image.open(t + 'b.png').convert('RGB')).astype(float).mean(axis=2) / 255.; [os.remove(t + q) for q in ('a.png', 'b.png')]
    lin = np.where(b <= .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4); ref_ = np.percentile(lin, 90); om = np.clip(1 - lin / ref_, 0, 1); om = np.clip((om - .05) / .95, 0, 1); yc = H - mg - ppc / 4; k = ppc / (16 * 2 ** .5); Y, X = np.mgrid[0:H, 0:W]; u, v = (X + .5 - W / 2) / k, -(Y + .5 - yc) / k * 2; x, y = (u - v) / 2 ** .5, (u + v) / 2 ** .5
    e = np.clip((7.9 - np.maximum(abs(x), abs(y))) / 2.4, 0, 1); al = .62 * om ** .8 * e * e * (3 - 2 * e); f = a[..., 3] / 255.; n = f + al * (1 - f); q = np.zeros_like(a); q[..., :3] = (a[..., :3] * f[..., None] + np.array((20, 27, 38.)) * (al * (1 - f))[..., None]) / np.maximum(n, 1e-4)[..., None]; q[..., 3] = n * 255
    z0 = H - round(j['res'][1] * ppc / j['ppc']); q = q[z0:]
    for c in (mg, W - mg - 3): q[int(yc - z0), c:c + 3] = (70, 74, 72, 48)   # repères d'ancrage, presque invisibles
    os.makedirs(out, exist_ok=True); Image.fromarray(q.clip(0, 255).astype('uint8')).save(os.path.join(out, 'u5_%s.png' % i)); shutil.copy(os.path.join(ref, 'u5_%s.json' % i), os.path.join(out, 'u5_%s.json' % i)); print('OK', i, W, H - z0, 'ombre max', round(float(al.max()), 2), flush=True)


def tout(base):   # palette du fichier, complétée par celle des mines v7 (clôtures, portails, friches)
    import blender_mines_v7 as MV
    def f():
        N = matieres(base)(); [setattr(N, k, v) for k, v in vars(MV.matieres_m(base)).items() if not hasattr(N, k)]; s = lambda n, c, r=.6, **k: S(n + '7', c, r, bevel=0, **k)
        N.blanc_g7 = s('blg', (.60, .60, .575), .5); N.vert_p = s('vertp', (.055, .175, .125), .5); N.or_p7 = s('orp', (.60, .30, .035), .45); N.boue_r7 = s('bour', (.33, .085, .05), .18); N.bardage7 = L.mat_lames('bard7', (.30, .21, .13), (.24, .165, .10), .2); N.brique7 = L.mat_lames('briq7', (.46, .19, .11), (.40, .16, .09), .13); N.brique_g7 = s('brig', (.33, .325, .31), .9); N.tuile7 = getattr(N, 'tuile6', None) or L.mat_lames('tuil7', (.46, .19, .11), (.36, .14, .08), .32); N.creme7 = s('creme', (.66, .635, .55), .5); N.flamme7 = s('flam', (1, .55, .18), .5, emission=((1.0, .46, .10), 4.0)); N.frich7 = MI.m_(N, 'frich7', (.088, .112, .031), .9)
        N.phos_r7 = strates('phosr7', (.60, .515, .37), (.44, .345, .225)); N.phos_v7 = strates('phosv7', (.52, .445, .32), (.38, .30, .20), .54); N.phos_t7 = MI.m_(N, 'phost7', (.255, .185, .118), .4, .9); N.phos_m7 = MI.m_(N, 'phosm7', (.64, .555, .41), .2, .7); return N
    return f


if __name__ == '__main__':
    import blender_mines_v7 as MV
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=30); ap.add_argument('--aero', type=float, default=33.5); ap.add_argument('--out', default='/dev/shm/g2'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); AERO[0] = a.aero; MV.BA.LOTS.update(CAT); base = U.matieres; MV.BASE[0] = base; U.matieres = tout(base)
    for i in a.id.split(',') if a.id else CAT:
        if i.startswith('pylone7'): pylone_net(i, a.ppc, a.samples, a.out, '/dev/shm/g2'); continue
        MV.BA.rendre(i, a.ppc, a.samples, a.out)   # .json : `enseigne` et `fum` séparés
