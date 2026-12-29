"""Moteur 6 : HABITAT à volumes réellement différents (audit « ville entière » : habitat cloné). Chaque plan est un volume distinct (pas une variante de teinte) :
rangées de maisons de ville mitoyennes (hauteurs et toits différents d'une maison à l'autre), barres à coursives, plots, résidences en U autour d'une cour, immeuble d'angle à tourelle,
maison mansardée étroite, loft de brique, chalet, villa en L, bungalow, maison à cubes décalés. Même caméra, soleil et étalonnage que blender_bat_gen.py ; constructeur de blocs : blender_bat_equip.masse().
Repère : façade gauche visible −Y (soleil), façade droite +X (ombre) ; ce qui est bas va à −X."""
import math
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import face_moins_y, face_plus_x, boite_f, balcon_dalle, garde_corps_fer, arbre, buisson, sol_plat
import blender_bat_equip as EQ
from blender_bat_equip import parcelle_n, masse, auvent
from blender_bat_equip2 import cheminee_i

H = {}   # rempli par blender_bat_gen.py : {'mat_mur': fonction}


def murs(M, p):
    mm = H['mat_mur']; lst = p.get('murs') or [(p.get('mat', 'enduit'), p.get('teinte', 'blanc'))]
    M.murs = [mm('mur_%s_%d' % (p.get('id', 'h'), i), dict(mat=m, teinte=t), p.get('salete', 0.3 + 0.1 * i)) for i, (m, t) in enumerate(lst)]


def blk(x0, x1, y0, y1, nf, mur, **k):
    d = dict(chainage=True, x0=x0, x1=x1, y0=y0, y1=y1, nf=nf, hf=3.0, hr=3.5, mur=mur, pas=2.6, lw=0.6, marge=0.9, sock=0.0, toit='plat', corniche=False, bandeaux=True, nu=True); d.update(k); return d


def jardin_bord(B, M, rng, x0, x1, y0, y1):
    sol_plat(B, M.gazon, x0, x1, y0, y1, 0.012)


def haie(B, M, x0, x1, y0, y1, h=0.8): B.cub(M.feuille, x0, x1, y0, y1, 0.0, h, sans='z')


def porte(B, M, F, a, b, h=2.3, marches=2):
    B.qo(M.v_porte, [F.p(a, 0.0, 0.2), F.p(b, 0.0, 0.2), F.p(b, h, 0.2), F.p(a, h, 0.2)], F.n)
    boite_f(B, M.cadre_b, F, a - 0.1, a, 0.0, h + 0.1, -0.08, 0.2); boite_f(B, M.cadre_b, F, b, b + 0.1, 0.0, h + 0.1, -0.08, 0.2); boite_f(B, M.cadre_b, F, a - 0.1, b + 0.1, h, h + 0.12, -0.1, 0.2)
    for k in range(marches): boite_f(B, M.pierre_l, F, a - 0.2 - 0.12 * k, b + 0.2 + 0.12 * k, 0.0, 0.14 * (marches - k), -0.28 * (k + 1), 0.0)


# ------------------------------------------------------------------------------------------------------------------------------------------------------------ plans
def p_rangee(B, M, rng, p):
    """Trois maisons de ville mitoyennes : largeurs, hauteurs, couleurs et toits différents (rangée « vivante »)."""
    parcelle_n(B, M, 1, 1); murs(M, p)
    xs = p.get('xs', (-4.0, -1.3, 1.5, 4.0)); nfs = p.get('nfs', (3, 4, 3)); rises = p.get('rises', (1.6, 2.2, 1.4)); toits = p.get('toits', ('pignon_y', 'pignon_y', 'pignon_y'))
    top = 0
    for i in range(len(nfs)):
        W = xs[i + 1] - xs[i]
        b = blk(xs[i], xs[i + 1], -3.2, 3.2, nfs[i], M.murs[i % len(M.murs)], sock=0.5, porte=(W / 2, 0.95, 2.3), marge=0.6, pas=99, lw=0.55 if W < 2.8 else 0.65, toit=toits[i], rise=rises[i], hf=3.0 - 0.1 * (i % 2), hr=3.6, ins=0.9, chem=True, encadre=True)
        Fy, Fx = masse(B, M, rng, b); porte(B, M, Fy, W / 2 - 0.45, W / 2 + 0.45, 2.3, 2); top = max(top, b['_top'])
        if i == 1 and p.get('balcon', True): balcon_dalle(B, M, Fy, 0.4, W - 0.4, 3.6 + 3.0 * 1.0 - 0.0, 0.8, 0.12, M.beton, False); garde_corps_fer(B, M, Fy, 0.4, W - 0.4, 3.6 + 3.0 - 0.0, 0.9, 0.8)
        haie(B, M, xs[i] + 0.1, xs[i + 1] - 0.1, -3.95, -3.65, 0.55)
    arbre(B, M, 3.9, -3.9, 3.0, 0.6, rng, 'feuillu'); p['_top'] = top


def p_mitoyen_b(B, M, rng, p):
    parcelle_n(B, M, 1, 1); murs(M, p)
    a = blk(-4.0, -0.2, -3.2, 3.3, 2, M.murs[0], sock=0.5, porte=(1.9, 1.0, 2.3), toit='pignon_y', rise=2.4, pas=2.6, chem=True, hf=3.0, hr=3.6)
    b = blk(-0.2, 4.0, -3.2, 3.3, 3, M.murs[1 % len(M.murs)], sock=0.5, porte=(2.1, 1.0, 2.3), toit='ardoise', rise=2.8, ins=1.0, chem=True, pas=2.6, corniche=True, hf=3.0, hr=3.6)
    Fa, _ = masse(B, M, rng, a); Fb, _ = masse(B, M, rng, b); porte(B, M, Fa, 1.45, 2.35, 2.3, 2); porte(B, M, Fb, 1.65, 2.55, 2.3, 2)
    balcon_dalle(B, M, Fb, 1.0, 3.2, 3.6 + 3.0 - 0.0, 0.9, 0.12, M.pierre_l); garde_corps_fer(B, M, Fb, 1.0, 3.2, 3.6 + 3.0, 0.95, 0.9)
    arbre(B, M, -3.7, -4.0, 3.2, 0.6, rng, 'feuillu'); buisson(B, M, 3.8, -3.9, 0.4, rng, [M.fleur_j]); p['_top'] = b['_top']


def p_barre(B, M, rng, p):
    """Barre de 4 à 5 niveaux : coursives-balcons filants, cages d'escalier vitrées en saillie, toit-terrasse."""
    parcelle_n(B, M, 1, 1); murs(M, p); nf = p.get('nf', 5); hf = 3.0; hr = 3.4
    jardin_bord(B, M, rng, -4.0, 4.0, -4.0, -3.0)
    b = blk(-4.0, 3.9, -2.6, 2.2, nf, M.murs[0], sock=0.0, pas=2.2, lw=0.55, marge=0.8, hf=hf, hr=hr, bandeaux=False, chainage=False, porte=None, nu=True, **p.get('bk', {}))
    Fy, Fx = masse(B, M, rng, b)
    nc = 2
    for k in range(nc):
        u0 = 1.4 + k * 4.4; blk_c = blk(-4.0 + u0, -4.0 + u0 + 1.7, -3.2, -2.6, nf, None, style='rideau', hf=hf, hr=hr, toit='plat', corniche=False, nu=True); masse(B, M, rng, blk_c)
    for li in range(1, nf):
        z = hr + (li - 1) * hf
        for (a, c) in ((0.2, 1.3), (3.2, 5.7), (7.5, 7.8)):
            if c - a < 0.6: continue
            balcon_dalle(B, M, Fy, a, c, z, 0.95, 0.14, M.beton, False); boite_f(B, p.get('gc', M.verre_garde), Fy, a, c, z, z + 0.95, -0.95, -0.9)
    boite_f(B, M.panneau2, Fy, 0.0, 7.9, hr - 0.05, hr + 0.18, -0.12, 0.0)
    R = b['_R']; zx0, zx1, zy0, zy1 = R.zone   # champ photovoltaïque régulier sur longrines, posé sur la membrane, à l'intérieur de l'acrotère
    pw_, pd_, ec_, pas_ = 1.4, 0.95, 0.06, 1.35; ncol_ = int((zx1 - zx0 + ec_) / (pw_ + ec_)); nrow_ = int((zy1 - zy0 - pd_) / pas_) + 1
    L.pv_champ(B, M, R, 'pv', zx0 + (zx1 - zx0 - (ncol_ * pw_ + (ncol_ - 1) * ec_)) / 2, zy0 + (zy1 - zy0 - ((nrow_ - 1) * pas_ + pd_)) / 2, ncol_, nrow_, pw_, pd_, ec_, pas_)
    arbre(B, M, 3.9, -3.5, 3.0, 0.6, rng, 'feuillu'); arbre(B, M, -3.6, 3.4, 3.0, 0.6, rng, 'conifere'); p['_top'] = b['_top']


def p_plot(B, M, rng, p):
    """Plot (immeuble ponctuel) de 7 à 8 niveaux : balcons d'angle, attique en retrait, pergola."""
    parcelle_n(B, M, 1, 1); murs(M, p); nf = p.get('nf', 7)
    jardin_bord(B, M, rng, -4.0, 4.0, -4.0, -3.4)
    b = blk(-3.1, 3.1, -3.1, 3.1, nf, M.murs[0], sock=0.6, pas=2.4, lw=0.55, marge=0.9, hf=3.0, hr=3.6, porte=(3.1, 1.2, 2.5), toit='aucun', corniche=False, bandeaux=True)
    Fy, Fx = masse(B, M, rng, b); zt = b['_zt']
    for li in range(2, nf, 2):
        z = 3.6 + (li - 1) * 3.0
        balcon_dalle(B, M, Fy, 0.0, 2.2, z, 0.95, 0.14, M.beton, False); boite_f(B, M.verre_garde, Fy, 0.0, 2.2, z, z + 0.95, -0.95, -0.9)
        balcon_dalle(B, M, Fx, 4.0, 6.2, z, 0.95, 0.14, M.beton, False); boite_f(B, M.verre_garde, Fx, 4.0, 6.2, z, z + 0.95, -0.95, -0.9)
    att = blk(-2.3, 2.3, -2.3, 2.3, 1, M.murs[-1], style='rideau', hf=3.1, hr=3.1, z0=zt, toit='plat', corniche=False)
    att['mur'] = None; masse(B, M, rng, att)
    B.cub(M.mat_bois_p, -3.2, 3.2, -3.2, 3.2, zt, zt + 0.12, sans='')
    buisson(B, M, 3.7, -3.9, 0.45, rng, [M.fleur_r]); arbre(B, M, -3.7, 3.6, 3.2, 0.7, rng, 'feuillu'); p['_top'] = att['_top']


def p_cour(B, M, rng, p):
    """Résidence en U autour d'une cour plantée, ouverte sur la rue."""
    parcelle_n(B, M, 1, 1); murs(M, p); nf = p.get('nf', 4)
    kw = dict(sock=0.0, pas=2.4, lw=0.55, marge=0.8, hf=3.0, hr=3.5, toit=p.get('toit_t', 'plat'), rise=2.2, ins=1.2, chem=True, corniche=True, bandeaux=True)
    fond = blk(-4.0, 4.0, 0.8, 4.0, nf, M.murs[0], porte=(4.0, 1.4, 2.6), **kw); gl = blk(-4.0, -1.7, -3.9, 0.8, nf - 1, M.murs[0], **kw); dr = blk(1.7, 4.0, -3.9, 0.8, nf - 1, M.murs[1 % len(M.murs)], **kw)
    masse(B, M, rng, gl); masse(B, M, rng, dr); Fy, _ = masse(B, M, rng, fond)
    porte(B, M, Fy, 3.3, 4.7, 2.6, 3)
    sol_plat(B, M.gazon, -1.7, 1.7, -3.9, 0.8, 0.02); B.cub(M.pierre_l, -0.9, 0.9, -1.7, 0.1, 0.0, 0.5); B.cyl(M.pierre_l, 0, -0.8, 0.5, 1.0, 0.3, 10)
    arbre(B, M, -0.0, -2.8, 3.4, 0.9, rng, 'feuillu'); buisson(B, M, 1.2, -3.2, 0.4, rng, [M.fleur_r, M.fleur_j]); p['_top'] = fond['_top']


def p_angle(B, M, rng, p):
    """Immeuble d'angle en L (coude côté rue) à tourelle d'angle coiffée d'ardoise ; cour intérieure ouverte à l'arrière."""
    parcelle_n(B, M, 1, 1); murs(M, p); nf = p.get('nf', 5)
    kw = dict(sock=0.7, pas=2.4, lw=0.55, marge=0.9, hf=3.0, hr=3.6, toit='ardoise', rise=1.6, ins=1.0, chem=True, corniche=True, bandeaux=True, encadre=True)
    A = blk(-4.0, 4.0, -4.0, -0.4, nf, M.murs[0], porte=(3.4, 1.2, 2.6), **kw); Bb = blk(0.4, 4.0, -0.4, 4.0, nf, M.murs[1 % len(M.murs)], **kw)
    Bb['pasx'] = 2.4; masse(B, M, rng, Bb); Fy, _ = masse(B, M, rng, A); porte(B, M, Fy, 2.9, 4.1, 2.6, 2)
    zt = A['_zt']; cx = cy = 0.0; tx, ty, r = 2.75, -2.75, 1.38
    zt += 1.6; B.cyl(M.murs[0], tx, ty, 0.0, zt + 0.5, r, 20); B.cyl(M.pierre_l, tx, ty, zt + 0.5, zt + 0.72, r + 0.22, 20); B.cyl(M.pierre_l, tx, ty, 0.0, 0.7, r + 0.05, 20)
    for li in range(nf + 1):
        z = 0.9 if li == 0 else 3.6 + (li - 1) * 3.0 + 0.9
        B.cyl(M.v_sombre, tx, ty, z, z + 1.25, r + 0.03, 20)
        if li: B.cyl(M.pierre_l, tx, ty, 3.6 + (li - 1) * 3.0 - 0.15, 3.6 + (li - 1) * 3.0 + 0.05, r + 0.12, 20)
    B.frustum(M.ard_y, tx, ty, zt + 0.72, zt + 4.6, r + 0.22, 0.04, 20, 1, 1, True, True); B.barre(M.dore, (tx, ty, zt + 4.6), (tx, ty, zt + 5.6), 0.05)
    arbre(B, M, -3.4, 1.8, 3.2, 0.8, rng, 'feuillu'); p['_top'] = zt + 5.6


def p_mansard(B, M, rng, p):
    """Maison de ville étroite et haute à toit mansardé et balcon filant."""
    parcelle_n(B, M, 1, 1); murs(M, p)
    b = blk(-2.6, 2.6, -3.4, 3.2, 4, M.murs[0], sock=0.8, pas=2.4, lw=0.6, marge=0.8, hf=3.1, hr=3.8, porte=(2.6, 1.2, 2.7), toit='ardoise', rise=3.4, ins=0.9, chem=True, corniche=True, encadre=True)
    Fy, Fx = masse(B, M, rng, b); porte(B, M, Fy, 1.9, 3.3, 2.7, 3)
    z = 3.8 + 3.1 - 0.0; balcon_dalle(B, M, Fy, 0.4, 4.8, z, 0.9, 0.14, M.pierre_l); garde_corps_fer(B, M, Fy, 0.4, 4.8, z, 1.0, 0.9)
    haie(B, M, -3.9, 3.9, -3.95, -3.7, 0.7); haie(B, M, -3.9, -3.6, -3.7, 3.5, 0.7); haie(B, M, 3.6, 3.9, -3.7, 3.5, 0.7); arbre(B, M, 3.5, -3.0, 3.6, 0.7, rng, 'feuillu'); p['_top'] = b['_top']


def p_loft(B, M, rng, p):
    """Ancienne usine reconvertie : brique, grandes baies industrielles, cheminée de brique, terrasse plantée."""
    parcelle_n(B, M, 1, 1); murs(M, p)
    b = blk(-3.8, 3.7, -3.0, 3.0, 4, M.murs[0], pas=2.7, lw=0.95, marge=0.7, hf=3.5, hr=4.2, sock=0.0, porte=(5.4, 1.8, 3.2), toit='plat', corniche=False, bandeaux=True, encadre=True, nu=True)
    Fy, Fx = masse(B, M, rng, b); porte(B, M, Fy, 4.5, 6.3, 3.2, 2)
    B.frustum(M.brique_i if hasattr(M, 'brique_i') else M.brique, 3.0, 2.2, 0.0, b['_zt'] + 5.0, 0.62, 0.45, 12)
    R = b['_R']; zt = R.z   # terrasse en bois et pergola : posées sur la membrane, à l'intérieur de l'acrotère
    B.cub(M.mat_bois_p, -3.0, 0.6, -2.3, 1.2, zt, zt + 0.1); R.reg('terrasse', zt, -3.0, 0.6, -2.3, 1.2)
    for k in range(4): B.barre(M.mat_bois_p, (-2.9 + k * 1.15, -2.2, zt), (-2.9 + k * 1.15, -2.2, zt + 2.2), 0.1); R.reg('poteau', zt, -2.95 + k * 1.15, -2.85 + k * 1.15, -2.25, -2.15)
    B.cub(M.mat_bois_p, -3.0, 0.6, -2.3, -2.1, zt + 2.2, zt + 2.35)
    p['_top'] = zt + 2.4


def p_chalet(B, M, rng, p):
    parcelle_n(B, M, 1, 1); murs(M, p); jardin_bord(B, M, rng, -4.0, 4.0, -4.0, -3.4)
    lo = blk(-3.4, 3.4, -2.8, 2.8, 1, M.murs[0], sock=0.6, pas=2.4, lw=0.6, marge=0.9, hf=3.0, hr=3.2, porte=(2.4, 1.1, 2.3), toit='aucun')
    Fy, _ = masse(B, M, rng, lo); porte(B, M, Fy, 1.85, 2.95, 2.3, 2)
    up = blk(-3.6, 3.6, -3.1, 2.8, 1, M.bardage if hasattr(M, 'bardage') else M.murs[0], z0=lo['_zt'], pas=2.4, lw=0.6, marge=0.9, hf=3.0, hr=3.0, toit='pignon_y', rise=2.6, corniche=False, bandeaux=False)
    Fu, _ = masse(B, M, rng, up); z = lo['_zt']
    boite_f(B, M.mat_bois_p, Fu, 0.3, 6.9, z, z + 0.14, -1.2, 0.0); boite_f(B, M.mat_bois_p, Fu, 0.3, 6.9, z + 0.14, z + 1.0, -1.2, -1.15)
    for u in (0.3, 3.6, 6.8): B.barre(M.mat_bois_p, Fu.p(u, 0, -1.15), Fu.p(u, z, -1.15), 0.14)
    arbre(B, M, 3.9, -3.8, 3.4, 0.8, rng, 'conifere'); p['_top'] = up['_top']


def p_villa_l(B, M, rng, p):
    parcelle_n(B, M, 1, 1); murs(M, p)
    A = blk(-3.9, 1.0, -0.6, 3.6, 2, M.murs[0], sock=0.5, pas=2.5, lw=0.6, marge=0.9, hf=3.0, hr=3.5, toit='ardoise', rise=2.2, ins=1.0, chem=True)
    Bb = blk(-1.2, 3.9, -3.5, -0.4, 2, M.murs[1 % len(M.murs)], sock=0.5, pas=2.5, lw=0.6, marge=0.9, hf=3.0, hr=3.5, porte=(2.5, 1.2, 2.4), toit='ardoise', rise=2.0, ins=1.0, chem=False)
    masse(B, M, rng, A); Fy, _ = masse(B, M, rng, Bb); porte(B, M, Fy, 1.95, 3.15, 2.4, 2); auvent(B, M, Fy, 1.6, 3.5, 2.8, 1.2, 0.12, M.mat_bois_p)
    sol_plat(B, M.bitume, -3.9, -1.4, -3.9, -0.6, 0.02); haie(B, M, -3.95, -1.3, -3.95, -3.8, 0.6)
    arbre(B, M, 3.6, 2.6, 3.4, 0.9, rng, 'feuillu'); p['_top'] = A['_top']


def p_bungalow(B, M, rng, p):
    parcelle_n(B, M, 1, 1); murs(M, p); jardin_bord(B, M, rng, -4.0, 4.0, -4.0, -3.2)
    b = blk(-3.8, 3.7, -2.4, 2.6, 1, M.murs[0], pas=2.6, lw=0.8, marge=0.9, hf=3.0, hr=3.2, porte=(5.6, 1.1, 2.3), toit='pignon_x', rise=1.3, corniche=False, bandeaux=False)
    Fy, _ = masse(B, M, rng, b); porte(B, M, Fy, 5.0, 6.2, 2.3, 2)
    z = 3.2; boite_f(B, M.mat_bois_p, Fy, 0.0, 7.5, z, z + 0.15, -1.6, 0.0)
    for u in (0.2, 2.5, 5.0, 7.3): B.barre(M.mat_bois_p, Fy.p(u, 0, -1.5), Fy.p(u, z, -1.5), 0.14)
    B.cub(M.mat_bois_p, -3.5, -0.5, -4.0, -2.5, 0.0, 0.2); arbre(B, M, 3.8, -3.6, 3.0, 0.8, rng, 'feuillu'); p['_top'] = b['_top']


def p_cubes(B, M, rng, p):
    parcelle_n(B, M, 1, 1); murs(M, p)
    lo = blk(-3.8, 3.7, -2.6, 2.8, 1, M.murs[0], pas=2.6, lw=0.9, marge=0.9, hf=3.0, hr=3.2, porte=(5.6, 1.1, 2.3), toit='aucun', style='fen', bandeaux=False, encadre=False)
    Fy, _ = masse(B, M, rng, lo); porte(B, M, Fy, 5.0, 6.2, 2.3, 2)
    up = blk(-1.5, 3.7, -3.6, 1.8, 1, getattr(M, 'bardage_c', M.murs[0]), z0=lo['_zt'], pas=2.6, lw=1.0, marge=0.8, hf=3.0, hr=3.0, toit='plat', style='fen', bandeaux=False, encadre=False)
    masse(B, M, rng, up); B.cub(M.alu_c, -1.5, 3.7, -3.6, 1.8, lo['_zt'] - 0.15, lo['_zt'])
    for k in range(2): B.barre(M.alu_c, (-1.3 + k * 4.9, -3.4, 0), (-1.3 + k * 4.9, -3.4, lo['_zt']), 0.18)
    arbre(B, M, -3.6, -3.4, 3.4, 0.8, rng, 'feuillu'); p['_top'] = up['_top']


PLANS = {'rangee': p_rangee, 'mitoyen_b': p_mitoyen_b, 'barre': p_barre, 'plot': p_plot, 'cour': p_cour, 'angle': p_angle, 'mansard': p_mansard, 'loft': p_loft, 'chalet': p_chalet, 'villa_l': p_villa_l,
         'bungalow': p_bungalow, 'cubes': p_cubes}
