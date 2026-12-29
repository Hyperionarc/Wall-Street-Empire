#!/usr/bin/env python3
"""GABARIT BLENDER DU PORT v3 (job FLUX 'aaa_spc_port_a') : terminal à conteneurs lisible comme un vrai port.

Pourquoi : l'ancien gabarit (blender_bat_equip2.r_port : deux « tables à quatre pieds », conteneurs en tas, pas de quai, pas d'eau, pas de navire) a été rendu par FLUX en « tables à 4 pieds »
(audits AUDIT_PILOTE_FLUX / AUDIT_FLUX_LOT1 / AUDIT_PORT_V2). Ici la géométrie dit tout, FLUX n'a plus qu'à la rendre réelle :
  - un QUAI en béton surélevé (mur vertical sur l'eau, couronnement, ligne jaune de sécurité, bollards en fonte, défenses en caoutchouc, rails de portique) ;
  - de l'EAU (bande de 12 m le long du quai, plan z = 0 comme le sol du jeu) avec ondulations ;
  - un NAVIRE porte-conteneurs amarré (coque évasée à étrave élancée, château blanc à la poupe, cheminée, conteneurs en pontée, aussières tendues vers les bollards) ;
  - DEUX PORTIQUES À CONTENEURS réels (4 jambes, entretoises en croix, poutres de portique, flèche en treillis, mât à haubans, local machines, cabine de manœuvre, chariot, câbles de levage,
    palonnier ; l'un porte un conteneur en cours de descente dans la cale) ;
  - un PARC de conteneurs rangés par blocs (couleurs sourdes, aucune inscription), des voies, un petit bâtiment d'exploitation.
Projection, soleil, étalonnage : ceux du jeu (blender_iso_commun / blender_bat_gen). Emprise : celle de 'aaa_spc_port_a' (dalle 2 x 2 cases, cx=2 cy=2).
Axes : le quai court le long de X (flanc gauche de l'image), l'eau est du côté −Y (devant), la terre du côté +Y.

    python3 blender_port_v3.py --ppc 792 --samples 96 --out /chemin/aaa_spc_port_a.png [--zone fx0,fy0,fx1,fy1] [--ppc 396 --samples 24 : essai]
Sans Blender installé : `pip install bpy` suffit (module bpy 5.x), CPU seulement.
"""
import math, os, sys, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
from blender_bat_lib import Bt
import blender_bat_gen as G

CASE_M = 16.0            # côté d'une case (m) : dalle 2 x 2 cases = 32 m de côté (demi-côté 16 m)
CASES = (2, 2)
HALF = CASE_M * CASES[0] / 2.0
HQ = 1.0                 # hauteur du quai au-dessus de l'eau (m)
YQ = -4.0                # bord du quai côté eau
SC = 0.8                 # échelle des conteneurs : 20' = 4,85 m (le navire doit tenir 3 rangées dans une dalle de 32 m)
CL, CL4, CW, CH = 6.06 * SC, 12.19 * SC, 2.44 * SC, 2.59 * SC
YS = -7.6                # axe du navire
DECK = 3.4               # franc-bord : hauteur du pont au-dessus de l'eau
CB = DECK + 0.25         # base des conteneurs de pontée
ZT = HQ + 11.4           # dessus des poutres de portique
BEAM = 7.2


# ------------------------------------------------------------------------------------------------------------------------------ matériaux
def materiaux():
    S, MM = C.mat_simple, C.mat_metal
    M = type('M', (), {})()
    M.dalle = C.mat_pavage('quai_dalles', (0.50, 0.50, 0.485), (0.445, 0.445, 0.435), (0.20, 0.20, 0.19), dalle=(5.0, 5.0), joint_taille=0.035, rugosite=0.88)
    M.mur = C.mat_pavage('quai_mur', (0.36, 0.36, 0.35), (0.31, 0.31, 0.30), (0.16, 0.16, 0.15), dalle=(5.0, 1.0), joint_taille=0.03, rugosite=0.92)
    M.couronne = C.mat_pavage('quai_couronnement', (0.60, 0.59, 0.56), (0.55, 0.54, 0.51), (0.30, 0.30, 0.28), dalle=(2.5, 0.6), joint_taille=0.025, rugosite=0.8)
    M.jaune = S('ligne_jaune', (0.72, 0.52, 0.05), 0.7, bevel=0)
    M.blanc_p = S('peinture_blanche', (0.62, 0.62, 0.60), 0.7, bevel=0)
    M.fonte = MM('fonte', (0.035, 0.035, 0.04), 0.5, bruit=0.2, bevel=0.01)
    M.caoutchouc = S('caoutchouc', (0.018, 0.018, 0.02), 0.85, bevel=0.015)
    M.rail = MM('rail_acier', (0.22, 0.22, 0.23), 0.45, bruit=0.25, bevel=0.006)
    M.socle_rail = S('socle_rail', (0.28, 0.28, 0.27), 0.9, bevel=0.005)
    M.algues = S('algues_mur', (0.06, 0.12, 0.05), 0.95, bevel=0)
    M.tache = S('tache_huile', (0.05, 0.05, 0.055), 0.35, bevel=0, alpha=0.45)
    # grue : bleu acier sourd + gris clair + orange sécurité
    M.grue = S('grue_bleu', (0.075, 0.17, 0.29), 0.5, bevel=0.012)
    M.grue_c = S('grue_bleu_clair', (0.12, 0.25, 0.40), 0.5, bevel=0.012)
    M.grue_g = S('grue_gris', (0.40, 0.42, 0.43), 0.55, bevel=0.01)
    M.grue_b = S('grue_blanc', (0.66, 0.67, 0.66), 0.5, bevel=0.01)
    M.cable = MM('cable_acier', (0.05, 0.05, 0.055), 0.4, bruit=0.1, bevel=0)
    M.orange = S('orange_securite', (0.52, 0.24, 0.05), 0.5, bevel=0.01)
    M.feu = S('feu_rouge', (0.6, 0.03, 0.02), 0.4, bevel=0, emission=((1.0, 0.1, 0.05), 0.6))
    M.verre = L.mat_verre_v('verre_sombre', (0.020, 0.028, 0.040))
    M.verre_c = L.mat_verre_v('verre_cabine', (0.05, 0.08, 0.10), 0.03)
    # navire
    M.coque = S('coque_marine', (0.055, 0.085, 0.14), 0.55, bevel=0.01)
    M.coque_h = S('coque_bande_rouge', (0.20, 0.035, 0.028), 0.6, bevel=0.01)
    M.pont = S('pont_vert', (0.10, 0.15, 0.12), 0.75, bevel=0.01)
    M.chateau = S('chateau_blanc', (0.62, 0.63, 0.61), 0.55, bevel=0.01)
    M.cheminee = S('cheminee_rouge', (0.32, 0.05, 0.035), 0.55, bevel=0.01)
    M.cheminee_n = S('cheminee_noir', (0.025, 0.025, 0.028), 0.6, bevel=0.01)
    M.garde = S('garde_corps_nav', (0.55, 0.56, 0.55), 0.5, bevel=0.005)
    M.amarre = S('aussiere', (0.20, 0.17, 0.11), 0.95, bevel=0)
    # eau, écume
    M.eau = mat_eau('eau'); M.ecume = mat_ecume('ecume')
    # conteneurs : palette sourde, pas de texte
    base = [(0.30, 0.065, 0.045), (0.04, 0.085, 0.19), (0.05, 0.15, 0.085), (0.26, 0.28, 0.29), (0.46, 0.31, 0.08), (0.52, 0.53, 0.50), (0.20, 0.10, 0.06), (0.045, 0.18, 0.18),
            (0.33, 0.12, 0.10), (0.12, 0.13, 0.16), (0.40, 0.34, 0.20), (0.07, 0.11, 0.07)]
    M.cont = []
    for i, c in enumerate(base):
        for k, f in enumerate((0.9, 1.1)):
            M.cont.append(S('cont_%d_%d' % (i, k), tuple(min(1.0, v * f) for v in c), 0.62, bevel=0.012))
    M.cont_porte = S('cont_barres', (0.28, 0.28, 0.28), 0.5, 0.6, bevel=0.006)
    M.cont_coin = S('cont_coins', (0.06, 0.06, 0.065), 0.6, 0.5, bevel=0.005)
    # bâtiment d'exploitation
    M.mur_b = L.mat_enduit('mur_expl', (0.66, 0.66, 0.63), (0.62, 0.62, 0.59), 0.85, 0.35)
    M.toit_b = S('toit_expl', (0.22, 0.23, 0.24), 0.85, bevel=0.01)
    M.menuis = MM('menuiserie', (0.05, 0.06, 0.07), 0.45, bruit=0.1, bevel=0.005)
    M.clim = S('clim_expl', (0.62, 0.64, 0.64), 0.5, bevel=0.01)
    return M


def mat_eau(nom):
    """Eau de port : bleu-vert sombre, variations lentes de teinte, rides fines (bump), reflets du ciel aux rayons brillants."""
    from blender_iso_commun import _n, _lk, _principled
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=0.10, Metallic=0.0)
    p.inputs['IOR'].default_value = 1.33
    tc = _n(nt, 'ShaderNodeTexCoord')
    n1 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, tc.outputs['Object'], n1.inputs['Vector']); n1.inputs['Scale'].default_value = 0.22; n1.inputs['Detail'].default_value = 3.0
    ramp = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, n1.outputs['Fac'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.025, 0.11, 0.135, 1)
    ramp.color_ramp.elements[1].position = 0.65; ramp.color_ramp.elements[1].color = (0.045, 0.17, 0.19, 1)
    _lk(nt, ramp.outputs['Color'], p.inputs['Base Color'])
    n2 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, tc.outputs['Object'], n2.inputs['Vector']); n2.inputs['Scale'].default_value = 1.1; n2.inputs['Detail'].default_value = 7.0; n2.inputs['Roughness'].default_value = 0.65
    n3 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, tc.outputs['Object'], n3.inputs['Vector']); n3.inputs['Scale'].default_value = 5.5; n3.inputs['Detail'].default_value = 4.0
    ad = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, n3.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.25; _lk(nt, n2.outputs['Fac'], ad.inputs[2])
    bmp = _n(nt, 'ShaderNodeBump'); _lk(nt, ad.outputs[0], bmp.inputs['Height']); bmp.inputs['Strength'].default_value = 0.55; bmp.inputs['Distance'].default_value = 0.35
    _lk(nt, bmp.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_ecume(nom):
    """Écume / bave d'eau claire : motif de bruit seuillé, translucide ailleurs."""
    from blender_iso_commun import _n, _lk, _principled
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=0.6)
    p.inputs['Base Color'].default_value = (0.55, 0.62, 0.62, 1.0)
    tc = _n(nt, 'ShaderNodeTexCoord')
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, tc.outputs['Object'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 6.0
    r = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, nz.outputs['Fac'], r.inputs['Fac']); r.color_ramp.elements[0].position = 0.50; r.color_ramp.elements[1].position = 0.62
    _lk(nt, r.outputs['Color'], p.inputs['Alpha']); _lk(nt, p.outputs[0], out.inputs[0]); return m


# ------------------------------------------------------------------------------------------------------------------------------ éléments
def conteneur(B, M, mat, x0, y0, z0, L_, along='x', rng=None, porte_visible=True, tiers=None):
    """Conteneur 20'/40' : caisse + nervures de la face longue visible (−Y si along='x', +X si along='y') + barres de porte sur le bout visible. Aucun texte."""
    def m(u, v):   # repère local -> monde ; u le long, v en travers
        return (x0 + u, y0 + v) if along == 'x' else (x0 + v, y0 + u)
    def box(m_, u0, u1, v0, v1, za, zb, sans=''):
        (xa, ya), (xb, yb) = m(u0, v0), m(u1, v1); B.cub(m_, min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), za, zb, sans)
    box(mat, 0, L_, 0, CW, z0, z0 + CH)
    vf = 0 if along == 'x' else CW; dv = -1 if along == 'x' else 1            # face longue visible et sa direction vers l'extérieur
    n = int((L_ - 0.5) / 0.21)
    for k in range(n):
        u = 0.25 + k * 0.21
        if along == 'x': box(mat, u, u + 0.105, -0.045, 0, z0 + 0.10, z0 + CH - 0.10)
        else: box(mat, u, u + 0.105, CW, CW + 0.045, z0 + 0.10, z0 + CH - 0.10)
    # bout visible : u = L_ si along x (face +X), u = 0 si along y (face −Y)
    ue = L_ if along == 'x' else 0.0; du = 1 if along == 'x' else -1
    if porte_visible:
        for v in (0.12, 0.45 * CW, 0.55 * CW, CW - 0.12):
            (xa, ya), (xb, yb) = m(ue, v - 0.025), m(ue + du * 0.05, v + 0.025)
            B.cub(M.cont_porte, min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), z0 + 0.12, z0 + CH - 0.12)
    # coins de calage (4 en haut visibles)
    for u in (-0.02, L_ - 0.18):
        box(M.cont_coin, u, u + 0.20, -0.02, 0.20, z0 + CH - 0.12, z0 + CH + 0.03)


def empile(B, M, rng, x0, y0, L_, nt, base_z, along='x', couleur=None, teinte_unie=0.6):
    """Pile de nt conteneurs ; la plupart d'une même teinte, quelques-uns différents (un parc réel : lots par armateur)."""
    c0 = couleur if couleur is not None else rng.randrange(len(M.cont))
    for t in range(nt):
        c = c0 if rng.random() < teinte_unie else (c0 + rng.choice((1, 2, 3, 5, 7))) % len(M.cont)
        conteneur(B, M, M.cont[c], x0, y0, base_z + t * CH, L_, along, rng, porte_visible=True)


def bollard(B, M, x, y, z):
    B.lathe(M.fonte, x, y, [(0.28, z), (0.24, z + 0.04), (0.19, z + 0.12), (0.17, z + 0.38), (0.30, z + 0.50), (0.31, z + 0.60), (0.12, z + 0.62)], 14)
    B.lathe(M.fonte, x, y, [(0.01, z + 0.62), (0.12, z + 0.62)], 14, closed=False)


def defense(B, M, x, z0=-0.2, h=1.2):
    """Défense de quai en caoutchouc : bloc cylindrique sur platines."""
    B.cub(M.fonte, x - 0.34, x + 0.34, YQ - 0.04, YQ, z0 + h - 0.1, z0 + h + 0.12); B.cub(M.fonte, x - 0.34, x + 0.34, YQ - 0.04, YQ, z0, z0 + 0.12)
    B.frustum(M.caoutchouc, x, YQ - 0.30, z0 + 0.12, z0 + h - 0.05, 0.30, 0.30, 14, 1.0, 1.0, True, True)
    B.cub(M.caoutchouc, x - 0.27, x + 0.27, YQ - 0.1, YQ - 0.02, z0 + 0.12, z0 + h - 0.05)


def treillis_y(B, mat, x, y0, y1, zb, zh, e_ch, e_m, n):
    """Poutre en treillis plane (plan x = cte) le long de Y : membrures haute et basse, montants, diagonales alternées."""
    B.barre(mat, (x, y0, zb), (x, y1, zb), e_ch); B.barre(mat, (x, y0, zb + zh), (x, y1, zb + zh), e_ch)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n; B.barre(mat, (x, y, zb), (x, y, zb + zh), e_m)
        if k < n:
            ya, yb = y, y0 + (y1 - y0) * (k + 1) / n
            if k % 2 == 0: B.barre(mat, (x, ya, zb), (x, yb, zb + zh), e_m * 0.9)
            else: B.barre(mat, (x, ya, zb + zh), (x, yb, zb), e_m * 0.9)


def portique(B, M, xc, y_chariot, charge=None, rng=None):
    """Portique à conteneurs (pont roulant de quai). Jambes sur deux rails (côté eau y = −2, côté terre y = +3), poutres de portique, flèche en treillis qui déborde sur le navire,
    mât en A à haubans, local machines côté terre, chariot, cabine suspendue, câbles de levage et palonnier ; charge = hauteur du bas du conteneur suspendu (ou None)."""
    yw, yl = -2.0, 3.0; hx = 2.1; zt = ZT; lg, ep = 0.85, 0.75        # zt : dessus des poutres de portique
    # rails, socles
    for y in (yw, yl):
        B.cub(M.socle_rail, xc - 3.6, xc + 3.6, y - 0.55, y + 0.55, HQ, HQ + 0.04); B.cub(M.rail, xc - 3.6, xc + 3.6, y - 0.13, y + 0.13, HQ + 0.04, HQ + 0.20)
    # jambes + bogies + semelles + entretoises en croix
    for y in (yw, yl):
        for sx in (-1, 1):
            x = xc + sx * hx
            B.cub(M.grue_g, x - 0.75, x + 0.75, y - 0.38, y + 0.38, HQ + 0.20, HQ + 0.62)            # bogie
            B.cub(M.grue, x - lg / 2, x + lg / 2, y - ep / 2, y + ep / 2, HQ + 0.62, zt - 0.4)                # jambe
            B.cub(M.grue_g, x - lg / 2 - 0.06, x + lg / 2 + 0.06, y - ep / 2 - 0.06, y + ep / 2 + 0.06, HQ + 0.62, HQ + 0.82)
        B.cub(M.grue, xc - hx, xc + hx, y - 0.3, y + 0.3, HQ + 0.62, HQ + 1.15, sans='')           # longeron bas
        B.barre(M.grue_c, (xc - hx, y, HQ + 1.15), (xc + hx, y, zt - 1.0), 0.24); B.barre(M.grue_c, (xc + hx, y, HQ + 1.15), (xc - hx, y, zt - 1.0), 0.24)
        B.cub(M.grue, xc - hx, xc + hx, y - 0.32, y + 0.32, zt - 1.0, zt - 0.05)                       # traverse haute
        B.cub(M.grue, xc - hx, xc + hx, y - 0.28, y + 0.28, HQ + 4.7, HQ + 5.1)                        # entretoise médiane
    # poutres de portique (de la jambe côté eau à la jambe côté terre) + poutres supérieures
    for sx in (-1, 1):
        x = xc + sx * hx
        B.cub(M.grue, x - 0.45, x + 0.45, yw - 0.4, yl + 0.4, zt - 1.0, zt)
    # flèche en treillis (deux poutres jumelles), débordant sur le navire côté eau et en arrière côté terre
    xa, xb = xc - 0.95, xc + 0.95; zb, zh = zt, 1.6; yt, yr = -11.6, 8.8
    for x in (xa, xb): treillis_y(B, M.grue_c, x, yt, yr, zb, zh, 0.30, 0.17, 18)
    for k in range(0, 19, 3):                                                                           # entretoises transversales haut et bas
        y = yt + (yr - yt) * k / 18
        B.barre(M.grue_c, (xa, y, zb), (xb, y, zb), 0.2); B.barre(M.grue_c, (xa, y, zb + zh), (xb, y, zb + zh), 0.2)
    B.cub(M.grue, xc - 1.35, xc + 1.35, yt - 0.35, yt + 0.2, zb - 0.1, zb + zh + 0.1)                   # bout de flèche
    B.cub(M.feu, xc - 0.15, xc + 0.15, yt - 0.15, yt + 0.08, zb + zh + 0.1, zb + zh + 0.42)
    B.cub(M.orange, xc - 1.38, xc + 1.38, yt - 0.37, yt - 0.30, zb - 0.1, zb + zh + 0.1)
    # mât en A et haubans
    ya_ = -0.6; za = zb + zh + 4.4
    for sx in (-1, 1):
        B.barre(M.grue, (xc + sx * 1.2, ya_ - 0.8, zb + zh), (xc + sx * 0.2, ya_, za), 0.36); B.barre(M.grue, (xc + sx * 1.2, ya_ + 0.8, zb + zh), (xc + sx * 0.2, ya_, za), 0.36)
    B.cub(M.grue, xc - 0.45, xc + 0.45, ya_ - 0.35, ya_ + 0.35, za - 0.4, za + 0.15)
    for sx in (-1, 1):
        B.barre(M.cable, (xc + sx * 0.2, ya_ - 0.2, za - 0.1), (xc + sx * 0.95, yt + 0.2, zb + zh), 0.15)
        B.barre(M.cable, (xc + sx * 0.2, ya_ + 0.2, za - 0.1), (xc + sx * 0.95, yr - 0.1, zb + zh), 0.15)
    # local machines + contrepoids côté terre
    B.cub(M.grue_b, xc - 1.9, xc + 1.9, 3.6, 7.6, zb + zh, zb + zh + 1.9); B.cub(M.grue_g, xc - 2.0, xc + 2.0, 3.5, 7.7, zb + zh + 1.9, zb + zh + 2.05)
    B.cub(M.verre, xc - 1.5, xc + 1.5, 3.55, 3.58, zb + zh + 0.7, zb + zh + 1.45)
    B.cub(M.grue_g, xc - 1.2, xc + 1.2, 7.7, 8.5, zb + zh, zb + zh + 1.3)
    for i in range(3): B.cub(M.grue_g, xc - 0.9 + i * 0.7, xc - 0.55 + i * 0.7, 4.2, 6.6, zb + zh + 2.05, zb + zh + 2.3)
    # chariot, cabine suspendue, câbles, palonnier
    yc = y_chariot
    B.cub(M.grue_g, xc - 1.45, xc + 1.45, yc - 1.15, yc + 1.15, zb - 1.0, zb - 0.05)
    B.cub(M.grue, xc - 1.2, xc + 1.2, yc - 0.9, yc + 0.9, zb - 0.1, zb + 0.05)
    cx0 = xc + 1.55
    B.cub(M.grue_g, xc + 1.3, cx0 + 0.1, yc - 0.15, yc + 0.15, zb - 1.15, zb - 0.9)
    B.cub(M.grue_b, cx0, cx0 + 1.5, yc - 0.95, yc + 0.95, zb - 2.7, zb - 1.0)                           # cabine
    B.cub(M.verre_c, cx0 + 0.02, cx0 + 1.52, yc - 0.92, yc - 0.86, zb - 2.45, zb - 1.3)                  # vitre -Y
    B.cub(M.verre_c, cx0 + 1.47, cx0 + 1.53, yc - 0.85, yc + 0.85, zb - 2.45, zb - 1.3)                  # vitre +X
    B.cub(M.grue_g, cx0 - 0.05, cx0 + 1.55, yc - 1.0, yc + 1.0, zb - 1.05, zb - 0.95)
    zs = (charge + CH + 0.30) if charge is not None else zb - 3.6                                       # dessus du palonnier
    sp_l, sp_w = CL - 0.4, CW - 0.3
    B.cub(M.grue_g, xc - sp_l / 2, xc + sp_l / 2, yc - sp_w / 2, yc + sp_w / 2, zs - 0.3, zs)
    B.cub(M.grue, xc - 0.6, xc + 0.6, yc - 0.45, yc + 0.45, zs, zs + 0.45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.barre(M.cable, (xc + sx * 1.15, yc + sy * 0.85, zb - 1.0), (xc + sx * 0.55, yc + sy * 0.35, zs + 0.45), 0.075)
    if charge is not None:
        conteneur(B, M, M.cont[(int(xc * 3) + 4) % len(M.cont)], xc - CL / 2, yc - CW / 2, charge, CL, 'x', rng)
    # échelle et passerelle sur la jambe côté terre
    x = xc - hx - lg / 2 - 0.12
    B.cub(M.grue_g, x - 0.04, x + 0.04, yl - 0.2, yl + 0.2, HQ + 0.8, zt - 1.4)
    for k in range(int((zt - 1.4 - HQ - 1.0) / 0.45)): B.barre(M.grue_g, (x - 0.02, yl - 0.18, HQ + 1.0 + k * 0.45), (x - 0.02, yl + 0.18, HQ + 1.0 + k * 0.45), 0.05)


# ------------------------------------------------------------------------------------------------------------------------------ navire
def anneau(x, p, rake=0.0):
    return [(x + rake * ((z - p['zk']) / (p['zd'] - p['zk'])), y, z) for (y, z) in p['pts']]


def section(hb, hbd, zd, zk, yc=YS):
    """Section transversale (y, z) : pont bâbord, flanc (0,55 m au-dessus de l'eau : fin de la peinture sombre), ligne de flottaison, bouchain, quille, puis le côté tribord."""
    return dict(zk=zk, zd=zd, pts=[(yc - hbd, zd), (yc - hb, 0.55), (yc - hb * 0.995, 0.0), (yc - hb * 0.86, -0.9), (yc - hb * 0.45, zk), (yc + hb * 0.45, zk), (yc + hb * 0.86, -0.9), (yc + hb * 0.995, 0.0),
                                  (yc + hb, 0.55), (yc + hbd, zd)])


def loft_out(B, mats, rings):
    """Anneaux (listes de points 3D) reliés par des quadrilatères orientés vers l'extérieur ; mats[i] = matériau de l'arête i de l'anneau."""
    n = len(rings[0])
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]; c = V((0, 0, 0))
        for p in a + b: c += V(p)
        c /= (2 * n)
        for i in range(n):
            j = (i + 1) % n; pts = [a[i], a[j], b[j], b[i]]; mid = sum((V(p) for p in pts), V((0, 0, 0))) / 4
            B.qo(mats[i], pts, mid - c)


def navire(B, M, rng):
    """Porte-conteneurs de type feeder, amarré bord à quai : coque évasée à étrave élancée, château blanc à la poupe, cheminée, pavois, aussières."""
    D = DECK
    st = [(-12.6, 3.15, 3.35, D, -1.0, 0.0), (-11.8, 3.5, 3.6, D, -1.6, 0.0), (-8.0, 3.6, 3.7, D, -2.3, 0.0), (0.0, 3.6, 3.7, D, -2.3, 0.0), (5.5, 3.5, 3.65, D, -2.3, 0.0),
          (7.6, 3.2, 3.55, D + 0.1, -2.0, 0.2), (9.0, 2.45, 3.1, D + 0.4, -1.2, 0.7), (10.0, 1.4, 2.2, D + 0.7, 0.2, 1.4), (10.6, 0.12, 0.2, D + 0.9, 1.6, 2.3)]
    rings = []
    for (x, hb, hbd, zd, zk, rake) in st:
        p = section(hb, hbd, zd, zk); rings.append([(x + rake * ((z - zk) / (zd - zk)), y, z) for (y, z) in p['pts']])
    loft_out(B, [M.coque, M.coque_h, M.coque_h, M.coque_h, M.coque_h, M.coque_h, M.coque_h, M.coque, M.coque, M.pont], rings)
    B.qo(M.coque, rings[0], (-1, 0, 0))                                                    # tableau arrière
    for sgn in (-1, 1):                                                                    # pavois le long des deux bords
        for (xa, xb, hb) in ((-11.7, -7.6, 3.62), (-7.6, 7.5, 3.66), (7.5, 9.3, 3.25)):
            B.cub(M.garde, xa, xb, YS + sgn * hb - 0.05, YS + sgn * hb + 0.05, D, D + 0.5)
    B.barre(M.garde, (9.3, YS - 3.1, D + 0.45), (10.2, YS - 1.4, D + 1.0), 0.06); B.barre(M.garde, (9.3, YS + 3.1, D + 0.45), (10.2, YS + 1.4, D + 1.0), 0.06)
    B.cub(M.chateau, 9.2, 9.95, YS - 0.7, YS + 0.7, D + 0.45, D + 0.85); B.cyl(M.grue_g, 9.5, YS, D + 0.85, D + 1.15, 0.3, 12)     # treuil d'étrave
    # château blanc : 3 niveaux, vitrages en bandeau, aileron de passerelle, cheminée, mât
    cx0, cx1, hw = -11.6, -8.5, 2.9
    B.cub(M.chateau, cx0, cx1, YS - hw, YS + hw, D, D + 2.4); B.cub(M.chateau, cx0 + 0.3, cx1 - 0.3, YS - hw + 0.5, YS + hw - 0.5, D + 2.4, D + 4.05)
    B.cub(M.chateau, cx0 + 0.5, cx1 - 0.5, YS - hw + 0.9, YS + hw - 0.9, D + 4.05, D + 5.35)
    B.cub(M.verre, cx0 + 0.35, cx1 - 0.35, YS - hw - 0.03, YS - hw, D + 0.55, D + 1.75); B.cub(M.verre, cx0 + 0.6, cx1 - 0.6, YS - hw + 0.47, YS - hw + 0.5, D + 2.7, D + 3.6)
    B.cub(M.verre, cx0 + 0.8, cx1 - 0.8, YS - hw + 0.87, YS - hw + 0.9, D + 4.25, D + 5.05)
    B.cub(M.verre, cx1, cx1 + 0.03, YS - hw + 0.4, YS + hw - 0.4, D + 0.65, D + 1.65); B.cub(M.verre, cx1 - 0.3, cx1 - 0.27, YS - hw + 0.9, YS + hw - 0.9, D + 2.7, D + 3.6)
    B.cub(M.verre, cx1 - 0.5, cx1 - 0.47, YS - hw + 1.2, YS + hw - 1.2, D + 4.25, D + 5.05)
    B.cub(M.chateau, cx0 + 0.2, cx1 - 0.2, YS - hw - 0.8, YS + hw + 0.8, D + 4.95, D + 5.23)       # aileron de passerelle
    B.cub(M.chateau, cx0 + 0.7, cx1 - 0.7, YS - 2.3, YS + 2.3, D + 5.35, D + 5.85)                  # timonerie
    B.cub(M.verre, cx0 + 0.9, cx1 - 0.9, YS - 2.33, YS - 2.3, D + 5.4, D + 5.75); B.cub(M.verre, cx1 - 0.7, cx1 - 0.67, YS - 2.0, YS + 2.0, D + 5.4, D + 5.75)
    B.cub(M.chateau, cx0 + 0.6, cx1 - 0.6, YS - 2.4, YS + 2.4, D + 5.85, D + 5.95)
    B.cyl(M.cheminee, cx0 + 0.85, YS + 0.9, D + 4.05, D + 7.4, 0.75, 16, 1.2, 1.0); B.cyl(M.cheminee_n, cx0 + 0.85, YS + 0.9, D + 7.4, D + 7.85, 0.78, 16, 1.2, 1.0)
    B.barre(M.garde, (cx1 - 1.2, YS - 0.5, D + 5.95), (cx1 - 1.2, YS - 0.5, D + 8.3), 0.09); B.barre(M.garde, (cx1 - 1.2, YS - 1.2, D + 7.5), (cx1 - 1.2, YS + 0.2, D + 7.5), 0.07)
    B.cub(M.pont, -7.6, 7.2, YS - 3.1, YS + 3.1, D, D + 0.25)                                        # écoutilles


def cargaison_navire(B, M, rng):
    """Trois baies de trois rangées ; 1 ou 2 niveaux ; la pile centrale de la baie du milieu est basse : le portique A y descend un conteneur."""
    for bi, xb in enumerate((-7.45, -2.30, 2.85)):
        for ri in range(3):
            nt = rng.choice((2, 2, 2, 1))
            if bi == 1 and ri == 1: nt = 1
            empile(B, M, rng, xb, YS - 3.05 + ri * (CW + 0.12), CL, nt, CB, 'x', teinte_unie=0.7)


def aussieres(B, M, bollards):
    """Aussières tendues entre les chaumards du navire et les bollards du quai."""
    pts = [((9.4, YS + 3.15, DECK + 0.55), bollards[-1]), ((9.4, YS + 3.15, DECK + 0.55), bollards[-2]), ((-11.0, YS + 3.45, DECK + 0.55), bollards[0]), ((-7.6, YS + 3.62, DECK + 0.5), bollards[1])]
    for (a, b) in pts:
        B.barre(M.amarre, a, (b[0], b[1], b[2] + 0.45), 0.075)


# ------------------------------------------------------------------------------------------------------------------------------ scène
def construire(B, M, rng):
    # ----- sol : eau (plan z = 0), quai surélevé de HQ
    N = 24
    for i in range(N):
        for j in range(8):
            x0, x1 = -HALF + 2 * HALF * i / N, -HALF + 2 * HALF * (i + 1) / N; y0, y1 = -HALF + (YQ + HALF) * j / 8, -HALF + (YQ + HALF) * (j + 1) / 8
            B.qo(M.eau, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], (0, 0, 1))
    B.qo(M.dalle, [(-HALF, YQ, HQ), (HALF, YQ, HQ), (HALF, HALF, HQ), (-HALF, HALF, HQ)], (0, 0, 1))
    B.qo(M.mur, [(-HALF, YQ, 0), (HALF, YQ, 0), (HALF, YQ, HQ), (-HALF, YQ, HQ)], (0, -1, 0))
    B.qo(M.mur, [(HALF, YQ, 0), (HALF, HALF, 0), (HALF, HALF, HQ), (HALF, YQ, HQ)], (1, 0, 0))
    B.qo(M.algues, [(-HALF, YQ - 0.004, 0.0), (HALF, YQ - 0.004, 0.0), (HALF, YQ - 0.004, 0.28), (-HALF, YQ - 0.004, 0.28)], (0, -1, 0))
    # couronnement, ligne jaune
    B.cub(M.couronne, -HALF, HALF, YQ, YQ + 0.55, HQ, HQ + 0.16, sans='zY')
    B.qo(M.jaune, [(-HALF, YQ + 0.9, HQ + 0.006), (HALF, YQ + 0.9, HQ + 0.006), (HALF, YQ + 1.22, HQ + 0.006), (-HALF, YQ + 1.22, HQ + 0.006)], (0, 0, 1))
    # voie de circulation : tirets blancs, taches d'huile
    for k in range(-8, 8):
        B.qo(M.blanc_p, [(k * 2.0, 0.40, HQ + 0.006), (k * 2.0 + 1.0, 0.40, HQ + 0.006), (k * 2.0 + 1.0, 0.56, HQ + 0.006), (k * 2.0, 0.56, HQ + 0.006)], (0, 0, 1))
    for (tx, ty, a, b) in ((-9.5, 1.4, 0.9, 0.5), (3.8, -0.6, 0.7, 0.4), (12.0, 0.9, 1.0, 0.6), (-1.2, 4.2, 0.6, 0.35), (7.4, -3.0, 0.5, 0.3)):
        pts = [(tx + a * math.cos(t) * (1 + 0.25 * math.sin(3 * t)), ty + b * math.sin(t) * (1 + 0.25 * math.cos(2 * t)), HQ + 0.008) for t in [2 * math.pi * k / 14 for k in range(14)]]
        B.qo(M.tache, pts, (0, 0, 1))
    # bollards, défenses
    bol = []
    for x in (-14.2, -9.0, -3.0, 3.0, 9.0, 12.5, 14.8):
        bollard(B, M, x, YQ + 0.92 + 0.0, HQ + 0.16); bol.append((x, YQ + 0.92, HQ + 0.16))
    bol_nav = [b for b in bol if b[0] in (-14.2, -9.0, 12.5, 14.8)]
    for x in (-14.4, -10.4, 12.6, 14.9, -5.0, 0.0, 5.0): defense(B, M, x)
    # mât d'éclairage : poteau gris fin, tête plate à deux projecteurs (rien d'autre)
    B.barre(M.grue_g, (13.6, -2.2, HQ), (13.6, -2.2, HQ + 7.6), 0.16); B.cub(M.grue_g, 13.2, 14.0, -2.5, -1.9, HQ + 7.6, HQ + 7.8)
    B.cub(M.blanc_p, 13.25, 13.55, -2.6, -2.5, HQ + 7.45, HQ + 7.62); B.cub(M.blanc_p, 13.65, 13.95, -2.6, -2.5, HQ + 7.45, HQ + 7.62)
    # ----- navire + cargaison + aussières
    navire(B, M, rng); cargaison_navire(B, M, rng)
    aussieres(B, M, [bol[0], bol[1], bol[5], bol[6]])
    # écume le long de la coque et du mur
    pts = [(-13.4, YS - 3.9, 0.012), (-12.6, YS - 4.3, 0.012), (-8.0, YS - 4.4, 0.012), (4.0, YS - 4.4, 0.012), (8.2, YS - 4.0, 0.012), (10.4, YS - 2.6, 0.012), (11.8, YS, 0.012), (10.4, YS + 2.6, 0.012),
           (8.2, YS + 4.0, 0.012), (4.0, YS + 4.4, 0.012), (-8.0, YS + 4.4, 0.012), (-12.6, YS + 4.3, 0.012), (-13.4, YS + 3.9, 0.012), (-13.9, YS, 0.012)]
    B.qo(M.ecume, [(x, min(y, YQ - 0.05), z) for (x, y, z) in pts], (0, 0, 1))
    # ----- portiques
    portique(B, M, 0.1, YS + 0.0, charge=CB + CH + 0.25, rng=rng)
    portique(B, M, 9.0, -0.5, charge=None, rng=rng)
    # ----- parc de conteneurs derrière les voies
    rows = [7.0, 9.55, 12.1, 14.65]
    plan = [(-15.4, CL4), (-15.4 + CL4 + 0.3, CL), (-15.4 + CL4 + CL + 0.6, CL)]
    hmax = [(1, 3), (2, 4), (3, 4), (2, 4)]
    for ri, y in enumerate(rows):
        for (x, L_) in plan:
            nt = rng.randint(*hmax[ri]); empile(B, M, rng, x, y - CW / 2, L_, nt, HQ, 'x', teinte_unie=0.75)
    # ----- bâtiment d'exploitation (coin arrière droit)
    bx0, bx1, by0, by1, bh = 10.6, 15.5, 6.4, 15.0, 4.3
    B.cub(M.mur_b, bx0, bx1, by0, by1, HQ, HQ + bh); B.cub(M.toit_b, bx0 - 0.15, bx1 + 0.15, by0 - 0.15, by1 + 0.15, HQ + bh, HQ + bh + 0.25)
    for k in range(5):      # fenêtres face +X
        ya = by0 + 0.9 + k * 1.65
        for (za, zb_) in ((HQ + 0.9, HQ + 2.0), (HQ + 2.55, HQ + 3.65)):
            B.cub(M.menuis, bx1, bx1 + 0.05, ya - 0.08, ya + 1.28, za - 0.08, zb_ + 0.08); B.cub(M.verre, bx1 + 0.03, bx1 + 0.07, ya, ya + 1.12, za, zb_)
    for k in range(2):      # fenêtres face −Y
        xa = bx0 + 0.7 + k * 2.2
        for (za, zb_) in ((HQ + 0.9, HQ + 2.0), (HQ + 2.55, HQ + 3.65)):
            B.cub(M.menuis, xa - 0.08, xa + 1.5, by0 - 0.05, by0, za - 0.08, zb_ + 0.08); B.cub(M.verre, xa, xa + 1.34, by0 - 0.07, by0 - 0.03, za, zb_)
    B.cub(M.clim, bx0 + 1.0, bx0 + 2.2, by0 + 1.6, by0 + 2.6, HQ + bh + 0.25, HQ + bh + 0.95); B.cub(M.clim, bx0 + 2.6, bx0 + 3.6, by0 + 1.7, by0 + 2.5, HQ + bh + 0.25, HQ + bh + 0.8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ppc', type=int, default=792); ap.add_argument('--samples', type=int, default=96); ap.add_argument('--out', default='/dev/shm/port_v3.png'); ap.add_argument('--zone', default='')
    ap.add_argument('--seed', type=int, default=3); ap.add_argument('--sans-post', action='store_true'); ap.add_argument('--soleil', type=float, default=5.0); ap.add_argument('--ciel', type=float, default=0.03)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    zone = tuple(float(v) for v in a.zone.split(',')) if a.zone else None
    # passe 0 : géométrie seule pour mesurer le point le plus haut À L'ÉCRAN (cadrage serré : pas de bandeau vide au-dessus du sprite)
    M = materiaux(); B0 = Bt('mesure'); construire(B0, M, random.Random(a.seed))
    cam0 = C.camera_case(CASE_M, CASES, a.ppc, 10.0, marge_px=int(24 * a.ppc / 396)); up = cam0['up']; ppm = cam0['px_par_m']
    haut_ecran = max(sum(p[i] * up[i] for i in range(3)) for sl in B0.g.values() for p in sl['v']) * ppm            # px au-dessus du centre de dalle
    demi_haut = cam0['res'][0] / 2.0 * 0 + (CASES[0] + CASES[1]) / 2.0 * a.ppc / 2.0 * 0.5
    hm = max(1.0, (haut_ecran - demi_haut) / (G.C.GAB.PX_PAR_M_V_JEU * a.ppc / 132.0)) + 0.1
    print('sommet', round(G.hauteur_max(B0), 2), 'm ; cadrage hm', round(hm, 2))
    cam = C.camera_case(CASE_M, CASES, a.ppc, hm, marge_px=int(24 * a.ppc / 396))
    sc, co = L.preparer(cam, a.samples, a.soleil, a.ciel)
    ok, mes = C.verifier_camera(sc, co, cam, CASE_M, CASES, a.ppc)
    if not ok: raise RuntimeError('CAMERA ECHEC %s' % (mes,))
    M = materiaux(); B = Bt('port_v3'); construire(B, M, random.Random(a.seed))
    B.finish(sc.collection, recalc=False)
    C.rendre(sc, a.out, zone)
    if not zone and not a.sans_post: G.post(a.out)
    print('RENDU', a.out, cam['res'])


if __name__ == '__main__':
    main()
