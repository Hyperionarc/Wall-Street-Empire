"""Moteur 5 : TOURS et SPÉCIAUX de la ville (tours de bureaux et de logements, gratte-ciel, hôtel de luxe, gare, église, stade, parking, stations, usines, port, centrales,
puits, mall, station média), dans le même langage que blender_bat_gen.py / blender_bat_equip.py (matériaux, soleil, caméra, étalonnage identiques).
Repère : centré sur l'emprise (cx × cy cases de 10 m) ; façades visibles −Y (gauche, au soleil) et +X (droite, à l'ombre) ; le soleil vient de la gauche : ce qui est bas va à −X.
Appelé depuis blender_bat_gen.py (moteur 'eq2') ; chaque recette reçoit (B, M, rng, p) comme celles de blender_bat_equip.py."""
import math, random
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import face_moins_y, face_plus_x, boite_f, fenetre, arbre, buisson, sol_plat, balcon_dalle
import blender_bat_equip as EQ
from blender_bat_equip import parcelle_n, masse, voiture, parking, portique, porte_vitree, auvent, enseigne, mat_flag, haie, pelouse, toit_pente, toit_plat, tour_horloge, aire_de_jeux


def S(M, nom, col, rug=0.55, metal=0.0, emission=None): return C.mat_simple(nom, col, rug, metal, emission=emission, bevel=0.004)


def mat2(M, p):
    """Matériaux de l'industrie, de l'énergie et des tours (en plus de base_materiaux + mat_ep)."""
    M.brique_i = L.mat_brique('brique_i', ((0.46, 0.20, 0.13), (0.38, 0.16, 0.10)), (0.62, 0.59, 0.53))
    M.tole = S(M, 'tole', p.get('tole', (0.58, 0.60, 0.60)), 0.55, 0.25); M.tole2 = S(M, 'tole2', p.get('tole2', (0.20, 0.30, 0.42)), 0.55, 0.25)
    M.cuve = S(M, 'cuve', p.get('cuve', (0.80, 0.80, 0.78)), 0.5, 0.2); M.cuve2 = S(M, 'cuve2', p.get('cuve2', (0.62, 0.64, 0.64)), 0.5, 0.2)
    M.rail = S(M, 'rail', (0.30, 0.30, 0.31), 0.5, 0.5); M.balast = L.mat_enduit('balast', (0.44, 0.41, 0.36), (0.38, 0.35, 0.31), rug=0.98, salete=0.5, grain=1.0)
    M.sol_i = L.mat_enduit('sol_i', p.get('sol', (0.46, 0.46, 0.45)), (0.40, 0.40, 0.39), rug=0.95, salete=0.5, grain=0.9)
    M.beacon = S(M, 'beacon', (0.9, 0.1, 0.08), 0.4, emission=((1.0, 0.1, 0.06), 2.5))
    M.lampe = S(M, 'lampe', (1.0, 0.95, 0.8), 0.4, emission=((1.0, 0.92, 0.7), 3.0))
    M.herbe_b = M.gazon
    M.cont = [S(M, 'cont%d' % i, c, 0.5, 0.2) for i, c in enumerate([(0.62, 0.12, 0.08), (0.10, 0.28, 0.52), (0.84, 0.62, 0.10), (0.16, 0.42, 0.26), (0.72, 0.72, 0.70), (0.80, 0.34, 0.08), (0.30, 0.32, 0.36)])]
    M.pale = S(M, 'pale', (0.93, 0.94, 0.95), 0.4)
    M.turbine = S(M, 'turbine', (0.90, 0.90, 0.90), 0.45)
    M.acier_p = S(M, 'acier_p', (0.46, 0.48, 0.50), 0.5, 0.6)
    M.pierre_h = L.mat_pierre2('pierre_h', (0.78, 0.74, 0.66), (0.70, 0.66, 0.58), (0.50, 0.47, 0.42), 1.6, 3.0, 0.012, 0.7, 0.3, False, 0.14, 0.02, 0.5, 0.05)


# ================================================================================================================================================================ TOURS
def pile(B, M, rng, blocs):
    """Empile des blocs (dict de masse()) ; 'sur' = posé sur le précédent. Renvoie (sommet, z du toit du dernier bloc)."""
    zc = 0.0; top = 0.0
    for b in blocs:
        b = dict(b); b.setdefault('nu', True)    # pas d'édicule sur les blocs de tour (la couronne ou le mât occupe le toit)
        if b.pop('sur', False): b['z0'] = zc
        masse(B, M, rng, b); zc = b['_zt'] + (0.98 if (b.get('corniche', b.get('style', 'fen') == 'fen') and b.get('style', 'fen') != 'rideau') else 0.0); top = max(top, b['_top'])
        if b.get('toit', 'plat') == 'aucun': B.cub(M.membrane, b['x0'], b['x1'], b['y0'], b['y1'], b['_zt'] + 0.02, b['_zt'] + 0.09, sans='z')
        B._R_last = b.get('_R'); B._R_last_z0 = None
        if b.get('toit', 'plat') == 'plat': zc = b['_zc']          # toit plat : on pose sur la MEMBRANE (et non sur le sommet de l'acrotère)
        elif b.get('toit', 'plat') != 'aucun': zc = b['_top']
    return top, zc


def mast(B, M, x, y, z0, h, balise=True, r=0.1):
    R = getattr(B, '_R_last', None)
    if R is not None and abs(z0 - R.z) < 0.25: R.reg('mat', z0, x - 0.5, x + 0.5, y - r, y + r)     # mât sur le toit plat : contact et emprise contrôlés
    B.barre(M.alu_c, (x, y, z0), (x, y, z0 + h), r)
    for k in range(3): B.barre(M.alu_c, (x - 0.5, y, z0 + h * (0.35 + 0.18 * k)), (x + 0.5, y, z0 + h * (0.35 + 0.18 * k)), 0.05)
    if balise: B.sphere(M.beacon, x, y, z0 + h + 0.12, 0.2, 6)


def r_tour(B, M, rng, p):
    t = p['tour']; parcelle_n(B, M, 1, 1, mat_sol=M.sol_cour)
    G = lambda x0, x1, y0, y1, nf, **k: dict(x0=x0, x1=x1, y0=y0, y1=y1, nf=nf, **k)
    soc = dict(style='fen', mur=M.mur, sock=0.9, toit='aucun', hf=3.6, hr=4.4, pas=2.8, corniche=True, nu=True)
    glass = dict(style='rideau', mur=None, toit='plat', hf=3.3, hr=3.9, corniche=False)
    top = 0.0
    if t == 'tw12_a':      # 12 étages en bandeaux de fenêtres, socle pierre
        blocs = [G(-3.7, 3.5, -3.7, 3.6, 12, style='bande', mur=M.panneau, hf=3.3, hr=4.0, toit='plat', bandeaux=False, corniche=False, chainage=False, porte=(3.6, 2.4, 3.2))]
        top, zc = pile(B, M, rng, blocs); fy = face_moins_y(-3.7, -3.7); boite_f(B, M.alu, fy, 0, 7.4, 4.1, 4.3, -0.5, 0.0)
        auvent(B, M, fy, 2.2, 5.0, 3.5, 1.8, 0.2, M.alu_c); B.cub(M.panneau2, -3.7, 3.5, -3.78, -3.7, 3.3, 3.9)
    elif t == 'tw12_b':    # socle de pierre, fût vitré, couronne en retrait + mât
        blocs = [G(-3.9, 3.8, -3.9, 3.8, 2, **soc, porte=(3.85, 2.6, 3.4)), G(-3.4, 3.4, -3.4, 3.4, 9, sur=True, **glass), G(-2.2, 2.2, -2.2, 2.2, 1, sur=True, **dict(glass, toit='plat'))]
        top, zc = pile(B, M, rng, blocs); mast(B, M, -1.0, -1.0, zc, 6.5)
    elif t == 'tw_vitre':  # 8 étages entièrement vitrés
        blocs = [G(-3.6, 3.5, -3.6, 3.6, 1, style='fen', mur=M.mur, sock=0.0, toit='aucun', hf=3.6, hr=4.4, pas=2.8, corniche=False, nu=True, porte=(3.55, 2.6, 3.4)), G(-3.6, 3.6, -3.6, 3.6, 7, sur=True, **glass)]
        top, zc = pile(B, M, rng, blocs)
    elif t == 'tw_verre':  # tour ronde en verre : cylindre et nez d'étage tous les 2 niveaux
        nf = 14; hz = 3.6 * nf
        B.cyl(M.beton, 0, 0, 0, 4.4, 4.1, 28); B.cyl(M.verre_f, 0, 0, 4.4, hz, 3.55, 36)
        for k in range(nf // 2 + 1): z = 4.4 + k * 7.2; B.cyl(M.alu_c, 0, 0, z, z + 0.3, 3.7, 36)
        for k in range(12): a = k * math.pi / 6; B.barre(M.alu, (3.56 * math.cos(a), 3.56 * math.sin(a), 4.4), (3.56 * math.cos(a), 3.56 * math.sin(a), hz), 0.1)
        B.cyl(M.alu_c, 0, 0, hz, hz + 0.5, 3.8, 36); B.cyl(M.membrane, 0, 0, hz + 0.5, hz + 0.58, 3.7, 36); B.cyl(M.beton, 0.8, 0.3, hz + 0.58, hz + 2.8, 1.5, 14); mast(B, M, 0.8, 0.3, hz + 2.8, 5.0)
        top = hz + 8
    elif t == 'tw25_a':    # podium, fût vitré, couronne en retrait, flèche
        blocs = [G(-4.0, 3.9, -4.0, 3.9, 2, **soc, porte=(4.0, 2.6, 3.4)), G(-3.5, 3.5, -3.5, 3.5, 20, sur=True, **dict(glass, toit='aucun')), G(-2.6, 2.6, -2.6, 2.6, 3, sur=True, **glass)]
        top, zc = pile(B, M, rng, blocs); mast(B, M, 0.0, 0.0, zc, 11.0)
    elif t == 'tw25_b':    # fût en bandeaux de pierre clair, annexe basse à gauche (soleil) et crête
        blocs = [G(-1.0, 3.7, -3.7, 3.7, 24, style='bande', mur=M.panneau, hf=3.3, hr=4.0, toit='plat', bandeaux=False, corniche=False, chainage=False), G(-3.7, -1.0, -3.7, 3.7, 8, style='rideau', mur=None, hf=3.3, hr=4.0, toit='plat', corniche=False)]
        top, zc = pile(B, M, rng, blocs[:1]); pile(B, M, rng, blocs[1:])
        B.cub(M.panneau2, -1.0, 3.7, -3.78, -3.7, 3.3, 4.0); B._R_last = None; mast(B, M, 2.4, 2.4, top, 9.0)
    elif t == 'tw40_a':    # tour à retraits successifs, flèche
        blocs = [G(-4.0, 3.9, -4.0, 3.9, 3, **soc, porte=(4.0, 2.6, 3.4)), G(-3.5, 3.5, -3.5, 3.5, 20, sur=True, **dict(glass, toit='aucun')), G(-2.8, 3.4, -2.8, 3.4, 12, sur=True, **dict(glass, toit='aucun')), G(-1.8, 3.4, -1.8, 3.4, 5, sur=True, **glass)]
        top, zc = pile(B, M, rng, blocs); mast(B, M, 1.5, 1.5, zc, 14.0)
    elif t == 'tw40_b':    # deux lames de hauteurs différentes, verres de teintes différentes
        blocs = [G(-3.8, 0.4, -3.8, 3.8, 40, **dict(glass, toit='plat'), porte=None), G(0.4, 3.8, -3.8, 3.8, 29, **dict(glass, toit='plat'))]
        top, zc = pile(B, M, rng, blocs[:1]); R1 = B._R_last; pile(B, M, rng, blocs[1:]); B._R_last = R1; mast(B, M, -1.8, 0.0, zc, 10.0)
        B.cub(M.panneau2, 0.4, 3.8, -3.9, -3.8, 0.0, 4.2)
    elif t == 'tw60_a':    # supertall : quatre retraits, lanterne vitrée et flèche
        blocs = [G(-4.0, 3.9, -4.0, 3.9, 3, **soc, porte=(4.0, 2.6, 3.4)), G(-3.6, 3.6, -3.6, 3.6, 28, sur=True, **dict(glass, toit='aucun')), G(-3.0, 3.6, -3.0, 3.6, 18, sur=True, **dict(glass, toit='aucun')), G(-2.2, 3.6, -2.2, 3.6, 8, sur=True, **dict(glass, toit='aucun')), G(-1.4, 3.0, -1.4, 3.0, 4, sur=True, **dict(glass, toit='plat'))]
        top, zc = pile(B, M, rng, blocs); B.cub(M.lampe, -0.9, 2.4, -0.9, 2.4, zc, zc + 2.2, sans='z'); mast(B, M, 0.75, 0.75, zc + 2.2, 18.0)
    elif t == 'tw60_b':    # art déco : fût de pierre à retraits, couronne dorée
        pm = dict(style='bande', mur=M.panneau, hf=3.3, hr=4.0, bandeaux=False, corniche=False, chainage=False)
        blocs = [G(-3.9, 3.9, -3.9, 3.9, 30, toit='aucun', **pm), G(-3.0, 3.4, -3.0, 3.4, 18, sur=True, toit='aucun', **pm), G(-2.2, 3.0, -2.2, 3.0, 10, sur=True, toit='aucun', **pm), G(-1.5, 2.4, -1.5, 2.4, 2, sur=True, toit='aucun', **pm)]
        top, zc = pile(B, M, rng, blocs)
        B.frustum(M.dore, 0.45, 0.45, zc, zc + 8.0, 2.5, 0.25, 4, 1, 1, False, True, rot=math.pi / 4); mast(B, M, 0.45, 0.45, zc + 8.0, 9.0)
        for k in range(4): z = 4.2 + k * 14.0; B.cub(M.pierre_h, -3.95, 3.95, -3.95, 3.95, z + 0.3, z + 0.9, sans='z') if k % 2 == 0 else None
    elif t == 'tw_log':    # 16 étages de logements : façade percée, balcons filants
        blocs = [G(-3.6, 3.6, -3.6, 3.6, 16, style='fen', mur=M.mur, sock=0.9, toit='plat', hf=3.1, hr=3.9, pas=2.4, lw=0.55, marge=1.1, bandeaux=True, corniche=True, chainage=False, porte=(3.6, 2.2, 3.1), encadre=True)]
        top, zc = pile(B, M, rng, blocs); fy = face_moins_y(-3.6, -3.6); fx = face_plus_x(3.6, -3.6)
        for li in range(2, 16, 2):
            z = 3.9 + (li - 1) * 3.1 - 0.0
            for (a, b) in ((0.6, 2.8), (4.4, 6.6)): balcon_dalle(B, M, fy, a, b, z, 1.0, 0.14, M.beton, True); boite_f(B, M.verre_garde, fy, a, b, z, z + 1.0, -1.0, -0.96)
            balcon_dalle(B, M, fx, 1.2, 3.4, z, 1.0, 0.14, M.beton, True)
    elif t == 'tw_tech':   # tour de verre sombre à ailerons et toit végétal
        blocs = [G(-3.6, 3.6, -3.6, 3.6, 18, **dict(glass, toit='plat'), nu=True)]
        top, zc = pile(B, M, rng, blocs); fy = face_moins_y(-3.6, -3.6)
        for k in range(4): boite_f(B, M.accent2, fy, 0.9 + k * 1.8, 1.15 + k * 1.8, 0.0, 3.3 * 18 * 0.98, -0.45, 0.0)
        pelouse(B, M, -3.0, 3.0, -3.0, 3.0, zc + 0.01)
    elif t == 'tw_bur':    # tour de bureaux : socle haut, fût en bandeaux, couronne
        blocs = [G(-3.9, 3.8, -3.9, 3.8, 2, **soc, porte=(3.9, 2.6, 3.4)), G(-3.5, 3.5, -3.5, 3.5, 17, sur=True, style='bande', mur=M.panneau, hf=3.3, hr=3.6, toit='aucun', bandeaux=False, corniche=False, chainage=False), G(-3.8, 3.8, -3.8, 3.8, 1, sur=True, style='fen', mur=M.pierre_l, toit='plat', hf=3.0, hr=3.0, corniche=False, nu=True)]
        top, zc = pile(B, M, rng, blocs)
    p['_top'] = top


# ================================================================================================================================================================ BÂTIMENTS SPÉCIAUX
def r_hotel(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.9, x1=3.8, y0=-3.7, y1=3.7, nf=7, hf=3.3, hr=4.4, sock=1.0, pas=2.6, toit='ardoise', rise=3.4, ins=1.6, chem=True, mur=M.mur, porte=(3.85, 2.6, 3.4), corniche=True, nu=True)
    Fy, Fx = masse(B, M, rng, m)
    porte_vitree(B, M, rng, Fy, 2.55, 5.15, 0.0, 3.4, 0, 0)
    boite_f(B, M.dore, Fy, 2.1, 5.6, 4.4, 4.6, -2.4, 0.0); boite_f(B, M.rouge_p, Fy, 2.1, 5.6, 4.6, 4.9, -2.4, -2.2)
    for u in (2.2, 5.5): B.barre(M.dore, Fy.p(u, 0.0, -2.2), Fy.p(u, 4.4, -2.2), 0.12)
    B.cub(M.rouge_p, 2.6 - 3.9, 5.1 - 3.9, -6.2, -3.6, 0.0, 0.04, sans='z')
    for k in range(6): zc = m['_zc']
    mat_flag(B, M, -3.3, -3.2, m['_zc'] + 1.2, 6.0, M.rouge_p); mat_flag(B, M, 3.1, -3.2, m['_zc'] + 1.2, 6.0, M.bleu_p)
    for z in (4.4 + 3.3 * 2, 4.4 + 3.3 * 5): boite_f(B, M.dore, Fy, 0.0, 7.7, z - 0.25, z - 0.12, -0.08, 0.0)
    for k in range(3): arbre(B, M, -3.9 + k * 3.8, -4.1, 3.0, 0.65, rng, 'conifere') if False else buisson(B, M, -3.4 + k * 3.4, -4.15, 0.4, rng, [M.fleur_j])
    p['_top'] = m['_top']


def r_gare(B, M, rng, p):
    parcelle_n(B, M, 3, 2, mat_sol=M.balast)
    B.cub(M.pierre_l, -14.4, 3.0, -9.2, -3.5, 0.0, 0.0, sans='') if False else None
    hall = dict(x0=-9.0, x1=1.5, y0=-6.0, y1=2.0, nf=1, hf=11.0, hr=11.0, style='fen', mur=M.mur, sock=1.0, pas=3.2, lw=0.9, marge=1.2, toit='pignon_x', rise=4.4, corniche=False, bandeaux=False, chainage=True, saute=((0, 0), (0, 1), (0, 2), (0, 3)), porte=(5.2, 3.6, 4.6))
    ail1 = dict(x0=-13.2, x1=-9.0, y0=-5.0, y1=1.0, nf=2, hf=3.6, hr=4.4, sock=0.9, pas=2.8, toit='ardoise', rise=2.4, ins=1.0, chem=True, mur=M.mur)
    ail2 = dict(x0=1.5, x1=5.5, y0=-5.0, y1=1.0, nf=2, hf=3.6, hr=4.4, sock=0.9, pas=2.8, toit='ardoise', rise=2.4, ins=1.0, chem=True, mur=M.mur)
    masse(B, M, rng, ail1); masse(B, M, rng, ail2); Fy, Fx = masse(B, M, rng, hall)
    B.qo(M.verre_f, [Fy.p(1.8, 1.4, 0.12), Fy.p(8.6, 1.4, 0.12), Fy.p(8.6, 9.6, 0.12), Fy.p(1.8, 9.6, 0.12)], Fy.n)
    for k in range(7): u = 1.8 + k * 6.8 / 6; boite_f(B, M.alu, Fy, u - 0.05, u + 0.05, 1.4, 9.6, -0.1, 0.12)
    for z in (4.5, 7.2): boite_f(B, M.alu, Fy, 1.8, 8.6, z, z + 0.08, -0.1, 0.12)
    B.cyl(M.cadre_b, -3.4, -6.2, 8.0, 9.8, 0.0, 4) if False else None
    tour_horloge(B, M, rng, -11.0, -3.0, ail1['_zc'], 2.8, 5.0, 'pyramide')
    for k in range(4): B.cub(M.rouge_p, -12.6 + k * 0.0, -12.4, -4.9 + k * 0.0, -4.7, 0, 0.0) if False else None
    auvent(B, M, Fy, 2.4, 8.0, 4.8, 3.6, 0.22, M.alu_c)
    # quais, voies et rame (le long de Y, côté +X visible)
    for k in range(3): B.cub(M.rail, 7.6 + k * 4.2, 7.75 + k * 4.2, -9.6, 9.6, 0.05, 0.14); B.cub(M.rail, 8.9 + k * 4.2, 9.05 + k * 4.2, -9.6, 9.6, 0.05, 0.14)
    for k in range(40): yy = -9.4 + k * 0.5; B.cub(M.beton, 7.4, 13.8 + 4.2 * 0, yy, yy + 0.2, 0.0, 0.06, sans='z') if False else None
    B.cub(M.beton, 10.0, 11.6, -9.6, 9.6, 0.0, 0.7)
    for (y0, y1, col) in ((-8.8, -2.6, 0), (-2.4, 3.8, 4)):
        B.cub(M.cont[col] if col < len(M.cont) else M.blanc_p, 11.9 - 4.2 + 4.2 - 3.0 + 2.2 + 0.0, 14.4 - 1.0, y0, y1, 0.3, 3.6) if False else None
    B.cub(M.panneau, 13.0, 15.0, -8.8, -2.6, 0.5, 3.9); B.cub(M.v_sombre, 13.0, 15.02, -8.7, -2.7, 1.9, 3.1); B.cub(M.rouge_p, 13.0, 15.0, -8.8, -2.6, 0.5, 1.0)
    B.cub(M.panneau, 13.0, 15.0, -2.4, 3.8, 0.5, 3.9); B.cub(M.v_sombre, 13.0, 15.02, -2.3, 3.7, 1.9, 3.1); B.cub(M.rouge_p, 13.0, 15.0, -2.4, 3.8, 0.5, 1.0)
    for k in range(5): xx = 10.2 + 0.0; B.barre(M.alu_c, (10.1 + 0.0, -9.0 + k * 4.4, 0.7), (10.1, -9.0 + k * 4.4, 4.0), 0.1)
    B.cub(M.alu_c, 9.9, 11.7, -9.6, 9.6, 4.0, 4.15)
    arbre(B, M, -13.4, -8.0, 3.8, 1.0, rng, 'feuillu'); arbre(B, M, -5.0, -8.3, 3.6, 0.9, rng, 'feuillu')
    p['_top'] = hall['_top']


def r_eglise(B, M, rng, p):
    parcelle_n(B, M, 1, 1); pelouse(B, M, -4.0, 4.0, -4.0, 4.0)
    B.cub(M.pierre, -4.0, 4.0, -4.0, 4.0, 0.0, 0.0, sans='') if False else None
    nef = dict(x0=-2.2, x1=3.0, y0=-4.0, y1=3.6, nf=1, hf=6.4, hr=6.4, style='fen', mur=M.mur, sock=0.8, pas=3.0, lw=0.6, marge=1.4, toit='pignon_x', rise=3.2, corniche=False, bandeaux=False, chainage=True, saute=((0, 0),))
    Fy, Fx = masse(B, M, rng, nef)
    tw = dict(x0=-4.2, x1=-2.2, y0=-3.0, y1=-0.8, nf=1, hf=11.0, hr=11.0, style='fen', mur=M.mur, pas=9, lw=0.35, marge=0.9, toit='aucun', corniche=False, bandeaux=False, chainage=True, saute=((0, 0),))
    masse(B, M, rng, tw); zt = tw['_zt']; xm, ym = -3.2, -1.9
    B.cub(M.pierre_l, -4.35, -2.05, -3.15, -0.65, zt, zt + 0.3, sans='z')
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): pass
    B.frustum(M.ard_y, xm, ym, zt + 0.3, zt + 6.5, 1.55, 0.04, 4, 1, 1, False, True, rot=math.pi / 4)
    B.barre(M.dore, (xm, ym, zt + 6.5), (xm, ym, zt + 7.8), 0.07); B.barre(M.dore, (xm - 0.35, ym, zt + 7.3), (xm + 0.35, ym, zt + 7.3), 0.07)
    Ft = face_moins_y(-3.0, -4.2)
    fenetre(B, M, Ft, 0.55, 1.45, zt - 3.0, zt - 0.8, 0.3, rng, croisillons=0) if False else boite_f(B, M.v_sombre, Ft, 0.7, 1.3, zt - 3.2, zt - 1.0, 0.0, 0.2)
    boite_f(B, M.pierre_l, Ft, 0.5, 1.5, zt - 3.4, zt - 3.2, -0.12, 0.0); boite_f(B, M.pierre_l, Ft, 0.5, 1.5, zt - 1.0, zt - 0.85, -0.12, 0.0)
    # portail et rosace
    porte_vitree(B, M, rng, Ft, 0.5, 1.5, 0.0, 2.8, 3, 0.0) if False else None
    B.cub(M.cadre_b, -3.7, -2.7, -3.12, -3.0, 0.0, 2.9); B.cub(M.v_sombre, -3.6, -2.8, -3.16, -3.1, 0.0, 2.6)
    fn = face_plus_x(3.0, -4.0)
    boite_f(B, M.v_sombre, fn, 2.7, 4.0, 3.0, 5.4, 0.0, 0.2)
    for k in range(3): u = 1.0 + k * 2.4; boite_f(B, M.pierre_l, fn, u, u + 0.45, 0.0, 5.0, -0.5, 0.0)
    B.cyl(M.pierre_l, 0, 0, 0, 0.0, 0.0) if False else None
    buisson(B, M, -1.0, -4.5, 0.4, rng, [M.fleur_b]); arbre(B, M, 3.7, -3.2, 3.4, 0.8, rng, 'conifere'); arbre(B, M, 3.7, 3.0, 3.0, 0.7, rng, 'feuillu')
    p['_top'] = zt + 7.8


def r_stade(B, M, rng, p):
    parcelle_n(B, M, 2, 2, mat_sol=M.sol_i)
    hx = 8.4
    B.cub(M.vert_p, -4.6, 4.6, -3.2, 3.2, 0.9, 0.96, sans='z')
    for k in range(7): B.cub(M.vert_p if k % 2 else M.gazon, -4.6 + k * 1.3143, -3.29 + k * 1.3143, -3.2, 3.2, 0.96, 0.97, sans='z') if False else None
    for (a, b, c, d) in ((-4.5, 4.5, -3.1, -3.04), (-4.5, 4.5, 3.04, 3.1), (-4.5, -4.44, -3.1, 3.1), (4.44, 4.5, -3.1, 3.1), (-0.03, 0.03, -3.1, 3.1)): B.cub(M.blanc, a, b, c, d, 0.97, 0.975, sans='z')
    B.cyl(M.blanc, 0, 0, 0.97, 0.975, 0.9, 20) if False else None
    cp = [M.cont[3], M.cont[1], M.cont[0], M.cont[4]]
    # tribunes : 4 gradins inclinés (bol rectangulaire), couleurs de sièges alternées
    def gradins(x0, x1, y0, y1, ax, sens, h=5.6):
        n = 8
        for k in range(n):
            e = k / n; d0 = k * 0.62; d1 = (k + 1) * 0.62; z0 = 0.9 + k * (h / n)
            if ax == 'y': ya, yb = (y0 + (y1 - y0) * 0 + (d0 if sens > 0 else -d1), y0 + (d1 if sens > 0 else -d0)) if False else (0, 0)
        return
    def tribune(ax, sens, L0, L1, base, ep=5.4, h=5.4):
        n = 9
        for k in range(n):
            z0 = 0.9 + k * (h / n); z1 = z0 + h / n; d0 = k * (ep / n); d1 = (k + 1) * (ep / n); c = cp[(k // 2) % len(cp)] if k % 2 == 0 else M.beton
            if ax == 'y': B.cub(c, L0, L1, base + sens * d0 if sens > 0 else base - d1, base + sens * d1 if sens > 0 else base - d0, 0.9, z1) if False else None
            if ax == 'y':
                ya, yb = (base + d0, base + d1) if sens > 0 else (base - d1, base - d0); B.cub(c, L0, L1, ya, yb, 0.9, z1)
            else:
                xa, xb = (base + d0, base + d1) if sens > 0 else (base - d1, base - d0); B.cub(c, xa, xb, L0, L1, 0.9, z1)
    tribune('y', -1, -5.6, 5.6, -3.4, 5.0, 5.2); tribune('y', 1, -5.6, 5.6, 3.4, 5.0, 6.4); tribune('x', -1, -3.4, 3.4, -4.8, 3.6, 5.0); tribune('x', 1, -3.4, 3.4, 4.8, 3.6, 5.8)
    # façade extérieure et toit de la tribune principale (arrière +Y côté ombre) et mâts d'éclairage
    B.cub(M.beton, -9.2, 9.2, 8.4, 9.0, 0.0, 7.6); B.cub(M.beton, 8.6, 9.2, -9.2, 9.0, 0.0, 6.0); B.cub(M.beton, -9.2, -8.6, -9.2, 9.0, 0.0, 5.0); B.cub(M.beton, -9.2, 9.2, -9.0, -8.4, 0.0, 4.4)
    B.plaque_haut(M.membrane, M.acier2, [(-9.4, 8.9, 7.8), (9.4, 8.9, 7.8), (9.4, 3.8, 9.6), (-9.4, 3.8, 9.6)], 0.18)
    for sx in (-1, 1):
        for sy in (-1, 1):
            xx, yy = sx * 9.3, sy * 8.9; B.barre(M.alu_c, (xx, yy, 0), (xx, yy, 14.5), 0.2); B.cub(M.lampe, xx - 0.9, xx + 0.9, yy - 0.15, yy + 0.15, 14.5, 15.7)
    for k in range(9): u = -8.0 + k * 2.0; B.cub(M.acier2, u, u + 0.3, -9.05, -8.95, 0.5, 4.2)
    p['_top'] = 15.7


def r_parking(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    x0, x1, y0, y1 = -3.8, 3.7, -3.6, 3.6; nl = 5; hh = 2.9
    B.cub(M.beton, x0, x1, y0, y1, 0.0, 0.3)
    for k in range(nl):
        z = 0.3 + k * hh
        B.cub(M.beton, x0, x1, y0, y1, z + hh - 0.3, z + hh)
        for (a, b, c, d) in ((x0, x1, y0, y0 + 0.22), (x0, x0 + 0.22, y0, y1), (x1 - 0.22, x1, y0, y1)): B.cub(M.pierre_l, a, b, c, d, z + hh - 0.3 - 1.0, z + hh - 0.3)
        for u in (x0 + 0.1, 0.0, x1 - 0.5): B.cub(M.beton, u, u + 0.4, y0, y0 + 0.4, z, z + hh - 0.3)
        for u in (x0, x1 - 0.4): B.cub(M.beton, u, u + 0.4, y1 - 0.4, y1, z, z + hh - 0.3)
        for q in range(4): xx = x0 + 0.9 + q * 1.7; B.cub(M.car[(k + q) % len(M.car)], xx, xx + 1.2, y0 + 0.7, y0 + 2.8, z + 0.05, z + 0.62) if (k * 7 + q * 3) % 5 != 0 else None
        for q in range(3): xx = x0 + 0.9 + q * 2.2; B.cub(M.car[(k + q + 2) % len(M.car)], xx, xx + 1.2, y0 + 3.6 - 3.6 + 4.0, y0 + 6.0, z + 0.05, z + 0.62) if (k + q) % 3 != 1 else None
    zt = 0.3 + nl * hh; B.cub(M.membrane, x0, x1, y0, y1, zt, zt + 0.06); B.cub(M.panneau2, x0 - 0.05, x1 + 0.05, y0 - 0.1, y0 + 0.02, zt - 1.6, zt + 0.7)
    B.cub(M.bleu_p, -1.8, 1.0, y0 - 0.14, y0 - 0.02, zt - 1.2, zt + 0.3); B.cub(M.blanc_p, -1.5, -0.8, y0 - 0.16, y0 - 0.14, zt - 1.0, zt + 0.1)
    for k in range(5): z = 0.3 + k * hh + hh - 0.3 - 1.0
    B.cub(M.v_sombre, 2.2, 3.4, y0 - 0.02, y0 + 0.01, 0.3, 2.4); B.cub(M.rouge_p, -2.5, 2.0, y0 - 0.12, y0 + 0.0, 0.3, 0.7) if False else None
    p['_top'] = zt


def r_station(B, M, rng, p):
    parcelle_n(B, M, 1, 1, mat_sol=M.bitume)
    sh = dict(x0=-3.6, x1=-0.2, y0=0.8, y1=3.5, nf=1, hf=3.4, hr=3.4, style='fen', mur=M.panneau, pas=2.2, lw=0.9, marge=0.8, toit='plat', corniche=False, bandeaux=False, chainage=False, encadre=False, saute=((0, 0), (0, 1)), nu=True)
    Fy, Fx = masse(B, M, rng, sh)
    B.qo(M.verre_f, [Fy.p(0.2, 0.3, 0.1), Fy.p(3.2, 0.3, 0.1), Fy.p(3.2, 2.7, 0.1), Fy.p(0.2, 2.7, 0.1)], Fy.n); enseigne(B, M, Fy, 0.0, 3.4, 2.7, 3.35, M.rouge_p, 0.15)
    zc = 5.0; B.cub(M.panneau, -2.6, 3.4, -3.4, -0.6, zc, zc + 0.5); B.cub(M.rouge_p, -2.65, 3.45, -3.45, -0.55, zc + 0.5, zc + 0.62); B.cub(M.rouge_p, -2.65, 3.45, -3.45, -0.55, zc - 0.12, zc)
    for (x, y) in ((-2.2, -3.0), (-2.2, -1.0), (3.0, -3.0), (3.0, -1.0)): B.cub(M.alu_c, x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0.0, zc)
    for k in range(2):
        xx = -0.6 + k * 2.4; B.cub(M.cont[k % 2 * 4], xx - 0.35, xx + 0.35, -2.4, -1.6, 0.12, 1.5); B.cub(M.v_sombre, xx - 0.28, xx + 0.28, -2.45, -2.38, 0.9, 1.3, sans='') ; B.cub(M.beton, xx - 0.6, xx + 0.6, -2.9, -1.1, 0.0, 0.14)
    B.cub(M.lampe, -2.4, 3.2, -3.35, -0.65, zc - 0.14, zc - 0.12, sans='')
    B.barre(M.alu_c, (3.5, 3.0, 0), (3.5, 3.0, 7.4), 0.2); B.cub(M.rouge_p, 3.0, 4.0, 2.9, 3.1, 6.0, 7.6); B.cub(M.blanc_p, 3.1, 3.9, 2.88, 2.92, 6.2, 7.4)
    voiture(B, M, 1.2, 2.6, 'y', M.car[2], rng); buisson(B, M, -3.9, -3.8, 0.4, rng, [M.fleur_r])
    p['_top'] = 7.6


def r_recharge(B, M, rng, p):
    parcelle_n(B, M, 1, 1, mat_sol=M.bitume)
    zc = 4.4
    for k in range(3): x0 = -3.6 + k * 2.55; B.plaque_haut(M.pv, M.acier2, [(x0, -3.4, zc), (x0 + 2.4, -3.4, zc), (x0 + 2.4, 1.0, zc + 1.0), (x0, 1.0, zc + 1.0)], 0.12)
    for (x, y) in ((-3.2, -3.0), (3.2, -3.0)): B.barre(M.alu_c, (x, y, 0), (x, y, zc + 0.2), 0.2)
    for k in range(4):
        xx = -2.6 + k * 1.9; B.cub(M.panneau2 if k % 2 else M.vert_p, xx - 0.25, xx + 0.25, -1.6, -1.2, 0.12, 1.5); B.cub(M.lampe, xx - 0.12, xx + 0.12, -1.62, -1.6, 1.0, 1.3)
        if k in (0, 2): voiture(B, M, xx + 0.95, -2.2, 'y', M.car[(k + 1) % len(M.car)], rng)
    sh = dict(x0=-3.0, x1=1.2, y0=1.8, y1=3.5, nf=1, hf=3.2, hr=3.2, style='fen', mur=M.panneau, pas=2.4, lw=0.9, marge=0.9, toit='plat', corniche=False, bandeaux=False, chainage=False, encadre=False, saute=((0, 0), (0, 1)), nu=True)
    Fy, _ = masse(B, M, rng, sh); B.qo(M.verre_f, [Fy.p(0.3, 0.3, 0.1), Fy.p(3.9, 0.3, 0.1), Fy.p(3.9, 2.5, 0.1), Fy.p(0.3, 2.5, 0.1)], Fy.n); enseigne(B, M, Fy, 0.0, 4.2, 2.6, 3.1, M.vert_p, 0.15)
    B.barre(M.alu_c, (3.4, 3.0, 0), (3.4, 3.0, 7.0), 0.2); B.cub(M.vert_p, 2.9, 3.9, 2.9, 3.1, 5.6, 7.2); B.cub(M.blanc_p, 3.05, 3.75, 2.88, 2.92, 5.8, 7.0)
    for k in range(3): B.cub(M.pv, -1.8 + k * 1.5, -0.8 + k * 1.5, 1.6, 1.62, 0.0, 0.0) if False else None
    p['_top'] = 7.2


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- industrie
def cheminee_i(B, M, x, y, h, r=0.7, bandes=True):
    B.frustum(M.brique_i, x, y, 0, h, r * 1.25, r * 0.8, 14, caps=True)
    if bandes:
        for k in range(2): z = h * (0.78 + 0.08 * k); B.frustum(M.blanc_p, x, y, z, z + h * 0.035, r * 0.88, r * 0.86, 14, caps=False)
    B.frustum(M.membrane, x, y, h, h + 0.1, r * 0.85, r * 0.7, 14)


def silo(B, M, x, y, h, r=1.1, mat=None):
    B.cyl(mat or M.cuve, x, y, 0, h, r, 16); B.frustum(mat or M.cuve, x, y, h, h + r * 0.55, r, 0.12, 16, caps=True); B.barre(M.alu_c, (x + r * 0.9, y, 0), (x + r * 0.9, y, h), 0.08)


def hall_i(B, M, rng, x0, x1, y0, y1, h, shed=3, mur=None, sock=1.2, portes=2, mat_toit=None):
    m = dict(x0=x0, x1=x1, y0=y0, y1=y1, nf=1, hf=h, hr=h, style='fen', mur=mur or M.tole, sock=0.0, pas=99, lw=0.0, marge=99, toit='shed', shed_n=shed, bandeaux=False, corniche=False, chainage=False, saute=((0, 0),))
    Fy, Fx = masse(B, M, rng, m); W = x1 - x0
    B.cub(M.brique_i, x0, x1, y0 - 0.05, y0 + 0.0, 0.0, sock, sans='') if False else None
    boite_f(B, M.brique_i, Fy, 0, W, 0.0, sock, -0.08, 0.0)
    for k in range(portes): a = 1.0 + k * (W - 2.4) / max(1, portes - 1) if portes > 1 else W / 2 - 1.0; boite_f(B, M.tole2, Fy, a, a + 2.0, 0.0, 3.6, -0.1, 0.0); boite_f(B, M.alu_c, Fy, a - 0.1, a + 2.1, 3.6, 3.75, -0.14, 0.0)
    for k in range(int(W / 2.2)): u = 0.6 + k * 2.2; boite_f(B, M.v_sombre, Fy, u, u + 1.1, h - 2.6, h - 1.4, -0.03, 0.0) if u + 1.1 < W - 0.3 else None
    return m


def r_usine(B, M, rng, p):
    n = p['taille']; cx, cy = {1: (1, 1), 2: (2, 1), 3: (2, 2), 4: (3, 3), 0: (1, 1)}[n]
    parcelle_n(B, M, cx, cy, mat_sol=M.sol_i); hx, hy = 5.0 * cx, 5.0 * cy
    if n == 1:
        hall_i(B, M, rng, -4.0, 2.8, -2.6, 3.4, 7.0, 3, M.tole); cheminee_i(B, M, 3.2, 3.0, 15.0, 0.6); silo(B, M, -3.0, -3.3, 3.6, 0.7) if False else None
        B.cub(M.beton, -4.0, 2.8, -4.0, -2.6, 0.0, 0.5); B.cub(M.cont[2], -3.2, -1.6, -3.9, -2.8, 0.5, 2.6)
        silo(B, M, 3.3, -1.0, 5.5, 0.95)
    elif n == 2:
        hall_i(B, M, rng, -9.4, 3.0, -3.2, 3.6, 7.4, 5, M.tole); hall_i(B, M, rng, 3.0, 8.8, -1.0, 3.6, 9.4, 2, M.brique_i, 0.0, 1)
        cheminee_i(B, M, 7.6, 2.4, 19.0, 0.8); silo(B, M, 5.0, -3.4, 7.0, 1.0); silo(B, M, 7.2, -3.4, 7.0, 1.0)
        for k in range(3): B.cub(M.cont[(k * 2) % len(M.cont)], -8.0 + k * 3.0, -5.6 + k * 3.0, -4.4, -3.4, 0.0, 2.4) if False else None
        B.cub(M.blanc_p, -3.0, 0.2, -4.4, -3.3, 0.5, 3.2); B.cub(M.ventil, -3.0, 0.2, -4.4, -3.3, 0.3, 0.5)
    elif n == 3:
        hall_i(B, M, rng, -9.4, 0.0, -8.0, -1.0, 7.4, 4, M.tole); hall_i(B, M, rng, 0.0, 9.0, -8.0, -1.0, 8.4, 4, M.tole2, 1.2, 2); hall_i(B, M, rng, -9.4, 2.0, 1.0, 8.4, 10.0, 5, M.brique_i, 0.0, 0)
        cheminee_i(B, M, 6.4, 6.4, 22.0, 0.9); cheminee_i(B, M, 8.4, 4.6, 17.0, 0.7)
        for k in range(3): silo(B, M, 4.0 + k * 2.3, 1.8, 8.5, 1.0)
        B.barre(M.alu_c, (2.0, 0.0, 5.0), (8.8, 0.0, 5.0), 0.2); B.cub(M.alu_c, 2.0, 8.8, -0.3, 0.3, 5.0, 5.1)
        for k in range(4): B.cub(M.cont[k], -7.6 + k * 2.3, -6.2 + k * 2.3, 3.6 - 3.6 - 9.0 + 0.0, -8.6, 0.0, 2.4) if False else None
    elif n == 4:
        hall_i(B, M, rng, -14.0, -2.0, -12.5, -3.0, 9.0, 6, M.tole); hall_i(B, M, rng, -2.0, 12.0, -12.5, -3.0, 11.0, 6, M.tole2, 1.2, 3); hall_i(B, M, rng, -14.0, 3.0, 0.5, 13.0, 12.0, 6, M.brique_i, 0.0, 0)
        for k in range(3): cheminee_i(B, M, 7.0 + k * 2.6, 9.5, 24.0 + k * 3.0, 0.9)
        for k in range(5): silo(B, M, 5.0 + k * 2.4, 3.5, 10.0, 1.05)
        B.cub(M.alu_c, 3.0, 12.4, 2.0, 2.5, 6.0, 6.2)
    else:   # fonderie : halle basse, four et cheminée
        hall_i(B, M, rng, -4.0, 2.8, -2.6, 3.4, 6.0, 2, M.brique_i, 0.0, 1); B.cub(M.brique_i, 2.8, 4.0, 0.4, 3.0, 0.0, 6.2)
        cheminee_i(B, M, -2.5, 3.2, 17.0, 0.55); B.cyl(M.dore, 3.2, -2.9, 0.0, 0.6, 0.6, 12) if False else None
        B.cub(M.cont[5], 1.0, 3.8, -3.9, -2.8, 0.0, 1.0); B.cub(M.dore, 1.2, 3.6, -3.7, -3.0, 1.0, 1.15)
    p['_top'] = 22.0


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- port
def portique_q(B, M, x, y0, y1, h=14.0, saillie=-8.0):
    """Portique à conteneurs : deux jambes, poutre transversale et flèche relevée côté eau."""
    for yy in (y0, y1):
        for xx in (x - 1.2, x + 1.2): B.barre(M.acier2, (xx, yy, 0), (xx, yy, h), 0.28)
        B.barre(M.acier2, (x - 1.2, yy, h * 0.55), (x + 1.2, yy, h * 0.55), 0.16)
    B.cub(M.acier2, x - 1.5, x + 1.5, y0 - 0.3, y1 + 0.3, h, h + 1.0); B.cub(M.rouge_p, x - 1.2, x + 1.2, y0 + (y1 - y0) * 0.45, y0 + (y1 - y0) * 0.55, h + 1.0, h + 2.6)
    B.barre(M.acier2, (x, y0 - 0.2, h + 0.5), (x, y0 + saillie, h + 4.2), 0.3)
    B.cub(M.alu_c, x - 0.7, x + 0.7, y0 + saillie * 0.4, y0 + saillie * 0.4 + 2.0, h + 0.2, h + 1.2) if False else None


def r_port(B, M, rng, p):
    parcelle_n(B, M, 2, 2, mat_sol=M.sol_i); B.cub(M.beton, -9.3, 9.3, -9.3, -8.2, 0.0, 0.5)
    ctn = M.cont
    for xg in (-5.5, 2.0):
        for yy in (-7.6, -4.8):
            for xx in (xg - 1.3, xg + 1.3): B.barre(M.acier2, (xx, yy, 0.5), (xx, yy, 13.0), 0.3)
        B.cub(M.acier2, xg - 1.6, xg + 1.6, -8.0, -4.4, 13.0, 13.9); B.cub(M.rouge_p, xg - 1.0, xg + 1.0, -6.6, -5.8, 13.9, 15.4)
        B.barre(M.acier2, (xg, -8.0, 13.6), (xg, -12.5, 17.0), 0.3); B.barre(M.acier2, (xg - 1.2, -7.6, 13.0), (xg - 1.2, -4.8, 13.0), 0.2)
    for gx in range(5):
        for gy in range(3):
            for lv in range(1 + (gx * 2 + gy) % 3):
                B.cub(ctn[(gx * 3 + gy * 5 + lv) % len(ctn)], -8.6 + gx * 3.3, -5.6 + gx * 3.3 + 0.2, -2.8 + gy * 2.9, -0.6 + gy * 2.9, lv * 2.6 + 0.02, lv * 2.6 + 2.55)
    hall_i(B, M, rng, 1.0, 8.6, 3.5, 8.8, 7.0, 3, M.tole2, 1.2, 2)
    B.barre(M.alu_c, (-8.8, 8.2, 0), (-8.8, 8.2, 9.0), 0.16); B.cub(M.lampe, -9.4, -8.2, 8.0, 8.4, 9.0, 9.4)
    p['_top'] = 22.0


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- énergie
def tour_refroidissement(B, M, x, y, h=17.0, r=3.4):
    prof = [(r, 0.0), (r * 0.93, h * 0.2), (r * 0.78, h * 0.55), (r * 0.76, h * 0.72), (r * 0.82, h * 0.9), (r * 0.86, h)]
    B.lathe(M.beton, x, y, prof, 28, True); B.cyl(M.cuve2, x, y, h - 0.6, h - 0.5, r * 0.84, 28)


def r_energie(B, M, rng, p):
    t = p['centrale']
    if t == 'plant':      # centrale charbon / thermique 2×1
        parcelle_n(B, M, 2, 1, mat_sol=M.sol_i)
        hall_i(B, M, rng, -9.0, -1.0, -3.4, 3.6, 10.0, 4, M.tole, 1.0, 1); B.cub(M.brique_i, -1.0, 4.0, -3.0, 3.2, 0.0, 14.0); B.cub(M.alu_c, -1.1, 4.1, -3.1, 3.3, 14.0, 14.2)
        cheminee_i(B, M, 6.0, 2.4, 24.0, 0.8); tour_refroidissement(B, M, 6.4, -1.0, 15.0, 2.6)
        for k in range(3): B.cub(M.cont[4], -9.0 + k * 0.0, -8.0, -4.6 + k * 0.0, -4.0, 0, 0) if False else None
        B.cub(M.cuve2, -9.0, -3.0, -4.6, -3.6, 0.0, 1.8) if False else None
        B.barre(M.alu_c, (-1.0, -3.6, 5.0), (-1.0, -3.6, 5.0), 0.1) if False else None
    elif t == 'nuclear':  # 3×3 : bâtiment réacteur à dôme, salle des machines, 2 tours aéroréfrigérantes
        parcelle_n(B, M, 3, 3, mat_sol=M.sol_i)
        B.cyl(M.beton, -3.0, -3.5, 0.0, 12.0, 4.2, 28); B.sphere(M.beton, -3.0, -3.5, 12.0, 4.2, 20, 1, 1, 0.75); B.cyl(M.cuve2, -3.0, 6.0, 0.0, 7.0, 2.4, 20); B.cub(M.beton, 1.0, 4.0, -3.5, 3.5, 0.0, 5.0)
        hall_i(B, M, rng, -13.5, -7.0, -11.0, 3.0, 9.0, 3, M.tole2, 1.2, 1)
        tour_refroidissement(B, M, 9.0, 8.0, 20.0, 4.0); tour_refroidissement(B, M, 9.0, -3.5, 20.0, 4.0)
        cheminee_i(B, M, -1.5, -4.0, 14.0, 0.45, False) if False else None
    elif t == 'wind':     # éolienne 1×1
        parcelle_n(B, M, 1, 1, mat_sol=M.gazon)
        B.frustum(M.turbine, 0, 0, 0, 24.0, 0.55, 0.28, 14, caps=True); B.cub(M.turbine, -0.55, 0.9, -0.4, 0.4, 24.0, 25.0); B.cyl(M.alu_c, -0.9, 0.0, 24.1, 24.9, 0.4, 10)
        for k in range(3):
            a = math.radians(90 + 120 * k + 8); ex, ez = -1.0 + 0.0, 24.5
            B.loft(M.pale, [[V((-1.0 + dx, dy * 0.0 + 0.0, ez)) + V((0, 1, 0)) * 0 + V((0, 0, 0)) for dx, dy in ((0.0, 0.0),)]] * 1, True, False) if False else None
            tip = V((-1.0, -0.0 + 0.0, ez)) + V((0, math.cos(a), math.sin(a))) * 11.0
            B.barre(M.pale, (-1.0, 0.0, ez), tuple(tip), 0.45)
        B.sphere(M.turbine, -1.1, 0.0, 24.5, 0.55, 10)
        B.cub(M.cuve2, 1.5, 3.2, 1.5, 3.2, 0.0, 2.0)
    elif t == 'pylon':    # pylône à treillis 1×1
        parcelle_n(B, M, 1, 1, mat_sol=M.gazon); h = 17.0
        for sx in (-1, 1):
            for sy in (-1, 1): B.barre(M.acier_p, (sx * 2.0, sy * 2.0, 0), (sx * 0.4, sy * 0.4, h), 0.22)
        for k in range(8):
            z = 1.0 + k * 2.0; w = 2.0 - (z / h) * 1.6
            for (a, b, c, d) in ((-w, w, -w, -w), (-w, w, w, w), (-w, -w, -w, w), (w, w, -w, w)): B.barre(M.acier_p, (a, c, z), (b, d, z), 0.1)
            if k < 7: B.barre(M.acier_p, (-w, -w, z), (w * 0.9, -w * 0.9 + 0.0, z + 2.0), 0.08); B.barre(M.acier_p, (w, -w, z), (-w * 0.9, -w * 0.9, z + 2.0), 0.08)
        for z, hw in ((11.5, 4.6), (14.5, 3.6), (h - 0.6, 2.6)):
            B.barre(M.acier_p, (-hw, 0, z), (hw, 0, z), 0.2)
            for sx in (-1, 1): B.cub(M.cuve2, sx * hw - 0.12, sx * hw + 0.12, -0.12, 0.12, z - 1.0, z)
    else:                 # centrale solaire 5×4 : rangées de panneaux, local onduleurs
        parcelle_n(B, M, 5, 4, mat_sol=M.gravier)
        for r in range(7):
            yy = -17.0 + r * 4.9
            for c in range(9):
                xx = -22.0 + c * 5.0
                B.plaque_haut(M.pv, M.acier2, [(xx, yy, 0.8), (xx + 4.6, yy, 0.8), (xx + 4.6, yy + 3.1, 2.3), (xx, yy + 3.1, 2.3)], 0.08)
                B.barre(M.alu_c, (xx + 0.4, yy + 2.0, 0.0), (xx + 0.4, yy + 2.0, 1.6), 0.1); B.barre(M.alu_c, (xx + 4.2, yy + 2.0, 0.0), (xx + 4.2, yy + 2.0, 1.6), 0.1)
        B.cub(M.panneau, 18.0, 22.0, 14.0, 17.0, 0.0, 3.0); B.cub(M.alu_c, 17.9, 22.1, 13.9, 17.1, 3.0, 3.15); B.cub(M.vert_p, 18.0, 22.0, 13.95, 14.0, 0.2, 2.6)
    p['_top'] = 24.0


def r_puits(B, M, rng, p):
    t = p['puits']; parcelle_n(B, M, 1, 1, mat_sol=M.gravier)
    if t == 'oil':
        B.cub(M.beton, -2.4, 2.4, -1.4, 1.4, 0.0, 0.35)
        B.cub(M.rouge_p, -2.2, 0.8, -0.6, 0.6, 0.35, 1.6); B.cub(M.acier2, 0.8, 2.0, -0.35, 0.35, 0.35, 2.4)
        pv = (0.0, 0.0)
        B.barre(M.acier2, (-0.2, -0.9, 1.6), (-0.2, -0.9, 6.0), 0.3); B.barre(M.acier2, (-0.2, 0.9, 1.6), (-0.2, 0.9, 6.0), 0.3); B.barre(M.acier2, (-0.2, -0.9, 6.0), (-0.2, 0.9, 6.0), 0.3)
        B.barre(M.cuve, (-3.4, 0.0, 5.0), (2.6, 0.0, 6.8), 0.5); B.cub(M.cuve, -4.0, -2.8, -0.5, 0.5, 4.3, 6.1)
        B.barre(M.alu_c, (-3.2, 0.0, 4.8), (-3.2, 0.0, 0.6), 0.12); B.barre(M.acier2, (2.4, 0.0, 6.6), (1.6, 0.0, 1.6), 0.2)
        B.cyl(M.cuve2, 3.0, -2.6, 0.0, 3.0, 1.3, 16); B.cyl(M.cuve2, 3.0, 2.4, 0.0, 3.0, 1.3, 16)
        B.cub(M.cuve, -3.6, -2.0, 2.0, 3.6, 0.0, 1.4)
    else:
        B.cub(M.beton, -2.4, 2.4, -1.8, 1.8, 0.0, 0.35); B.cyl(M.acier2, -1.0, 0.0, 0.35, 2.4, 0.35, 12)
        for k in range(4): B.cub(M.rouge_p, -1.5, -0.5, -0.12, 0.12, 0.8 + k * 0.4, 1.0 + k * 0.4) if False else B.cyl(M.rouge_p, -1.0, 0.0, 0.8 + k * 0.45, 0.95 + k * 0.45, 0.55 - 0.02 * k, 12)
        B.barre(M.acier2, (-1.0, 0, 2.4), (-1.0, 0, 3.0), 0.2); B.cyl(M.cuve, 2.8, -2.0, 0.0, 3.4, 1.2, 16); B.cyl(M.cuve, 2.8, 1.6, 0.0, 3.4, 1.2, 16)
        B.cub(M.panneau, -3.8, -1.8, 1.6, 3.6, 0.0, 2.6); B.cub(M.alu_c, -3.9, -1.7, 1.5, 3.7, 2.6, 2.75)
        B.barre(M.acier_p, (-3.5, -3.0, 0.0), (-3.5, -3.0, 9.0), 0.16); B.cub(M.orange_p, -3.6, -3.4, -3.1, -2.9, 8.8, 9.7)
        B.barre(M.acier2, (-1.0, 0.0, 1.0), (2.8, -2.0, 1.0), 0.18); B.barre(M.acier2, (-1.0, 0.0, 1.0), (2.8, 1.6, 1.0), 0.18)
    p['_top'] = 9.0


def r_mall(B, M, rng, p):
    cx = 2; parcelle_n(B, M, cx, cx, mat_sol=M.pierre_h)
    A = dict(x0=-8.4, x1=8.4, y0=-4.0, y1=8.4, nf=2, hf=4.6, hr=5.2, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False, rez_plein=False, nu=True)
    Fy, Fx = masse(B, M, rng, A)
    atr = dict(x0=-3.0, x1=3.6, y0=-6.4, y1=-3.9, nf=2, hf=4.6, hr=5.2, style='rideau', mur=None, toit='plat', corniche=False)
    masse(B, M, rng, atr)
    zt = A['_zt']
    B.plaque_haut(M.verre_f, M.alu, [(-3.0, -6.4, 10.0), (3.6, -6.4, 10.0), (3.6, -3.9, 12.8), (-3.0, -3.9, 12.8)], 0.1) if False else None
    for k in range(2): boite_f(B, M.panneau2 if k == 0 else M.panneau, Fy, 0.0 + 12.0 * k, 3.9 + 12.0 * k, 0.0, 0.0, 0, 0) if False else None
    boite_f(B, M.panneau2, Fy, 0.0, 16.8, zt - 1.2, zt, -0.25, 0.0); boite_f(B, M.dore, Fy, 0.0, 16.8, zt - 1.4, zt - 1.2, -0.28, 0.0)
    enseigne(B, M, Fy, 5.4, 11.4, zt + 0.2, zt + 2.2, M.panneau2, 0.3)
    for u in (1.0, 15.0): boite_f(B, M.pierre_h, Fy, u - 0.7, u + 0.7, 0.0, zt, -0.5, 0.0)
    R = A['_R']   # climatiseurs de toiture alignés sur plots (jamais des cuves), reliés par un collecteur posé sur la membrane
    for k in range(4): L.clim_toit(B, M, R, 'clim%d' % k, -5.5 + k * 3.4, -1.9, 'Y', 1.6, 0.9, 1.4, 0.15); L.gaine_toit(B, M, R, 'stub%d' % k, (-5.5 + k * 3.4, -1.2), (-5.5 + k * 3.4, -0.5))
    L.gaine_toit(B, M, R, 'collecteur', (-5.5, -0.5), (-5.5 + 3 * 3.4, -0.5))
    B.cub(M.vert_p, 6.0, 7.5, 1.0, 2.5, zt + 0.1, zt + 0.5) if False else None
    parking(B, M, rng, -9.2, 9.2, -9.2, -6.6, 1, 2.8, 0.6)
    for k in range(4): arbre(B, M, -8.4 + k * 5.6, -6.5, 3.4, 0.8, rng, 'feuillu')
    p['_top'] = A['_top'] + 2.2


def r_tv(B, M, rng, p):
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.8, x1=1.6, y0=-3.0, y1=3.2, nf=2, hf=3.6, hr=4.2, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False, porte=(2.7, 2.0, 3.0))
    masse(B, M, rng, m); fy = face_moins_y(-3.0, -3.8)
    for sx in (-1, 1):
        for sy in (-1, 1): B.barre(M.rouge_p if False else M.acier_p, (2.0 + sx * 1.0 + 1.2, 0.4 + sy * 1.0 + 0.0, 0), (2.0 + 1.2 + sx * 0.1, 0.4 + sy * 0.1, 27.0), 0.14)
    for k in range(9): z = 2.0 + k * 3.0; w = 1.0 - k * 0.1; B.barre(M.acier_p, (3.2 - w, 0.4 - w, z), (3.2 + w, 0.4 - w, z), 0.07); B.barre(M.acier_p, (3.2 + w, 0.4 - w, z), (3.2 + w, 0.4 + w, z), 0.07)
    for k in range(4): B.cyl(M.rouge_p if k % 2 == 0 else M.blanc_p, 3.2, 0.4, 6.0 + k * 5.0, 8.6 + k * 5.0, 0.18 - 0.0, 8) if False else None
    B.barre(M.alu_c, (3.2, 0.4, 27.0), (3.2, 0.4, 33.0), 0.12); B.sphere(M.beacon, 3.2, 0.4, 33.2, 0.25, 6)
    B.cyl(M.blanc_p, 3.2, 0.4, 14.0, 14.4, 1.2, 14); B.cyl(M.rouge_p, 3.2, 0.4, 14.4, 14.7, 1.2, 14)
    p['_top'] = 33.0


RECETTES = {'tour': r_tour, 'hotel': r_hotel, 'gare': r_gare, 'eglise': r_eglise, 'stade': r_stade, 'parking': r_parking, 'station': r_station, 'recharge': r_recharge, 'usine': r_usine,
            'port': r_port, 'energie': r_energie, 'puits': r_puits, 'mall': r_mall, 'tv': r_tv}


# ================================================================================================================================================================ VARIANTES DE FORME (plan 'b') des équipements : volumes différents, pas seulement la palette
def b_police(B, M, rng, p):      # commissariat en équerre : aile haute à toit de croupe + aile basse à arcades de garage
    parcelle_n(B, M, 1, 1)
    h = dict(x0=-3.8, x1=-0.2, y0=-3.4, y1=3.4, nf=4, hf=3.1, hr=3.7, sock=0.9, pas=2.6, toit='ardoise', rise=2.0, ins=1.2, chem=False, mur=M.mur, corniche=True, nu=True)
    b = dict(x0=-0.2, x1=3.5, y0=-2.2, y1=3.4, nf=2, hf=3.2, hr=3.8, sock=0.9, pas=2.6, toit='plat', mur=M.mur, porte=(1.85, 1.9, 2.8), corniche=True, nu=True)
    masse(B, M, rng, h); Fy, Fx = masse(B, M, rng, b); porte_vitree(B, M, rng, Fy, 0.9, 2.8, 0.0, 2.8, 3, 2.0); enseigne(B, M, Fy, 0.4, 3.3, 3.2, 3.7, M.bleu_p, 0.3)
    L.mat_toit(B, M, b['_R'], 'mat_drapeau', 2.6, -1.3, 5.0, M.bleu_p, 1.4)   # mât sur platine, sur le toit de l'aile basse
    voiture(B, M, 2.4, -4.0, 'x', M.blanc_p, rng); B.cub(M.bleu_p, 1.2, 3.6, -4.9, -3.1, 0.62, 0.7, sans='z') if False else None
    arbre(B, M, -3.9, -4.4, 3.4, 0.7, rng, 'feuillu'); p['_top'] = h['_top']


def b_pompiers(B, M, rng, p):    # caserne à pignon sur rue, tour de manœuvre fine en façade
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.9, x1=0.8, y0=-3.4, y1=3.3, nf=2, hf=3.3, hr=5.0, pas=2.4, toit='pignon_y', rise=2.6, mur=M.mur, saute=((0, 0), (0, 1), (0, 2)), marge=1.0, bandeaux=True)
    a = dict(x0=0.8, x1=3.6, y0=-1.8, y1=3.3, nf=3, hf=3.1, hr=3.7, pas=2.4, toit='plat', mur=M.mur, porte=(1.4, 1.3, 2.6), nu=True)
    Fy, Fx = masse(B, M, rng, m); masse(B, M, rng, a)
    for k in range(2):
        u0 = 0.3 + k * 2.2; boite_f(B, M.alu_c, Fy, u0, u0 + 1.9, 0.0, 4.0, 0.1, 0.2)
        for q in range(9): boite_f(B, M.acier, Fy, u0, u0 + 1.9, 0.2 + q * 0.42, 0.23 + q * 0.42, 0.04, 0.12)
        boite_f(B, M.pierre_l, Fy, u0 - 0.15, u0 + 2.05, 4.0, 4.2, -0.1, 0.0)
    boite_f(B, M.rouge_p, Fy, 0.0, 4.7, 4.3, 4.55, -0.12, 0.0)
    B.cub(M.mur, 3.0, 3.8, -3.6, -2.8, 0.0, 13.0); B.cub(M.pierre_l, 2.9, 3.9, -3.7, -2.7, 13.0, 13.3); B.frustum(M.ard_y, 3.4, -3.2, 13.3, 15.4, 1.3, 0.05, 4, 1, 1, False, True, rot=math.pi / 4)
    for k in range(3): z = 3.5 + k * 3.1; B.cub(M.v_sombre, 3.15, 3.65, -3.65, -3.6, z, z + 1.5)
    p['_top'] = 15.4


def b_maternelle(B, M, rng, p):  # école en L à toits plats colorés, cour d'angle
    parcelle_n(B, M, 1, 1); pelouse(B, M, -4.0, 4.0, -4.0, -1.0)
    a = dict(x0=-3.7, x1=0.6, y0=-0.6, y1=3.3, nf=1, hf=3.0, hr=3.4, pas=2.2, lw=0.8, marge=0.9, toit='plat', mur=M.panneau, bandeaux=False, corniche=False, chainage=False, encadre=False, nu=True)
    b = dict(x0=0.6, x1=3.5, y0=-2.8, y1=3.3, nf=1, hf=3.0, hr=3.6, pas=2.2, lw=0.8, marge=0.9, porte=(1.5, 1.5, 2.4), toit='pignon_x', rise=1.4, mur=M.panneau2, bandeaux=False, corniche=False, chainage=False, encadre=False)
    masse(B, M, rng, a); Fy, _ = masse(B, M, rng, b); porte_vitree(B, M, rng, Fy, 0.75, 2.25, 0.0, 2.4, 2, 1.6)
    aire_de_jeux(B, M, rng, -3.6, -0.4, -3.8, -1.4); B.cub(M.jaune_p, a['x0'] + 0.3, a['x1'] - 0.3, a['y0'] + 0.3, a['y1'] - 0.3, 3.4 + 0.1, 3.6) if False else None
    for k in range(4): B.cub((M.rouge_p, M.jaune_p, M.vert_p, M.bleu_p)[k], -3.4 + k * 1.1, -2.6 + k * 1.1, -0.65, -0.5, 0.0, 0.9) if False else None
    arbre(B, M, 3.7, -3.4, 3.0, 0.8, rng, 'feuillu'); p['_top'] = 5.5


def b_creche(B, M, rng, p):      # crèche en U autour d'un patio de jeux
    parcelle_n(B, M, 1, 1)
    for (x0, x1, y0, y1, mur, extra) in ((-3.8, -1.2, -3.3, 3.4, M.panneau, {}), (1.2, 3.6, -3.3, 3.4, M.panneau2, {}), (-1.2, 1.2, 1.0, 3.4, M.panneau, {})):
        m = dict(x0=x0, x1=x1, y0=y0, y1=y1, nf=1, hf=3.0, hr=3.3, pas=2.2, lw=0.75, marge=0.9, toit='plat', mur=mur, bandeaux=False, corniche=False, chainage=False, encadre=False, nu=True)
        if x0 == 1.2: m['porte'] = (1.2, 1.4, 2.4)
        Fy, _ = masse(B, M, rng, m)
        if x0 == 1.2: porte_vitree(B, M, rng, Fy, 0.5, 1.9, 0.0, 2.4, 2, 1.5)
        B.cub(M.feuille_h, x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 3.9, 4.05, sans='z')
    B.cub(M.vert_p, -1.2, 1.2, -3.3, 1.0, 0.0, 0.05, sans='z'); B.cub(M.jaune_p, -0.8, 0.8, -1.4, 0.2, 0.05, 0.3)
    arbre(B, M, 0.0, -3.6, 3.0, 0.8, rng, 'feuillu'); p['_top'] = 4.0


def b_college(B, M, rng, p):     # collège en U : deux ailes parallèles et cour ouverte vers le terrain de sport
    parcelle_n(B, M, 2, 2); pelouse(B, M, -8.8, 8.8, -8.8, -6.0)
    A = dict(x0=-8.4, x1=8.0, y0=3.0, y1=8.2, nf=3, hf=3.3, hr=3.7, pas=3.0, toit='ardoise', rise=2.2, chem=False, mur=M.mur, porte=(8.0, 1.8, 2.7))
    Bm = dict(x0=-8.4, x1=-4.6, y0=-5.5, y1=3.0, nf=2, hf=3.3, hr=3.7, pas=3.0, toit='ardoise', rise=2.0, chem=False, mur=M.mur)
    Cm = dict(x0=4.6, x1=8.0, y0=-5.5, y1=3.0, nf=2, hf=3.3, hr=3.7, pas=3.0, toit='ardoise', rise=2.0, chem=False, mur=M.mur)
    masse(B, M, rng, Bm); masse(B, M, rng, Cm); Fy, _ = masse(B, M, rng, A); porte_vitree(B, M, rng, Fy, 7.1, 8.9, 0.0, 2.7, 3, 2.2) if False else None
    B.cub(M.panneau2, -4.0, 4.2, -5.5, 2.6, 0.0, 0.03, sans='z')
    for (a, b, c, d) in ((-3.8, 4.0, -5.3, -5.24), (-3.8, 4.0, 2.4, 2.46), (-3.8, -3.74, -5.3, 2.4), (3.94, 4.0, -5.3, 2.4)): B.cub(M.blanc, a, b, c, d, 0.03, 0.035, sans='z')
    mat_flag(B, M, 5.0, -6.5, 0.0, 6.0); arbre(B, M, -7.0, -7.4, 3.8, 1.0, rng, 'feuillu'); arbre(B, M, -3.6, -7.6, 3.6, 0.9, rng, 'feuillu'); p['_top'] = A['_top']


def b_lycee(B, M, rng, p):       # lycée campus : trois bâtiments barres reliés par une coursive vitrée, toitures à pans
    parcelle_n(B, M, 3, 2); pelouse(B, M, -13.8, 13.8, -9.0, -3.0)
    for (x0, x1, y0, y1, nf, toit) in ((-13.0, -5.0, -1.0, 7.5, 3, 'pignon_x'), (-2.8, 5.2, 1.0, 8.5, 5, 'plat'), (7.2, 13.0, -2.0, 7.5, 3, 'pignon_x')):
        m = dict(x0=x0, x1=x1, y0=y0, y1=y1, nf=nf, hf=3.4, hr=3.9, pas=3.0, toit=toit, rise=2.6, mur=M.mur, sock=0.8, nu=True)
        if x0 == -2.8: m['porte'] = (4.0, 2.4, 3.0)
        Fy, _ = masse(B, M, rng, m)
        if x0 == -2.8: porte_vitree(B, M, rng, Fy, 2.8, 5.2, 0.0, 3.0, 3, 2.4)
    B.cub(M.verre_f, -5.0, -2.8, 3.0, 4.6, 0.0, 3.4); B.cub(M.alu, -5.0, -2.8, 3.0, 4.6, 3.4, 3.55); B.cub(M.verre_f, 5.2, 7.2, 3.0, 4.6, 0.0, 3.4); B.cub(M.alu, 5.2, 7.2, 3.0, 4.6, 3.4, 3.55)
    B.cub(M.vert_p, -7.0, 7.0, -7.4, -3.0, 0.0, 0.03, sans='z')
    for (a, b, c, d) in ((-6.8, 6.8, -7.2, -7.14), (-6.8, 6.8, -3.2, -3.14), (-6.8, -6.74, -7.2, -3.2), (6.74, 6.8, -7.2, -3.2)): B.cub(M.blanc, a, b, c, d, 0.03, 0.035, sans='z')
    for k in range(4): arbre(B, M, -12.5 + k * 8.4, -9.3, 3.8, 1.0, rng, 'feuillu')
    p['_top'] = 20.0


def b_mairie(B, M, rng, p):      # hôtel de ville à arcades, beffroi central et toit mansardé
    parcelle_n(B, M, 2, 2); pelouse(B, M, -8.8, 8.8, -8.8, -5.2)
    C0 = dict(x0=-7.6, x1=7.6, y0=-3.5, y1=5.0, nf=3, hf=3.8, hr=5.0, pas=3.0, toit='ardoise', rise=3.6, ins=2.6, chem=True, mur=M.mur, sock=1.2, porte=(7.6, 2.8, 3.8), corniche=True, nu=True)
    Fy, Fx = masse(B, M, rng, C0)
    for k in range(7):
        u = 1.0 + k * 2.2; boite_f(B, M.pierre_l, Fy, u, u + 0.5, 0.0, 5.0, -1.6, 0.0)
    boite_f(B, M.pierre_l, Fy, 0.6, 15.0, 5.0, 5.4, -1.8, 0.0); boite_f(B, M.pierre_l, Fy, 0.6, 15.0, 0.0, 0.3, -1.8, 0.0)
    for k in range(6): u0 = 1.5 + k * 2.2; boite_f(B, M.pierre_l, Fy, u0, u0 + 1.6, 5.4, 6.2, -1.8, -1.6)
    porte_vitree(B, M, rng, Fy, 6.4, 9.2, 0.0, 3.8, 0, 0)
    tour_horloge(B, M, rng, -0.0, 0.6, C0['_zc'] - 0.0, 3.8, 3.6, 'coupole'); mat_flag(B, M, 4.8, 2.4, C0['_zc'], 5.0)
    B.cyl(M.pierre_l, 0, -7.0, 0.0, 0.5, 1.8, 20); B.cyl(M.v_sombre, 0, -7.0, 0.5, 0.52, 1.6, 20); B.sphere(M.pierre_l, 0, -7.0, 1.6, 0.45, 8)
    for k in range(5): arbre(B, M, -8.4 + k * 4.2, -8.2, 3.6, 0.9, rng, 'feuillu') if k != 2 else None
    p['_top'] = C0['_top'] + 8.0


def b_hopital(B, M, rng, p):     # hôpital en croix : tour centrale de lits et deux ailes basses colorées
    parcelle_n(B, M, 3, 3); pelouse(B, M, -14.0, -2.0, -14.0, -9.0)
    T = dict(x0=-3.5, x1=5.5, y0=-4.5, y1=4.5, nf=9, hf=3.3, hr=3.9, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False)
    A = dict(x0=-13.0, x1=-3.5, y0=-3.0, y1=3.5, nf=3, hf=3.3, hr=3.9, style='bande', mur=M.panneau2, toit='plat', bandeaux=False, corniche=False, chainage=False)
    Cc = dict(x0=5.5, x1=13.0, y0=-3.0, y1=3.5, nf=3, hf=3.3, hr=3.9, style='bande', mur=M.panneau, toit='plat', bandeaux=False, corniche=False, chainage=False)
    Lb = dict(x0=-3.5, x1=5.5, y0=-10.0, y1=-4.5, nf=2, hf=3.5, hr=4.4, style='rideau', mur=None, toit='plat', corniche=False)
    masse(B, M, rng, A); masse(B, M, rng, Cc); Fy0, _ = masse(B, M, rng, T); Fl, _ = masse(B, M, rng, Lb)
    zt = T['_zt']; Fs = face_moins_y(-4.5, -3.5)
    boite_f(B, M.blanc_p, Fs, 5.0, 8.4, zt - 4.4, zt - 0.6, -0.14, 0.0); boite_f(B, M.rouge_p, Fs, 6.1, 7.3, zt - 4.1, zt - 0.9, -0.17, -0.14); boite_f(B, M.rouge_p, Fs, 5.2, 8.2, zt - 3.1, zt - 1.9, -0.20, -0.14)
    auvent(B, M, Fl, 2.0, 7.0, 3.6, 3.0, 0.2, M.blanc_p)
    ztl = A['_zt'] + 0.6; hxp, hyp = -8.0, 0.2
    B.cyl(M.panneau2, hxp, hyp, ztl, ztl + 0.12, 2.6, 28); B.cyl(M.blanc_p, hxp, hyp, ztl + 0.12, ztl + 0.14, 2.2, 28)
    for (a, b, c, d) in ((hxp - 0.9, hxp - 0.6, hyp - 1.0, hyp + 1.0), (hxp + 0.6, hxp + 0.9, hyp - 1.0, hyp + 1.0), (hxp - 0.9, hxp + 0.9, hyp - 0.15, hyp + 0.15)): B.cub(M.blanc_p, a, b, c, d, ztl + 0.15, ztl + 0.18, sans='z')
    parking(B, M, rng, 6.0, 13.8, -13.5, -8.0, 1, 2.7, 0.6)
    for k in range(3): arbre(B, M, -11.5 + k * 3.8, -12.8, 3.8, 1.0, rng, 'feuillu')
    p['_top'] = T['_top']


def b_super(B, M, rng, p, grand=False):   # grande surface en L : halle à toit en dents de scie + pavillon d'entrée vitré à pignon
    cx = 3 if grand else 2; parcelle_n(B, M, cx, cx); h = 5.0 * cx - 1.3
    hr = 6.4 if not grand else 7.6
    m = dict(x0=-h + 0.4, x1=h - 0.4, y0=-h * 0.05, y1=h - 0.3, nf=1, hf=hr, hr=hr, style='bande', mur=M.panneau, toit='shed', shed_n=5 if grand else 4, rez_plein=True, bandeaux=False, corniche=False, chainage=False)
    Fy, Fx = masse(B, M, rng, m); W = m['x1'] - m['x0']
    pv = dict(x0=m['x0'] + 0.6, x1=m['x0'] + 0.6 + (7.0 if not grand else 9.0), y0=m['y0'] - 2.8, y1=m['y0'], nf=1, hf=5.2, hr=5.2, style='rideau', mur=None, toit='pignon_y', rise=1.6, corniche=False)
    masse(B, M, rng, pv); boite_f(B, M.panneau2, Fy, 0.4, 0.4 + (7.0 if not grand else 9.0), 5.4, 6.4, -2.9, -2.7) if False else None
    pw = 9.0 if grand else 7.0; ux = m['x0'] + 0.6 + pw + 0.6 - m['x0']       # vitrine de façade (verre sombre + montants) à côté du pavillon d'entrée : le rez n'est plus un mur plein
    boite_f(B, M.v_sombre, Fy, 0.6 + pw + 0.6, W * 0.52, 0.2, 3.4, -0.10, 0.05)
    for q in range(int((W * 0.52 - (0.6 + pw + 0.6)) / 1.5) + 1): u = 0.6 + pw + 0.6 + q * 1.5; boite_f(B, M.alu_c, Fy, u - 0.05, u + 0.05, 0.2, 3.5, -0.13, 0.0)
    enseigne(B, M, Fy, (W * 0.55), W * 0.55 + 5.0, hr - 1.5, hr - 0.4, M.blanc_p, 0.25); boite_f(B, M.panneau2, Fy, W * 0.55 - 0.2, W - 0.4, hr - 2.2, hr - 1.6, -0.25, 0.0)
    parking(B, M, rng, m['x0'] + 9.0 if False else -h + 2.0, h - 0.4, -h + 0.6, m['y0'] - 3.4, 1 if not grand else 2, 2.8, 0.5)
    B.barre(M.alu_c, (-h + 1.0, m['y0'] - 4.0, 0), (-h + 1.0, m['y0'] - 4.0, 8.0 if not grand else 11.0), 0.2); B.cub(M.panneau2, -h + 0.4, -h + 1.6, m['y0'] - 4.2, m['y0'] - 3.8, 6.4 if not grand else 9.4, 8.0 if not grand else 11.2)
    p['_top'] = m['_top']


def b_hyper(B, M, rng, p): b_super(B, M, rng, p, True)


def b_marche(B, M, rng, p):      # halle couverte à colonnes, étals sous la toiture
    parcelle_n(B, M, 1, 1); pelouse(B, M, -4.0, 4.0, -4.0, 4.0) if False else None
    M.toile_r = L.mat_toile('toile_r', (0.78, 0.12, 0.10), (0.93, 0.89, 0.80), 0.42); M.toile_v = L.mat_toile('toile_v', (0.12, 0.42, 0.22), (0.93, 0.89, 0.80), 0.42)
    B.cub(M.pierre_l, -3.8, 3.6, -3.4, 3.2, 0.0, 0.3)
    for ix in range(4):
        for iy in range(2):
            x = -3.4 + ix * 2.4; y = -3.0 + iy * 6.0; B.barre(M.acier2, (x, y, 0.3), (x, y, 4.6), 0.28)
    toit_pente(B, M, -3.9, 3.7, -3.5, 3.3, 4.6, 2.6, 'x', rng)
    for k in range(4):
        x0 = -3.0 + k * 1.9; B.cub(M.caisse, x0, x0 + 1.5, -1.6, -0.6, 0.3, 1.1); B.plaque_haut((M.toile_r, M.toile_v)[k % 2], (M.toile_r, M.toile_v)[k % 2], [(x0 - 0.1, -1.9, 2.9), (x0 + 1.6, -1.9, 2.9), (x0 + 1.6, -0.2, 2.3), (x0 - 0.1, -0.2, 2.3)], 0.02)
        for q in range(4): B.sphere((M.pomme, M.orange, M.salade, M.citron)[(q + k) % 4], x0 + 0.3 + q * 0.3, -1.1, 1.2, 0.14, 6)
    B.cub(M.vert_p, -3.9, 3.7, -3.55, -3.45, 3.6, 4.6) if False else None
    p['_top'] = 7.3


def b_banque(B, M, rng, p):      # banque contemporaine : socle de pierre, volume vitré en porte-à-faux
    parcelle_n(B, M, 1, 1)
    s = dict(x0=-3.8, x1=3.5, y0=-3.0, y1=3.3, nf=1, hf=4.2, hr=4.6, sock=1.0, pas=2.5, toit='aucun', mur=M.mur, porte=(3.65, 1.8, 3.2), corniche=False, nu=True)
    Fy, _ = masse(B, M, rng, s); porte_vitree(B, M, rng, Fy, 2.75, 4.55, 0.0, 3.2, 0, 0)
    g = dict(x0=-3.8, x1=2.4, y0=-3.9, y1=3.3, nf=3, hf=3.4, hr=3.4, z0=s['_zt'], style='rideau', mur=None, toit='plat', corniche=False)
    masse(B, M, rng, g); B.cub(M.dore, -3.8, 2.4, -4.0, -3.9, s['_zt'] - 0.4, s['_zt'] + 0.2) if False else None
    for u in (-3.6, 2.2): B.barre(M.alu_c, (u, -3.7, 0.0), (u, -3.7, s['_zt']), 0.25)
    B.cub(M.panneau2, -3.8, 3.4, -3.62, -3.55, 0.0, 0.0) if False else None
    arbre(B, M, 3.9, 2.4, 3.4, 0.7, rng, 'feuillu'); p['_top'] = g['_top']


def b_agence(B, M, rng, p):      # agence d'angle à toit mansardé et vitrine d'angle
    parcelle_n(B, M, 1, 1)
    m = dict(x0=-3.8, x1=3.4, y0=-3.0, y1=3.2, nf=3, hf=3.1, hr=4.0, pas=2.6, lw=0.65, marge=1.1, sock=0.0, toit='ardoise', rise=2.4, ins=1.0, chem=True, mur=M.mur, saute=((0, 0), (0, 1), (0, 2)), corniche=True)
    Fy, Fx = masse(B, M, rng, m)
    boite_f(B, M.v_sombre, Fy, 0.3, 6.9, 0.35, 3.5, -0.10, 0.05)       # vitrine en verre sombre lisible (audit : l'ancien verre clair se lisait « panneaux aveugles »)
    for k in range(7): u = 0.3 + k * 1.1; boite_f(B, M.alu_c, Fy, u - 0.05, u + 0.05, 0.3, 3.55, -0.1, 0.1)
    boite_f(B, M.v_porte, Fy, 2.9, 4.3, 0.0, 2.9, -0.12, 0.05)         # porte d'entrée vitrée (verre plus clair que la vitrine)
    for u in (2.9, 3.6, 4.3): boite_f(B, M.alu_c, Fy, u - 0.06, u + 0.06, 0.0, 2.95, -0.14, 0.0)
    boite_f(B, M.alu_c, Fy, 2.9, 4.3, 2.9, 3.0, -0.14, 0.0)
    auvent(B, M, Fy, 0.2, 7.0, 3.7, 1.2, 0.15, M.panneau2); enseigne(B, M, Fy, 0.3, 6.9, 3.9, 4.4, M.panneau2, 0.18)
    buisson(B, M, 3.7, -3.6, 0.38, rng, [M.fleur_r]); arbre(B, M, 3.85, 2.4, 3.2, 0.65, rng, 'feuillu'); p['_top'] = m['_top']


def b_entrepot(B, M, rng, p):    # entrepôt à toit à deux pans, quais de chargement et camions
    parcelle_n(B, M, 1, 1); B.cub(M.bitume, -4.0, 4.0, -4.0, -2.2, 0.0, 0.03, sans='z')
    m = dict(x0=-4.0, x1=3.6, y0=-2.2, y1=3.4, nf=1, hf=7.0, hr=7.0, style='fen', mur=M.acier, toit='pignon_x', rise=2.2, pas=99, lw=0.0, marge=99, bandeaux=False, corniche=False, chainage=False, saute=((0, 0),))
    Fy, Fx = masse(B, M, rng, m)
    for k in range(4): a = 0.5 + k * 1.8; boite_f(B, M.acier2, Fy, a, a + 1.5, 1.0, 3.4, 0.10, 0.2); boite_f(B, M.fer, Fy, a - 0.1, a + 1.6, 3.4, 3.55, -0.1, 0.0)
    B.cub(M.beton, -4.0, 3.6, -3.3, -2.2, 0.0, 1.0)
    B.cub(M.blanc_p, -2.6, 0.2, -4.0, -3.4, 1.1, 3.8); B.cub(M.vert_p if False else M.bleu_p, -2.6, -0.8, -4.0, -3.4, 1.1, 3.8) if False else None; B.cub(M.rouge_p, -3.8, -2.7, -4.0, -3.4, 1.1, 2.8)
    B.cub(M.ventil, -2.6, 0.2, -4.0, -3.4, 0.5, 1.1); boite_f(B, M.acier2, Fy, 0, 7.6, 5.4, 5.9, -0.12, 0.0)
    p['_top'] = m['_top']


RECETTES_B = {'police': b_police, 'pompiers': b_pompiers, 'maternelle': b_maternelle, 'creche': b_creche, 'college': b_college, 'lycee': b_lycee, 'mairie': b_mairie, 'hopital': b_hopital,
              'supermarche': b_super, 'hypermarche': b_hyper, 'marche': b_marche, 'banque': b_banque, 'agence': b_agence, 'entrepot': b_entrepot}
