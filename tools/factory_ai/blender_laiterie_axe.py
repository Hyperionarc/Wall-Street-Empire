#!/usr/bin/env python3
"""Laiterie « dans l'axe » : rendu BLENDER direct (ext v8 1024x640 ; int v9 1440x720) à la projection EXACTE du jeu (Cam de gabarit_iso, vérifiée par world_to_camera_view),
à partir du plan unique `scenes_laiterie_axe.py` (mêmes murs, mêmes portes, même emprise, une seule échelle).
    nice -n 10 python3 blender_laiterie_axe.py ext|int [--samples 24] [--pct 100] [--zone x0,y0,x1,y1] [--out chemin.png] [--nohumains]
Cycles CPU 2 threads + débruitage OIDN, un seul rendu à la fois.   Repère Blender (X, Y, Z) = (u, -v, z)."""
import math, os, sys, random, argparse, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import blender_laiterie_lib as L
from blender_laiterie_lib import *
import scenes_laiterie_axe as SA
import blender_humains as BH
import numpy as np
import blender_laiterie_foin as FO

S = SA.STAB; IN = SA.IN
EG, FA = S['egout'], S['faite']
UM = (S['u0'] + S['u1']) / 2


# ----------------------------------------------------------------------------------------------------------------------------------- briques
def roof_z(u):
    return EG + (FA - EG) * (1 - abs(u - UM) / (UM - S['u0']))


def toit_deux_pans(B, mat, u0, u1, v0, v1, ze, zf, sur=0.5, ep=0.22, axe='v', cap=None):
    """Toit à 2 pans (dalle d'épaisseur ep) ; axe = direction du faîtage ; débord `sur` ; mat_cap = faîtière."""
    if axe == 'v':
        um = (u0 + u1) / 2
        for (ua, ub, sg) in ((u0, um, -1), (u1, um, 1)):
            pente = (zf - ze) / (um - u0); uo = ua + sg * sur; zo = ze - sur * pente
            B.extrude(mat, [(uo, zo), (um, zf), (um, zf + ep), (uo, zo + ep)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v0 - sur, v1 + sur)
        if cap: B.box(cap, um - 0.35, um + 0.35, -(v1 + sur), -(v0 - sur), zf + ep - 0.02, zf + ep + 0.14)
    else:
        vm = (v0 + v1) / 2
        for (va, sg) in ((v0, -1), (v1, 1)):
            pente = (zf - ze) / (vm - v0); vo = va + sg * sur; zo = ze - sur * pente
            B.extrude(mat, [(-vo, zo), (-vm, zf), (-vm, zf + ep), (-vo, zo + ep)], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), u0 - sur, u1 + sur)
        if cap: B.box(cap, u0 - sur, u1 + sur, -(vm + 0.35), -(vm - 0.35), zf + ep - 0.02, zf + ep + 0.14)


def pignon(B, mat, u0, u1, v, ze, zf, ep=0.3):
    um = (u0 + u1) / 2
    B.extrude(mat, [(u0, ze - 0.01), (u1, ze - 0.01), (um, zf)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v, v + ep)      # triangle seul : le mur plein est fait de boîtes


def mur_ouvert(B, mat, axe, c0, c1, p0, p1, h, ouvertures, lin=None):
    """Mur plein d'épaisseur (p0..p1) le long de `axe` ('v' : mur à u constant ; 'u' : mur à v constant) entre c0 et c1, hauteur h, percé d'ouvertures [(a, b, h_porte)] ; linteaux au-dessus."""
    ouv = sorted(ouvertures); cur = c0
    def seg(a, b, z0, z1):
        if b - a < 1e-4: return
        if axe == 'v': box_uv(B, mat, p0, a, p1, b, z0, z1 - (0.004 if abs(z1 - h) < 1e-9 else 0.0))      # 4 mm plus bas : au coin, les deux dessus de mur ne sont plus coplanaires (losange noir)
        else: box_uv(B, mat, a, p0, b, p1, z0, z1)
    for (a, b, hp) in ouv:
        seg(cur, a, 0, h); seg(a, b, hp, h); cur = b
    seg(cur, c1, 0, h)


OUV_LOG = []
PORTES_NORD_FERMEES = os.environ.get('WSE_PORTES_NORD', 'ferme') == 'ferme'
COUPE = False        # True pour la vue intérieure (murs est / sud en coupe : vitres translucides)


def cadre_porte(B, mat, axe, p, a, b, hp, ep=0.12, sail=0.06):
    """Cadre (montants + traverse) d'une porte, en saillie de `sail` de chaque côté du mur à `p`."""
    OUV_LOG.append(('porte', axe, round(p, 2), round(a, 2), round(b, 2), round(hp, 2)))
    if axe == 'v':
        box_uv(B, mat, p - sail, a - ep, p + sail, a, 0, hp + ep); box_uv(B, mat, p - sail, b, p + sail, b + ep, 0, hp + ep); box_uv(B, mat, p - sail, a - ep, p + sail, b + ep, hp, hp + ep)
    else:
        box_uv(B, mat, a - ep, p - sail, a, p + sail, 0, hp + ep); box_uv(B, mat, b, p - sail, b + ep, p + sail, 0, hp + ep); box_uv(B, mat, a - ep, p - sail, b + ep, p + sail, hp, hp + ep)


def fenetre(B, M, axe, p, a, b, z0, z1, sail=0.05, coupe=False):
    """Fenêtre : cadre vert + vitre sombre (rien ne traverse le mur, simple saillie)."""
    OUV_LOG.append(('fenetre', axe, round(p, 2), round(a, 2), round(b, 2), round(z0, 2), round(z1, 2)))
    if coupe and 'verre_fant' in M:                                                      # vue en coupe : cadre en 4 barres + vitre translucide (on voit l'intérieur à travers)
        e = 0.07; g = M['verre_fant']
        if axe == 'v':
            for (a0, a1, c0, c1) in ((a - e, b + e, z0 - e, z0), (a - e, b + e, z1, z1 + e)): box_uv(B, M['vert'], p - 0.02, a0, p + sail, a1, c0, c1)
            for (a0, a1) in ((a - e, a), (b, b + e)): box_uv(B, M['vert'], p - 0.02, a0, p + sail, a1, z0 - e, z1 + e)
            box_uv(B, g, p + 0.02, a, p + 0.04, b, z0, z1)
            for k in range(1, 3): box_uv(B, M['vert'], p + 0.0, a + (b - a) * k / 3 - 0.02, p + sail, a + (b - a) * k / 3 + 0.02, z0, z1)
        else:
            for (a0, a1, c0, c1) in ((a - e, b + e, z0 - e, z0), (a - e, b + e, z1, z1 + e)): box_uv(B, M['vert'], a0, p - 0.02, a1, p + sail, c0, c1)
            for (a0, a1) in ((a - e, a), (b, b + e)): box_uv(B, M['vert'], a0, p - 0.02, a1, p + sail, z0 - e, z1 + e)
            box_uv(B, g, a, p + 0.02, b, p + 0.04, z0, z1)
        return
    if axe == 'v':
        box_uv(B, M['vert'], p - 0.02, a - 0.06, p + sail, b + 0.06, z0 - 0.06, z1 + 0.06); box_uv(B, M['verre'], p + sail - 0.01, a, p + sail + 0.02, b, z0, z1)
        for k in range(1, 3): box_uv(B, M['vert'], p + sail - 0.01, a + (b - a) * k / 3 - 0.02, p + sail + 0.03, a + (b - a) * k / 3 + 0.02, z0, z1)
    else:
        box_uv(B, M['vert'], a - 0.06, p - 0.02, b + 0.06, p + sail, z0 - 0.06, z1 + 0.06); box_uv(B, M['verre'], a, p + sail - 0.01, b, p + sail + 0.02, z0, z1)


def seuil(B, M, axe, p, a, b, sg=1):
    """Seuil béton (0,10 m) dans l'épaisseur du mur + rampe douce de 1,2 m vers l'EXTÉRIEUR (sg = +1 : l'extérieur est du côté + de la coordonnée du mur) + bande jaune de seuil côté intérieur."""
    if axe == 'v':
        box_uv(B, M['beton_clair'], p - 0.45, a, p + 0.35, b, 0, 0.10)
        poly = [(p + 0.35, 0.10), (p + 0.35 + 1.2, 0.04), (p + 0.35 + 1.2, 0.0), (p + 0.35, 0.0)]
        B.extrude(M['beton_clair'], poly, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), a, b)
        box_uv(B, M['jaune'], p - 0.90, a, p - 0.78, b, 0.0, 0.012)
    else:
        box_uv(B, M['beton_clair'], a, p - 0.45, b, p + 0.35, 0, 0.10)
        poly = [(-(p + 0.35), 0.10), (-(p + 0.35 + 1.2), 0.04), (-(p + 0.35 + 1.2), 0.0), (-(p + 0.35), 0.0)]
        B.extrude(M['beton_clair'], poly, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), a, b)
        box_uv(B, M['jaune'], a, p - 0.90, b, p - 0.78, 0.0, 0.012)


def portes_est(B, M):
    """Les 3 portes du mur est, IDENTIQUES à l'intérieur et à l'extérieur : cadre peint, seuil + rampe, vantaux (E1 coulissante ouverte avec son rail, E2 battante grise, E3 battante verte)."""
    u1 = S['u1']
    for (i_, nom, a, b, hp) in SA.OUV_EST:
        cadre_porte(B, M['cadre'], 'v', u1 - 0.1, a, b, hp, 0.16, 0.10); seuil(B, M, 'v', u1 - 0.1, a, b)
    a = SA.OUV_EST[0][2]
    box_uv(B, M['cadre'], u1 + 0.02, a - 0.5, u1 + 0.10, a + 1.0, 0.1, 3.7)                                    # vantail coulissant (ouvert, devant le mur)
    cyl(B, M['galva'], P(u1 + 0.12, a - 0.5, 3.92), P(u1 + 0.12, SA.OUV_EST[0][3] + 2.4, 3.92), 0.04, 6)     # son rail (au-dessus de la porte, déborde sur le mur)
    for v_ in (a - 0.3, a + 0.8): cyl(B, M['galva'], P(u1 + 0.12, v_, 3.7), P(u1 + 0.12, v_, 3.95), 0.03, 6)
    e2 = SA.OUV_EST[1]; box_uv(B, M['cadre'], u1 + 0.02, e2[3] - 0.8, u1 + 0.10, e2[3] + 0.8, 0.1, 3.1)
    e3 = SA.OUV_EST[2]; box_uv(B, M['vert'], u1 + 0.02, e3[3] - 0.9, u1 + 0.10, e3[3] + 0.9, 0.1, 3.1)
    for (a_, b_, z0, z1) in SA.fen_est(): fenetre(B, M, 'v', u1, a_, b_, z0, z1, coupe=COUPE)


def portes_sud(B, M):
    """Mur sud de l'étable : porte du personnel + baies de la salle de traite (identiques intérieur / extérieur)."""
    v1 = S['v1']; (i_, nom, a, b, hp) = SA.OUV_SUD[0]
    cadre_porte(B, M['cadre'], 'u', v1 - 0.1, a, b, hp, 0.16, 0.10); seuil(B, M, 'u', v1 - 0.1, a, b)
    box_uv(B, M['vert'], a + 0.1, v1 - 0.02, b - 0.1, v1 + 0.06, 0.05, 2.8)
    for (a_, b_, z0, z1) in SA.FEN_SUD: fenetre(B, M, 'u', v1, a_, b_, z0, z1, coupe=COUPE)


def portes_aile(B, M):
    """Mur sud du local des tanks et de la nurserie : portes, seuils et fenêtres, IDENTIQUES intérieur / extérieur."""
    Lw = SA.LAITERIE; NU = SA.NURSERIE; v1 = Lw['v1']; nv1 = NU['v1']
    (i_, nom, a, b, hp) = SA.OUV_AILE_SUD[0]
    cadre_porte(B, M['cadre'], 'u', v1 - 0.1, a, b, hp, 0.14, 0.08); seuil(B, M, 'u', v1 - 0.1, a, b)
    box_uv(B, M['galva'], a + 0.1, v1 + 0.02, b - 1.3, v1 + 0.10, 2.4, 3.1)                                           # porte roulante à moitié levée
    for (a_, b_, z0, z1) in SA.FEN_AILE_SUD: fenetre(B, M, 'u', v1, a_, b_, z0, z1, coupe=COUPE)
    (i_, nom, a, b, hp) = SA.OUV_NURS_SUD[0]
    cadre_porte(B, M['cadre'], 'u', nv1 - 0.1, a, b, hp, 0.12, 0.08); seuil(B, M, 'u', nv1 - 0.1, a, b)
    box_uv(B, M['vert'], b + 0.05, nv1 + 0.02, b + 1.25, nv1 + 0.10, 0.05, 2.1)                                          # vantail ouvert, plaqué contre le mur
    for (a_, b_, z0, z1) in SA.FEN_NURS_SUD: fenetre(B, M, 'u', nv1, a_, b_, z0, z1, coupe=COUPE)
    for (a_, b_, z0, z1) in SA.FEN_AILE_NORD: fenetre(B, M, 'u', Lw['v0'] + 0.3, a_, b_, z0, z1, 0.07)               # mur nord de l'aile (face intérieure visible en coupe)


def portes_nord_ouest(B, M):
    """Mur nord (portes de livraison du fourrage + fenêtres hautes) et mur ouest de l'étable : face intérieure ; dessinés aussi à l'extérieur (côtés cachés) pour que les deux vues aient les MÊMES ouvertures."""
    v0 = S['v0']; t = 0.3
    for (i_, nom, a, b, h) in SA.OUV_NORD:
        cadre_porte(B, M['galva'], 'u', v0 + t / 2, a, b, h, 0.12, 0.17)
        if PORTES_NORD_FERMEES:                                                                                  # portes de livraison FERMÉES (vantaux pleins) : plus de vide visible à travers
            box_uv(B, M['vert'], a + 0.02, v0 + 0.03, b - 0.02, v0 + 0.11, 0.05, h - 0.05)
            for k in range(1, 4): box_uv(B, M['galva'], a + (b - a) * k / 4 - 0.02, v0 + 0.11, a + (b - a) * k / 4 + 0.02, v0 + 0.13, 0.05, h - 0.05)
            box_uv(B, M['beton_clair'], a - 0.1, v0 - 0.9, b + 0.1, v0, 0.0, 0.05)                                  # seuil / parvis béton à l'extérieur de la porte
        else: box_uv(B, M['galva'], a - 0.05, v0 + 0.02, a + 1.0, v0 + 0.1, 0.1, 3.5)      # vantail replié
    for (a_, b_, z0, z1) in SA.fen_nord(): fenetre(B, M, 'u', v0 + t, a_, b_, z0, z1, 0.07)
    for (a_, b_, z0, z1) in SA.FEN_OUEST: fenetre(B, M, 'v', S['u0'] + t, a_, b_, z0, z1, 0.07)


def mur_fantome(B, mat, axe, c0, c1, p0, p1, zb, h, ouvertures):
    """Face COUPÉE d'un mur (vue en coupe) : le mur au-dessus de `zb` est rendu en matière translucide (les ouvertures sont de vrais trous ; cadres et fenêtres se lisent dedans)."""
    cur = c0
    def seg(a, b, z0, z1):
        if b - a < 1e-4 or z1 - z0 < 1e-4: return
        if axe == 'v': box_uv(B, mat, p0, a, p1, b, z0, z1)
        else: box_uv(B, mat, a, p0, b, p1, z0, z1)
    for (a, b, hp) in sorted(ouvertures):
        seg(cur, a, zb, h); seg(a, b, max(hp, zb), h); cur = b
    seg(cur, c1, zb, h)


def rendre_fantomes(objs):
    """Les murs fantômes ne projettent pas d'ombre (la lumière traverse) ; ils sont exclus de la passe de profondeur."""
    for ob in objs: ob.visible_shadow = False; ob['fantome'] = True


def cercle_pts(cu, cv, r, a0, a1, n):
    return [(cu + r * math.cos(a0 + (a1 - a0) * i / n), cv + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rail_poly(B, M, pts, h=1.3, rails=2, hauts=None, post=0.04, pas=2.4, mat_p=None, mat_r=None, r_rail=0.028):
    """Barrière tubulaire le long d'une ligne brisée (poteaux tous les `pas` m + lisses)."""
    mp = mat_p or M['galva']; mr = mat_r or M['galva']; hs = hauts or [h * (0.30 + 0.70 * k / max(1, rails - 1)) for k in range(rails)]
    for (a, b) in zip(pts[:-1], pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(round(ln / pas)))
        for k in range(n + 1):
            u = a[0] + (b[0] - a[0]) * k / n; v = a[1] + (b[1] - a[1]) * k / n; cyl(B, mp, P(u, v, 0), P(u, v, h), post, 6)
        for z in hs: cyl(B, mr, P(a[0], a[1], z), P(b[0], b[1], z), r_rail, 6)


def tore_pts(cu, cv, r, n=48): return cercle_pts(cu, cv, r, 0, 2 * math.pi, n)


# ----------------------------------------------------------------------------------------------------------------------------------- humains
HUMAINS = []


def humain(perso, pose, u, v, cap_uv, frame=0, ctx=None, z0=0.0):
    """Humain articulé (blender_humains.Actor) posé en (u, v), orienté vers la direction (du, dv) du plan."""
    sp = dict(BH.PERSOS[perso]); a = BH.Actor(sp); BH.show_pose(a, pose, frame, ctx)
    du, dv = cap_uv; phi = math.atan2(-dv, du)
    a.root.location = (u, -v, z0); a.root.rotation_euler = (0, 0, phi - math.pi / 2)
    HUMAINS.append((perso, pose, u, v)); return a


# ----------------------------------------------------------------------------------------------------------------------------------- vaches : peuplement
ROBES = None
COWS = []


def robe(rnd):
    r = rnd.random()
    return ROBES[0] if r < 0.30 else ROBES[1] if r < 0.55 else ROBES[2] if r < 0.63 else ROBES[3] if r < 0.88 else ROBES[4]


def vache_obj(M, rnd, u, v, th, pose='debout', z0=0.0, claws=False, E=None, nom='vache'):
    """Ancien nom (extérieur) : renvoie vers placer_vache (poses anciennes -> poses P1)."""
    placer_vache(M, rnd, u, v, th, dict(debout='rumine', basse='mange').get(pose, pose), z0, claws)


BACKEND = None
STATS3D = {}


def backend_vaches():
    """none : scène sans vaches ; proc : modèle procédural (tests seulement) ; lib : acteurs vaches_v3 (wall-street-empire/assets/vaches_v3/, voir vaches_sprites.py)."""
    global BACKEND
    if BACKEND is None:
        BACKEND = os.environ.get('WSE_VACHES') or ('lib' if os.path.isdir(os.path.join(HERE, '..', '..', 'wall-street-empire', 'assets', 'vaches_v3')) else 'none')
    return BACKEND


def placer_vache(M, rnd, u, v, th, pose='rumine', z0=0.0, claws=False):
    """Point d'entrée UNIQUE du peuplement des vaches / veaux : poses mange | rumine | couchee | marche | recule | traite | boit | veau | veau_couche."""
    COWS.append((u, v, th, pose, z0)); be = backend_vaches()
    if be == 'none': return
    if be in ('lib', '3d'): return              # lib : composition de sprites après le rendu de la scène (vaches_sprites.py)
    mp = dict(mange='basse', rumine='debout', couchee='couchee', marche='marche', recule='marche', traite='debout', boit='basse')
    if pose.startswith('veau'):
        Bc = Builder('veau'); L.veau(Bc, robe(rnd), u, v, th, M, rnd, 'couchee' if pose == 'veau_couche' else 'debout'); Bc.finish(); return
    Bc = Builder('vache'); Eg = (0.80 * rnd.uniform(0.96, 1.04), rnd.uniform(0.96, 1.04), 0.90 * rnd.uniform(0.96, 1.04))
    L.vache(Bc, robe(rnd), u, v, th, mp[pose], Eg, rnd, M, z0, claws); Bc.finish()


# ----------------------------------------------------------------------------------------------------------------------------------- bâtiment : extérieur
def batiment_ext(B, M):
    u0, u1, v0, v1 = S['u0'], S['u1'], S['v0'], S['v1']; mur, t = M['mur'], 0.3
    # mur EST (face visible) : portes fourrage (passage 1), passage 2, porte des vaches sud-est
    op_est = [(o[2], o[3], o[4]) for o in SA.OUV_EST]
    mur_ouvert(B, mur, 'v', v0, v1, u1 - t, u1, EG, op_est)
    mur_ouvert(B, mur, 'v', v0, v1, u0, u0 + t, EG, [])                                               # mur ouest (caché)
    mur_ouvert(B, mur, 'u', u0, u1, v0, v0 + t, EG, [(o[2], o[3], o[4]) for o in SA.OUV_NORD])       # mur nord (portes fourrage)
    mur_ouvert(B, mur, 'u', u0, u1, v1 - t, v1, EG, [(o[2], o[3], o[4]) for o in SA.OUV_SUD])   # pignon sud (salle de traite)
    pignon(B, mur, u0, u1, v0, EG, FA); pignon(B, mur, u0, u1, v1 - t, EG, FA)
    # soubassement béton
    box_uv(B, M['beton_sombre'], u1 - t - 0.02, v0, u1 + 0.03, v1, 0, 0.55); box_uv(B, M['beton_sombre'], u0, v1 - t - 0.02, u1, v1 + 0.03, 0, 0.55)
    # toit : tôle, faîtière, lanterneaux, aérateurs
    toit_deux_pans(B, M['toit'], u0, u1, v0, v1, EG, FA, 0.55, 0.20, 'v', M['galva'])
    pente = (FA - EG) / (UM - u0); ang = math.atan(pente)
    for k in range(9):
        va = v0 + 2.2 + k * 5.7
        for (ua, ub) in ((UM + 1.4, UM + 5.0), (UM - 5.0, UM - 1.4)):
            za = roof_z(ua) + 0.2; zb = roof_z(ub) + 0.2
            B.quad(M['verre'], P(ua, va, za + 0.01), P(ub, va, zb + 0.01), P(ub, va + 2.4, zb + 0.01), P(ua, va + 2.4, za + 0.01))
            cyl(B, M['galva'], P(ua, va, za), P(ub, va, zb), 0.03, 4, caps=False); cyl(B, M['galva'], P(ua, va + 2.4, za), P(ub, va + 2.4, zb), 0.03, 4, caps=False)
    for k in range(9):                                                                                 # aérateurs de faîtage
        vv = v0 + 3.0 + k * 5.6; box_uv(B, M['galva'], UM - 0.5, vv, UM + 0.5, vv + 1.5, FA + 0.2, FA + 0.7); box_uv(B, M['toit_clair'], UM - 0.7, vv - 0.1, UM + 0.7, vv + 1.6, FA + 0.7, FA + 0.78)
    # gouttières + descentes
    cyl(B, M['galva'], P(u1 + 0.5, v0 - 0.5, EG - 0.18), P(u1 + 0.5, v1 + 0.5, EG - 0.18), 0.08, 6)
    for vv in (v0 + 1.0, 15.0, 27.0, 38.5, 50.0): cyl(B, M['galva'], P(u1 + 0.5, vv, EG - 0.18), P(u1 + 0.45, vv, 0.0), 0.05, 6)
    # portes, seuils, fenêtres : fonctions COMMUNES à l'intérieur (portes_est / portes_sud)
    portes_est(B, M); portes_sud(B, M); portes_nord_ouest(B, M)
    # pignon : ouverture haute (lanterneau triangulaire)
    for (a, b) in ((UM - 2.0, UM + 2.0),): B.quad(M['verre'], P(a, v1 + 0.02, 6.6), P(b, v1 + 0.02, 6.6), P(b - 0.6, v1 + 0.02, 7.9), P(a + 0.6, v1 + 0.02, 7.9))


def aile_ext(B, M):
    Lw = SA.LAITERIE; u0, u1, v0, v1, e, f = Lw['u0'], Lw['u1'], Lw['v0'], Lw['v1'], Lw['egout'], Lw['faite']; t = 0.3; mur = M['mur_blanc']
    mur_ouvert(B, mur, 'u', u0, u1, v1 - t, v1, e, [(o[2], o[3], o[4]) for o in SA.OUV_AILE_SUD])                                 # mur sud : porte de service
    mur_ouvert(B, mur, 'v', v0, v1, u0, u0 + t, e, []); mur_ouvert(B, mur, 'u', u0, u1, v0, v0 + t, e, [])
    vm = (v0 + v1) / 2
    for (u_, sg) in ((u0, 1), (u1 - t, 1)):
        B.extrude(mur, [(-v0, e - 0.01), (-v1, e - 0.01), (-vm, f)], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), u_, u_ + t)
    toit_deux_pans(B, M['toit_clair'], u0, u1, v0, v1, e, f, 0.45, 0.18, 'u', M['galva'])
    portes_aile(B, M)                                                                                  # portes + fenêtres : communes à l'intérieur
    box_uv(B, M['beton_sombre'], u0, v1 - 0.05, u1, v1 + 0.04, 0, 0.5)
    pu, pv, pz = SA.D['port_lait']; cyl(B, M['inox'], P(pu, pv + 0.0, pz), P(pu, pv + 0.5, pz), 0.07, 8); box_uv(B, M['inox_mat'], pu - 0.25, pv - 0.0, pu + 0.25, pv + 0.14, pz - 0.28, pz + 0.28)  # prise de lait
    for (cx_, cy_) in ((9.5, 46.0), (14.5, 46.0)): cyl(B, M['inox'], P(cx_, cy_, f - 0.1), P(cx_, cy_, f + 1.1), 0.15, 10); cyl(B, M['inox'], P(cx_, cy_, f + 1.1), P(cx_, cy_, f + 1.3), 0.26, 10)   # évents des tanks
    # nurserie : petit bâtiment attenant à l'ouest (même mur ouest de l'aile), toit à 2 pans, porte de service sud, fenêtres
    NU = SA.NURSERIE; nu0, nu1, nv0, nv1, ne, nf = NU['u0'], NU['u1'], NU['v0'], NU['v1'], NU['egout'], NU['faite']
    mur_ouvert(B, mur, 'u', nu0, nu1, nv1 - t, nv1, ne, [(o[2], o[3], o[4]) for o in SA.OUV_NURS_SUD]); mur_ouvert(B, mur, 'u', nu0, nu1, nv0, nv0 + t, ne, []); mur_ouvert(B, mur, 'v', nv0, nv1, nu0, nu0 + t, ne, [])
    pignon(B, mur, nu0, nu1, nv0, ne, nf); pignon(B, mur, nu0, nu1, nv1 - t, ne, nf)
    toit_deux_pans(B, M['toit_clair'], nu0, nu1, nv0, nv1, ne, nf, 0.4, 0.18, 'v', M['galva'])
    box_uv(B, M['beton_sombre'], nu0, nv1 - 0.05, nu1, nv1 + 0.04, 0, 0.5)


# ----------------------------------------------------------------------------------------------------------------------------------- extérieur : environnement
def paddock_details(M):
    """Sol du paddock varié : plages de terre claire / sombre, boue autour des abreuvoirs, paille et foin piétinés autour des râteliers, galettes de fumier de tous âges."""
    PD = SA.PADDOCK; r = random.Random(23); z0 = 0.05
    def plaque_(mat, cu, cv, rx, ry, h, sd): FO.galette_fumier(BH_EXT, M, r, cu, cv, rx, ry, h=h, seed=sd, zb=z0 - 0.004, mat=mat)
    for k in range(18):                                                                                    # plages de terre battue
        plaque_('f_terre_claire' if k % 2 else 'f_terre_sombre', r.uniform(PD[0] + 1.2, PD[2] - 1.2), r.uniform(PD[1] + 1.2, PD[3] - 1.2), r.uniform(0.9, 2.2), r.uniform(0.9, 2.4), 0.012, 400 + k)
    for (au, av, th) in SA.D['abreuvoirs']:                                                                 # boue autour des abreuvoirs
        plaque_('f_boue', au, av, 3.0, 1.5, 0.016, 77 + int(av)); plaque_('f_boue', au - 1.0, av + 0.2, 1.5, 1.2, 0.02, 78 + int(av)); plaque_('f_boue', au + 1.1, av - 0.3, 1.3, 1.0, 0.02, 79 + int(av))
    for (fu, fv) in SA.D['rateliers']:                                                                      # foin tombé et paille piétinée autour des râteliers
        plaque_('f_terre_sombre', fu, fv, 2.1, 2.1, 0.012, 90 + int(fv))
        FO.brins(BH_EXT, M, None, 520, r, lambda U, V: 0 * U, fu - 2.0, fv - 2.0, fu + 2.0, fv + 2.0, L=(0.10, 0.34), W=(0.012, 0.026), pal='foin', lever=(0.0, 0.04), pose=0.012, sol=z0 + 0.012, masque=lambda U, V, fu=fu, fv=fv: ((U - fu) ** 2 + (V - fv) ** 2 > 1.5 ** 2) & ((U - fu) ** 2 + (V - fv) ** 2 < 2.1 ** 2))
        FO.brins(BH_EXT, M, None, 260, r, lambda U, V: 0 * U, fu - 2.4, fv - 2.4, fu + 2.4, fv + 2.4, L=(0.10, 0.30), W=(0.010, 0.022), pal='paille', lever=(0.0, 0.03), pose=0.012, sol=z0 + 0.012)
    for k in range(22):                                                                                     # galettes de tous âges, semis irrégulier (amas + isolées)
        cu_, cv_ = r.uniform(PD[0] + 1, PD[2] - 1), r.uniform(PD[1] + 1, PD[3] - 1)
        for q in range(r.choice((1, 1, 2, 3))):
            gr_ = r.uniform(0.22, 0.5); FO.galette_fumier(BH_EXT, M, r, cu_ + r.gauss(0, 0.7), cv_ + r.gauss(0, 0.7), gr_, gr_ * r.uniform(0.8, 1.25), h=0.05, seed=900 + k * 5 + q, zb=z0 - 0.004)
    FO.brins(BH_EXT, M, None, 700, r, lambda U, V: 0 * U, PD[0] + 0.3, PD[1] + 0.3, PD[2] - 0.3, PD[3] - 0.3, L=(0.08, 0.28), W=(0.010, 0.022), pal='paille', lever=(0.0, 0.03), pose=0.012, sol=z0 + 0.012)


def herbe_et_sols(B, M):
    box_uv(B, M['herbe'], 0, 0, 60, 60, -0.30, 0.0); box_uv(B, M['terre'], 0, 0, 60, 60, -0.34, -0.30)
    box_uv(B, M['asphalte'], 0, 57, 60, 60, 0, 0.03)
    for k in range(10): box_uv(B, M['marquage'], 1.5 + 6 * k, 58.4, 4.5 + 6 * k, 58.7, 0.03, 0.035)
    box_uv(B, M['beton_clair'], 0, 53.5, 32, 57, 0, 0.05)                                               # aire de collecte
    box_uv(B, M['gravier'], 32, 53.5, 60, 57, 0, 0.04); box_uv(B, M['gravier'], 0.8, 14, 19, 21, 0, 0.04); box_uv(B, M['gravier'], 45, 0.5, 60, 21, 0, 0.04); box_uv(B, M['gravier'], 46.8, 48.0, 60, 53.5, 0, 0.04)
    box_uv(B, M['gravier'], 0.8, 21, 20, 53.5, 0, 0.03) if False else None
    for (a, b) in SA.D['aire_collecte'][:0]: pass
    PD = SA.PADDOCK; box_uv(B, M['terre'], PD[0], PD[1], PD[2], PD[3], 0, 0.05)
    rr = random.Random(11)
    if foin_actif(): paddock_details(M)
    for k in range(26):
        if foin_actif(): rr.uniform(PD[0] + 1, PD[2] - 1); rr.uniform(PD[1] + 1, PD[3] - 1); [rr.uniform(0.3, 0.9) for _ in range(4)]; continue                                                                                  # fientes / flaques dans le paddock
        cu = rr.uniform(PD[0] + 1, PD[2] - 1); cv = rr.uniform(PD[1] + 1, PD[3] - 1); box_uv(B, M['fumier'], cu - rr.uniform(0.3, 0.9), cv - rr.uniform(0.3, 0.7), cu + rr.uniform(0.3, 0.9), cv + rr.uniform(0.3, 0.7), 0.05, 0.062)
    for (a, rg) in ((SA.LANE_EST, 1), (SA.LANE_P2, 1)): box_uv(B, M['beton'], a[0], a[1], a[2], a[3], 0, 0.043)   # 0.043 : au-dessus du gravier (0.04), sinon surfaces coplanaires = taches noires
    for x in ((46.8, 44.8, 50.0, 55.3),):
        pass
    # herbe haute / talus : touffes sur les bords du terrain
    for k in range(60):
        u = rr.choice([rr.uniform(0, 4), rr.uniform(56, 60)]); v = rr.uniform(0, 56)
        cyl(B, M['feuillage'] if 'feuillage' in M else M['herbe'], P(u, v, 0), P(u, v, rr.uniform(0.3, 0.7)), 0.25, 5, 0.02)


def cloture_paddock(B, M):
    PD = SA.PADDOCK; bois = M['galva']
    pts = [(PD[0], PD[3]), (PD[2], PD[3]), (PD[2], PD[1]), (PD[0], PD[1])]
    rail_poly(B, M, pts, 1.35, 3, mat_p=M['galva'], mat_r=M['galva'], pas=3.0)
    # clôture ouest avec deux portails (couloir SE : v 44,8-48 ; passage 2 : v 23,3-26,5) : on la refait par tronçons
    rail_poly(B, M, [(PD[0], PD[1]), (PD[0], SA.PORTAIL2[0])], 1.35, 3, pas=3.0); rail_poly(B, M, [(PD[0], SA.PORTAIL2[1]), (PD[0], SA.PORTAIL[0])], 1.35, 3, pas=3.0)
    rail_poly(B, M, [(PD[0], SA.PORTAIL[1]), (PD[0], PD[3])], 1.35, 3, pas=3.0)
    # couloir SE : clôture est (u 50) de v 48 à 55,3 + bout nord ; couloir passage 2
    rail_poly(B, M, [(SA.LANE_EST[2], SA.PORTAIL[1]), (SA.LANE_EST[2], SA.LANE_EST[3])], 1.4, 3, pas=2.5); rail_poly(B, M, [(SA.LANE_EST[0] + 0.0, SA.LANE_EST[3]), (SA.LANE_EST[2], SA.LANE_EST[3])], 1.4, 3, pas=2.5)
    rail_poly(B, M, [(SA.LANE_EST[0], SA.LANE_EST[1]), (SA.LANE_EST[2], SA.LANE_EST[1])], 1.4, 3, pas=2.5)
    rail_poly(B, M, [(SA.LANE_P2[0], SA.LANE_P2[1]), (SA.LANE_P2[2], SA.LANE_P2[1])], 1.4, 3, pas=2.5); rail_poly(B, M, [(SA.LANE_P2[0], SA.LANE_P2[3]), (SA.LANE_P2[2], SA.LANE_P2[3])], 1.4, 3, pas=2.5)
    # portails verts (battants ouverts vers l'intérieur du paddock)
    for (a, b, u) in ((SA.PORTAIL[0], SA.PORTAIL[1], PD[0]), (SA.PORTAIL2[0], SA.PORTAIL2[1], PD[0])):
        for v in (a, b): cyl(B, M['vert'], P(u, v, 0), P(u, v, 1.7), 0.07, 8)
        for (v, dv) in ((a, -1), (b, 1)):
            for z in (0.5, 1.0, 1.6): cyl(B, M['vert'], P(u, v, z), P(u + 1.4, v + dv * 0.15, z), 0.03, 6)
            cyl(B, M['vert'], P(u + 1.4, v + dv * 0.15, 0.5), P(u + 1.4, v + dv * 0.15, 1.6), 0.03, 6)
    # abreuvoirs + rateliers
    for (au, av, th) in SA.D['abreuvoirs']:
        box_uv(B, M['beton_clair'], au - 1.8, av - 0.5, au + 1.8, av + 0.5, 0, 0.7); box_uv(B, M['bleu_eau'], au - 1.65, av - 0.35, au + 1.65, av + 0.35, 0.6, 0.64)
        for dv in (-0.6, 0.6): cyl(B, M['galva'], P(au - 1.7, av + dv, 0), P(au - 1.7, av + dv, 1.0), 0.03, 5); cyl(B, M['galva'], P(au + 1.7, av + dv, 0), P(au + 1.7, av + dv, 1.0), 0.03, 5)
    for (fu, fv) in SA.D['rateliers']:
        if foin_actif(): FO.balle_ronde(BH_EXT, M, random.Random(int(fu * 10)), fu, fv, 0.08, R=0.76, L=1.15, axe='z', seed=int(fu), filet=False)
        else: B.frustum(M['foin'], fu, -fv, 0.0, 1.15, 0.78, 0.74, 18)
        B.frustum(M['galva'], fu, -fv, 0.0, 0.08, 1.2, 1.2, 18)
        for k in range(8):
            a = k * math.pi / 4; cyl(B, M['galva'], (fu + 1.17 * math.cos(a), -fv + 1.17 * math.sin(a), 0), (fu + 1.17 * math.cos(a), -fv + 1.17 * math.sin(a), 1.35), 0.04, 5)
        B.frustum(M['galva'], fu, -fv, 1.30, 1.36, 1.18, 1.18, 18)


BH_EXT = None                                                           # v14 : foin / ensilage / balles modelés (module blender_laiterie_foin) ; WSE_FOIN=0 pour revenir à l'ancien rendu


def foin_actif(): return BH_EXT is not None


def bache_plis(M, u0, u1, um, va, vb, ht, idx):
    """Plis de la bâche (crêtes parallèles + froissements), bords relevés par les boudins de lestage, salissure (poussière)."""
    nz = FO.Bruit(300 + idx); w2 = (u1 - u0) / 2 - 0.4
    def surf(U, V):
        a_ = np.abs(U - um)
        return np.where(a_ <= 1.05, ht, ht - (ht - 1.7) * (a_ - 1.05) / (w2 - 1.05)) + 0.03
    def hf(U, V):
        a_ = np.abs(U - um)
        plis = 0.5 * (1 + np.sin(V * 4.6 + 2.2 * nz(U, V, 0.7) + 1.2 * nz(U, V, 2.1))) ** 2 * 0.035 + 0.02 * nz.fbm(U, V, 3.0, 3) + 0.05 * np.maximum(0, np.sin(a_ * 2.7 + nz(V, 1.0, 0.5) * 3)) ** 3
        bord = 0.07 * np.exp(-((w2 - a_) / 0.22) ** 2) + 0.05 * np.exp(-((V - va) / 0.25) ** 2) + 0.05 * np.exp(-((vb - V) / 0.25) ** 2)
        return np.where((a_ < w2) & (V > va) & (V < vb), surf(U, V) + 0.012 + plis + bord, 0.0)
    FO.champ(BH_EXT, M['f_bache'], um - w2, va, um + w2, vb, hf, step=0.09, z_base=0.0, seuil=0.5)
    def sale(U, V): return np.where(nz.fbm(U, V, 1.4, 3) > 0.60, hf(U, V) + 0.004, 0.0)
    FO.champ(BH_EXT, M['f_bache_sale'], um - w2, va, um + w2, vb, sale, step=0.09, z_base=0.0, seuil=0.5)


def silos_ext(B, M):
    sc = SA.D['silos']; rr = random.Random(5)
    for i in range(sc['n']):
        u0 = sc['u0'] + i * (sc['larg'] + sc['mur']); u1 = u0 + sc['larg']; v0, v1 = sc['v0'], sc['v1']
        box_uv(B, M['beton_clair'], u0 - 0.05, v0, u0 + 0.35, v1, 0, sc['h_mur']); box_uv(B, M['beton_clair'], u1 - 0.35, v0, u1 + 0.05, v1, 0, sc['h_mur']); box_uv(B, M['beton_clair'], u0, v0 - 0.35, u1, v0, 0, sc['h_mur'])
        um = (u0 + u1) / 2                                                                                  # tas d'ensilage en dos d'âne + bâche + pneus
        B.extrude(M['f_ensilage'] if foin_actif() else M['ensilage'], [(u0 + 0.35, 0), (u1 - 0.35, 0), (u1 - 0.35, 1.8), (um + 1.0, sc['h_ens'] + 0.3), (um - 1.0, sc['h_ens'] + 0.3), (u0 + 0.35, 1.8)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v0, v1 - 3.5)
        if foin_actif():                                                                                   # front d'attaque dégarni + copeaux sur le dessus non bâché
            def prof_(U, V, u0=u0, u1=u1, um=um):
                a_ = np.abs(U - um); top = sc['h_ens'] + 0.3
                return np.where(a_ <= 1.0, top, np.where(a_ < (u1 - u0) / 2 - 0.35, top - (top - 1.8) * (a_ - 1.0) / ((u1 - u0) / 2 - 0.35 - 1.0), 1.8))
            FO.brins(BH_EXT, M, None, 1700, rr, prof_, u0 + 0.4, v0 + 0.05, u1 - 0.4, v0 + 3.6, L=(0.05, 0.14), W=(0.03, 0.06), pal='ensilage', lever=(0.0, 0.03), pose=0.01)
            FO.brins(BH_EXT, M, None, 500, rr, prof_, u0 + 0.4, v0 + 0.05, u1 - 0.4, v0 + 0.6, L=(0.05, 0.14), W=(0.03, 0.06), pal='ensilage', lever=(0.0, 0.06), pose=-0.04)
        B.extrude(M['bache'], [(u0 + 0.30, 0.0), (u1 - 0.30, 0.0), (u1 - 0.30, 1.85), (um + 1.05, sc['h_ens'] + 0.38), (um - 1.05, sc['h_ens'] + 0.38), (u0 + 0.30, 1.85)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v1 - 3.5, v1) if False else None
        B.extrude(M['f_bache'] if foin_actif() else M['bache'], [(u0 + 0.4, 1.7), (u1 - 0.4, 1.7), (um + 1.05, sc['h_ens'] + 0.36), (um - 1.05, sc['h_ens'] + 0.36)], (0, 0, 0.03), (1, 0, 0), (0, 0, 1), (0, -1, 0), v0 + 3.5, v1 - 0.2)
        if foin_actif(): bache_plis(M, u0, u1, um, v0 + 3.5, v1 - 0.2, sc['h_ens'] + 0.36, i)
        for k in range(10):
            vv = v0 + 4.2 + k * 0.85
            for uu in (u0 + 1.2, um - 0.55, um + 0.55, u1 - 1.2):
                zz = 1.7 + (sc['h_ens'] + 0.36 - 1.7) * (1 - abs(uu - um) / (um - u0 - 0.4)) if abs(uu - um) > 1.05 else sc['h_ens'] + 0.36
                if foin_actif(): B.lathe(M['pneu'], uu, -vv, [(0.16, zz + 0.04), (0.28, zz + 0.04), (0.33, zz + 0.07), (0.345, zz + 0.12), (0.33, zz + 0.2), (0.28, zz + 0.25), (0.17, zz + 0.25), (0.14, zz + 0.2), (0.135, zz + 0.12), (0.14, zz + 0.07), (0.16, zz + 0.04)], 18, True, closed=False)
                else: B.frustum(M['pneu'], uu, -vv, zz, zz + 0.22, 0.33, 0.33, 10, caps=True)


def hangar_ext(B, M):
    H = SA.D['hangar']; mur = M['mur']; t = 0.25
    mur_ouvert(B, mur, 'u', H['u0'], H['u1'], H['v1'] - t, H['v1'], H['egout'], [(4.0, 10.0, 3.7)]); mur_ouvert(B, mur, 'u', H['u0'], H['u1'], H['v0'], H['v0'] + t, H['egout'], [])
    mur_ouvert(B, mur, 'v', H['v0'], H['v1'], H['u0'], H['u0'] + t, H['egout'], []); mur_ouvert(B, mur, 'v', H['v0'], H['v1'], H['u1'] - t, H['u1'], H['egout'], [])
    vm = (H['v0'] + H['v1']) / 2
    for u_ in (H['u0'], H['u1'] - t):
        B.extrude(mur, [(-H['v0'], H['egout'] - 0.01), (-H['v1'], H['egout'] - 0.01), (-vm, H['faite'])], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), u_, u_ + t)
    toit_deux_pans(B, M['toit'], H['u0'], H['u1'], H['v0'], H['v1'], H['egout'], H['faite'], 0.45, 0.18, 'u', M['galva'])
    cadre_porte(B, M['galva'], 'u', H['v1'] - 0.1, 4.0, 10.0, 3.7)
    if not foin_actif(): box_uv(B, M['sombre'], 4.1, H['v1'] - 0.15, 9.9, H['v1'], 0, 3.6)
    box_uv(B, M['galva'], 4.1, H['v1'] + 0.03, 7.0, H['v1'] + 0.10, 0.1, 3.6)
    if foin_actif():                                                                                        # hangar à foin : l'ouverture montre un stock de balles rondes empilées (2 rangs, pyramide)
        rb = random.Random(77)
        box_uv(B, M['beton_clair'], 4.0, H['v1'] - 4.6, 10.0, H['v1'] + 0.05, 0.0, 0.05)
        box_uv(B, M['sombre'], 4.0, H['v1'] - 4.8, 10.0, H['v1'] - 4.7, 0.0, 3.6)
        for rowi, vv in enumerate((H['v1'] - 1.05, H['v1'] - 2.4, H['v1'] - 3.7)):
            for ui in range(5 if rowi != 1 else 4):
                FO.balle_ronde(BH_EXT, M, rb, 4.75 + 1.25 * ui + (0.6 if rowi == 1 else 0), vv, 0.05, R=0.62, L=1.2, axe='v', seed=ui * 3 + rowi, filet=bool((ui + rowi) % 2))
            for ui in range(4 if rowi != 1 else 3):
                FO.balle_ronde(BH_EXT, M, rb, 5.375 + 1.25 * ui + (0.6 if rowi == 1 else 0), vv, 1.07, R=0.62, L=1.2, axe='v', seed=ui * 5 + rowi + 20, filet=bool((ui + rowi) % 2 == 0))


def fosse_ext(B, M):
    F = SA.D['fosse']; box_uv(B, M['herbe'], F['u0'] - 1.4, F['v0'] - 1.4, F['u1'] + 1.4, F['v1'] + 1.4, 0, 0.35)
    box_uv(B, M['lisier'], F['u0'], F['v0'], F['u1'], F['v1'], 0.30, 0.34)
    pts = [(F['u0'] - 1.2, F['v0'] - 1.2), (F['u1'] + 1.2, F['v0'] - 1.2), (F['u1'] + 1.2, F['v1'] + 1.2), (F['u0'] - 1.2, F['v1'] + 1.2), (F['u0'] - 1.2, F['v0'] - 1.2)]
    rail_poly(B, M, pts, 1.2, 3, mat_p=M['galva'], mat_r=M['galva'], pas=3.0)
    cyl(B, M['galva'], P(F['u0'] + 4, F['v1'] + 1.2, 0.4), P(F['u0'] + 4, F['v1'] + 1.2, 1.9), 0.06, 8)     # pompe / mélangeur


def niches_ext(M, rnd):
    N = SA.D['niches']; Bn = Builder('niches')
    for k in range(N['n']):
        u = N['u0'] + k * N['pas'] + 0.8
        poly = [(-0.65, 0), (0.65, 0), (0.65, 0.55), (0.45, 0.95), (0.0, 1.2), (-0.45, 0.95), (-0.65, 0.55)]
        Bn.extrude(M['hutte'], poly, (u, -N['v'], 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.95, 0.95)
        Bn.extrude(M['sombre'], [(-0.30, 0), (0.30, 0), (0.30, 0.55), (0.0, 0.8), (-0.30, 0.55)], (u, -N['v'], 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.94, 0.97)
        Bn.box(M['hutte'], u - 0.6, u + 0.6, -N['v'] + 0.95, -N['v'] + 1.5, 0.0, 0.05)      # dalle devant la niche
    Bn.finish()
    # courette clôturée devant les niches + veaux à l'attache
    rail_poly(B_static, M, [(N['u0'] - 0.2, N['v'] + 0.9), (N['u0'] - 0.2, N['v'] + 3.6), (N['u0'] + N['n'] * N['pas'] + 0.4, N['v'] + 3.6), (N['u0'] + N['n'] * N['pas'] + 0.4, N['v'] + 0.9)], 1.1, 2, pas=2.4)
    for k in range(5):
        u = N['u0'] + k * N['pas'] + 0.8
        if k == 2 and backend_vaches() in ('lib', '3d'): placer_vache(M, rnd, u, N['v'] + 2.5, -math.pi / 2, 'paire'); continue       # veau + éleveur au biberon (bibliothèque)
        placer_vache(M, rnd, u + (0.1 if k in (1, 3) else 0.0), N['v'] + (2.3 if k in (1, 3) else 1.9), math.pi / 2 + (k - 2) * 0.2, 'veau_couche' if k == 3 else 'veau')
    if backend_vaches() in ('lib', '3d'): return
    uk = N['u0'] + 2 * N['pas'] + 0.8                                                                                                     # un éleveur donne le biberon au veau de la 3e niche
    cyl(B_static, M['etiquette'], P(uk, N['v'] + 1.2, 0.80), P(uk, N['v'] + 1.55, 0.62), 0.045, 8); cyl(B_static, M['jaune'], P(uk, N['v'] + 1.55, 0.62), P(uk, N['v'] + 1.62, 0.58), 0.02, 6)


# ----------------------------------------------------------------------------------------------------------------------------------- véhicules
def camion_citerne(M, u, v, sens=1.0):
    """Camion citerne RIGIDE (une seule cabine), axe le long de u ; (u, v) = centre au sol ; sens +1 : cabine vers +u. Longueur 7,6 m."""
    B = Builder('camion'); Lg = 7.6; s = sens; X = lambda d: u + s * d
    def bx(d0, d1, w, z0, z1, mat, dv=0.0):
        a, b = X(d0), X(d1); box_uv(B, mat, min(a, b), v + dv - w / 2, max(a, b), v + dv + w / 2, z0, z1)
    bx(-3.8, 3.8, 0.9, 0.55, 0.85, M['sombre'])                                         # châssis
    bx(2.0, 3.8, 2.45, 0.95, 3.0, M['cab'])                                              # cabine (1 seule)
    bx(2.0, 3.8, 2.46, 1.0, 1.15, M['sombre']); bx(3.55, 3.8, 2.3, 1.15, 2.75, M['sombre'])     # pare-chocs / calandre
    for (d0, d1) in ((2.05, 3.5),):                                                      # vitres cabine
        bx(d0 + 1.0, d1, 2.47, 1.9, 2.8, M['verre'])
    bx(2.8, 3.55, 2.5, 2.1, 2.7, M['verre'], 0.0)
    bx(2.0, 2.2, 2.3, 1.2, 2.9, M['cab'])
    # citerne inox elliptique (axe u) : 4,4 m
    for k in range(2):
        B.frustum(M['inox'], 0, 0, 0, 0, 1, 1, 4) if False else None
    n = 28
    for (d0, d1) in ((-3.4, 1.9),):
        a, b = X(d0), X(d1)
        v_ = []; f_ = []
        for (x, rr) in ((a, 1.0), (b, 1.0)):
            for i in range(n):
                an = 2 * math.pi * i / n; v_.append((x, -v + 0.95 * rr * math.cos(an), 1.95 + 0.95 * rr * math.sin(an)))
        for i in range(n):
            j = (i + 1) % n; f_.append((i, j, n + j, n + i))
        B.add(M['inox'], v_, f_, True); B.add(M['inox_mat'], v_[:n], [tuple(reversed(range(n)))], False); B.add(M["inox_mat"], v_[n:], [tuple(range(n))], False)
    for d in (-2.6, -0.6, 1.3): bx(d - 0.05, d + 0.05, 1.96, 1.0, 2.9, M['galva'])      # cerclages
    cyl(B, M['galva'], P(X(-0.5), v - 0.2, 2.9), P(X(-0.5), v + 0.2, 2.9), 0.30, 10)  # trou d'homme
    bx(-3.8, -3.2, 1.9, 0.95, 2.3, M['galva'])                                           # coffre arrière (pompe, tuyaux)
    for (d, w) in ((2.9, 1.0),):
        for sy in (-1, 1): B.frustum(M['pneu'], X(d), -v + sy * 1.05, 0.5, 0.5, 0.5, 0.5, 20) if False else None
    for (d, sy) in ((2.9, 1), (2.9, -1), (-1.9, 1), (-1.9, -1), (-3.0, 1), (-3.0, -1)):
        a0 = (X(d), -v + sy * 0.85, 0.52); a1 = (X(d), -v + sy * 1.15, 0.52)
        cyl(B, M['pneu'], a0, a1, 0.52, 18); cyl(B, M['jante'], (a0[0], a0[1] + (0.02 if sy > 0 else -0.02), 0.52), (a1[0], a1[1] + (0.04 if sy > 0 else -0.04), 0.52), 0.27, 12)
    B.finish(); return B


def tracteur_remorque(M, u, v):
    B = Builder('tracteur')
    box_uv(B, M['tracteur'], u - 1.6, v - 0.55, u + 1.0, v + 0.55, 0.7, 1.45); box_uv(B, M['tracteur'], u + 0.9, v - 0.5, u + 2.3, v + 0.5, 0.7, 1.15)        # capot (avant en +u)
    box_uv(B, M['cab'], u - 1.7, v - 0.95, u - 0.1, v + 0.95, 1.4, 3.0); box_uv(B, M['verre'], u - 1.68, v - 0.97, u - 0.12, v + 0.97, 1.75, 2.85)
    box_uv(B, M['tracteur'], u - 1.8, v - 0.97, u, v + 0.97, 2.95, 3.1); cyl(B, M['galva'], P(u + 0.6, v, 1.45), P(u + 0.6, v, 2.0), 0.05, 6)
    for (du, r, sy) in ((-1.0, 0.82, 1), (-1.0, 0.82, -1), (1.6, 0.52, 1), (1.6, 0.52, -1)):
        yv = -v + sy * (1.05 if du < 0 else 0.85); cyl(B, M['pneu'], (u + du, yv - 0.17, r), (u + du, yv + 0.17, r), r, 20); cyl(B, M['jante'], (u + du, yv - 0.18, r), (u + du, yv + 0.18, r), r * 0.5, 12)
    B.finish()
    Bt = Builder('remorque'); ur = u - 4.4                                   # remorque reculée perpendiculairement au mur, arrière à 48,8 m (juste après la rampe de seuil de la porte fourrage)
    box_uv(Bt, M['galva'], ur - 2.6, v - 1.1, ur + 2.6, v + 1.1, 0.8, 0.95)
    for dd in (-2.5, 2.5): cyl(Bt, M['galva'], P(ur + dd, v - 1.1, 0.95), P(ur + dd, v - 1.1, 1.35), 0.04, 5); cyl(Bt, M['galva'], P(ur + dd, v + 1.1, 0.95), P(ur + dd, v + 1.1, 1.35), 0.04, 5)
    for (du, sy) in ((-1.4, 1), (-1.4, -1), (1.4, 1), (1.4, -1)): yv = -v + sy * 1.2; cyl(Bt, M['pneu'], (ur + du, yv - 0.15, 0.5), (ur + du, yv + 0.15, 0.5), 0.5, 16)
    cyl(Bt, M['galva'], P(ur + 2.6, v, 0.85), P(u - 1.8, v, 0.85), 0.05, 6)            # timon
    for (du, dv, lv) in ((-1.5, -0.55, 0), (-1.5, 0.55, 0), (0.0, -0.55, 0), (0.0, 0.55, 0), (1.5, -0.55, 0), (1.5, 0.55, 0), (-0.75, 0.0, 1), (0.75, 0.0, 1)):
        z = 0.95 + 0.7 + lv * 1.2
        if foin_actif(): FO.balle_ronde(BH_EXT, M, random.Random(int(du * 10) + lv * 3 + 5), ur + du, v + dv, z - 0.66, R=0.66, L=1.2, axe='v', seed=int(du * 10) + lv, filet=bool((du > 0) ^ (lv == 1)))
        else: cyl(Bt, M['foin'], P(ur + du, v + dv - 0.6, z), P(ur + du, v + dv + 0.6, z), 0.68, 14)
    Bt.finish()


# ----------------------------------------------------------------------------------------------------------------------------------- arbres
def arbres(B, M, rnd):
    pts = [(59.0, 1.0), (59.0, 8.0), (2.0, 19.5), (3.5, 17.0), (31.0, 1.2), (36.0, 1.5), (41, 1.0), (22.0, 1.0)]
    for (u, v) in pts:
        h = rnd.uniform(5.5, 8.0); cyl(B, M['sombre'], P(u, v, 0), P(u, v, h * 0.55), 0.22, 8, 0.12)
        for k in range(5):
            cu = u + rnd.uniform(-1.4, 1.4); cv = v + rnd.uniform(-1.4, 1.4); cz = h * rnd.uniform(0.6, 0.9); r = rnd.uniform(1.4, 2.2)
            ellipsoid(B, M['bache'] if False else M['feuillage'], (cu, -cv, cz), r, r, r * 0.85, 7, 12)


# ----------------------------------------------------------------------------------------------------------------------------------- peuplement extérieur
def peuplement_ext(M, rnd):
    NA = SA.D['niches']
    PD = SA.PADDOCK
    cows = [(53.6, 28.0, 0.5, 'debout'), (55.5, 35.0, -2.6, 'basse'), (57.2, 30.0, 2.4, 'debout'), (52.5, 41.0, 1.0, 'marche'), (58.0, 44.5, 3.5, 'couchee'), (55.0, 23.8, 0.2, 'basse'), (52.4, 34.2, 3.0, 'debout')]
    for (u, v, th, pose) in cows: vache_obj(M, rnd, u, v, th, pose)
    # vaches dans le couloir clôturé sud-est
    vache_obj(M, rnd, 49.0, 50.4, -math.pi / 2, 'marche'); vache_obj(M, rnd, 49.0, 47.2, -math.pi / 2 + 0.1, 'marche')       # au milieu du couloir (u 46,8-50), loin du seuil (rampe jusqu'à u = 48,3)
    # vache à la porte du passage 2 (sort librement)
    vache_obj(M, rnd, 49.2, 24.9, 0.0, 'marche')
    # près de l'abreuvoir
    vache_obj(M, rnd, 54.0, 29.0 + 1.5, -math.pi / 2, 'basse')
    # humains
    if backend_vaches() not in ('lib', '3d'): humain('eleveur', 'travail_penche', NA['u0'] + 2 * NA['pas'] + 0.8, NA['v'] + 0.78, (0, 1), 1)                                      # biberon au veau de la 3e niche
    humain('conducteur_camion', 'tablette', 17.5, 56.0, (-1, 0), 0)
    humain('technicienne', 'tuyau', 8.9, 55.6, (-0.4, -1), 1, dict(), 0.0)
    humain('eleveur', 'marche', 47.6, 56.3, (0, -1), 1) if False else None
    humain('ouvrier_agricole', 'brouette', 52.5, 49.2, (-1, 0), 1)
    humain('eleveur', 'marche', 47.9, 44.6 + 1.0, (0, 1), 2)
    humain('ouvrier_agricole', 'debout', 49.6, 15.9, (0, -1), 0)


# ----------------------------------------------------------------------------------------------------------------------------------- scène EXT
def construire_ext(M, rnd, avec_humains=True):
    global B_static, BH_EXT
    B_static = Builder('ext')
    if os.environ.get('WSE_FOIN', '1') != '0': BH_EXT = FO.BuilderSansRecalc('foin_ext'); FO.creer_matieres(M)
    B = B_static
    herbe_et_sols(B, M); cloture_paddock(B, M); silos_ext(B, M); hangar_ext(B, M); fosse_ext(B, M); batiment_ext(B, M); aile_ext(B, M); arbres(B, M, rnd)
    niches_ext(M, rnd)
    # sol de l'étable visible par les portes + dalle de la salle de traite
    box_uv(B, M['beton'], IN['u0'], IN['v0'], IN['u1'], IN['v1'], 0.0, 0.06)
    for (a, b) in SA.CP: box_uv(B, M['beton_clair'], IN['u0'], a, IN['u1'], b, 0.06, 0.07)
    # barrière / auvent de la porte nord-est : tas de fourrage devant la porte fourrage
    for (a, b, c) in ((47.4, 14.8, 0.0), (47.9, 11.8, 0.0)):
        pass
    # tas de balles de paille contre le mur sud
    for (du, dv, lv) in ((0, 0, 0), (1.4, 0, 0), (2.8, 0, 0), (0.7, 0, 1), (2.1, 0, 1)):
        cyl(B, M['paille'], P(36.0 + du, 56.6 + dv, 0.7 + lv * 1.3), P(36.0 + du, 57.6 + dv, 0.7 + lv * 1.3), 0.68, 12) if False else None
    B.finish()
    tracteur_remorque(M, *SA.D['tracteur'][1:3])
    camion_citerne(M, SA.D['camion'][1], SA.D['camion'][2], 1.0)
    # flexible de lait : prise (7,6 ; 53,5) -> camion (arrière à u = 9,2)
    Bf = Builder('flexible'); pu, pv, pz = SA.D['port_lait']; pts = [(pu, pv + 0.5, pz), (pu + 0.1, pv + 1.4, 0.7), (pu + 0.9, pv + 1.8, 0.25), (pu + 1.4, pv + 1.9, 0.18), (pu + 1.5, pv + 1.7, 0.8), (9.15, 55.0, 0.95)]
    for (a, b) in zip(pts[:-1], pts[1:]): cyl(Bf, M['sombre'], P(*a), P(*b), 0.055, 7)
    Bf.finish()
    if BH_EXT is not None: BH_EXT.finish()
    peuplement_ext(M, rnd)


def rendu_profondeur(sc, chemin):
    """Profondeur caméra (m) de chaque pixel, par un rendu 1 échantillon avec un matériau d'émission « View Z Depth » (inf si vide)."""
    import numpy as np
    mat = bpy.data.materials.new('zdepth'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    cd = nt.nodes.new('ShaderNodeCameraData'); em = nt.nodes.new('ShaderNodeEmission'); so = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(cd.outputs['View Z Depth'], em.inputs['Color']); nt.links.new(em.outputs[0], so.inputs['Surface'])
    vl = bpy.context.view_layer; vl.material_override = mat
    caches = [ob for ob in bpy.data.objects if ob.get('fantome')]
    for ob in caches: ob.hide_render = True                                                    # murs fantômes : translucides, ne cachent pas les vaches
    sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.filter_width = 0.01
    sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'
    ims = sc.render.image_settings; ims.file_format = 'OPEN_EXR'; ims.color_depth = '32'; ims.color_mode = 'RGBA'
    sc.render.filepath = chemin; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(chemin); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[::-1]; d = np.where(px[..., 3] > 0.5, px[..., 0], np.inf).astype(np.float32)
    vl.material_override = None
    for ob in caches: ob.hide_render = False
    return d


def ajouter_vaches_lib(sc, co, cp, res, pct, zone, out):
    """Composition des sprites vaches_v3 (profondeur pour les occlusions) sur le rendu `out` (RGBA)."""
    import numpy as np
    from PIL import Image
    from bpy_extras.object_utils import world_to_camera_view
    import vaches_sprites as VS
    t0 = time.time(); tmp = out.replace('.png', '_prof.exr')
    depth = rendu_profondeur(sc, tmp); os.remove(tmp)
    img = np.asarray(Image.open(out).convert('RGBA')).astype(np.float32) / 255.0
    H, W = depth.shape; assert img.shape[:2] == depth.shape, (img.shape, depth.shape)
    Wr, Hr = res[0] * pct / 100.0, res[1] * pct / 100.0; ox = oy = 0
    if zone: ox, oy = round(zone[0] * Wr), round(zone[1] * Hr)
    inv = co.matrix_world.inverted()
    def proj(u, v, z):
        pt = Vector((u, -v, z)); r = world_to_camera_view(sc, co, pt); lc = inv @ pt
        return r.x * Wr - ox, (1 - r.y) * Hr - oy, -lc.z
    ppm = Wr / cp['ortho_scale']
    VS.composer(img, depth, COWS, proj, ppm)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(out)
    print('vaches (sprites) composees en %.0f s' % (time.time() - t0))


def grade(chemin):
    """Étalonnage doux (lumière chaude type Anno) : courbe en S légère, balance chaude, saturation +12 %. L'alpha est conservé."""
    import numpy as np
    from PIL import Image
    im = Image.open(chemin).convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255.0; rgb = a[..., :3]
    rgb = rgb * np.array([1.045, 1.0, 0.93], np.float32)
    lum = (rgb * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True); rgb = lum + (rgb - lum) * 1.14
    rgb = np.clip(rgb, 0, 1); rgb = rgb + 0.30 * (rgb * rgb * (3 - 2 * rgb) - rgb)
    a[..., :3] = np.clip(rgb, 0, 1); Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA').save(chemin)


# ----------------------------------------------------------------------------------------------------------------------------------- principal
def principal():
    global ROBES
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['ext', 'int']); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--pct', type=int, default=100)
    ap.add_argument('--zone', default=None); ap.add_argument('--out', default=None); ap.add_argument('--seed', type=int, default=5); ap.add_argument('--nohumains', action='store_true')
    ap.add_argument('--intmod', default='blender_laiterie_int_v11'); ap.add_argument('--sun', type=float, default=None); ap.add_argument('--sky', type=float, default=None)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t0 = time.time(); rnd = random.Random(a.seed)
    if a.mode == 'ext': cam_game = SA._camera_ext(); res = (1024, 640); sun, sky = 1.25, 0.20
    else: cam_game = SA.cam_int(); res = (1440, 720); sun, sky = 1.2, 0.30
    sun = a.sun if a.sun is not None else sun; sky = a.sky if a.sky is not None else sky
    cp = L.cam_depuis_gabarit(cam_game, res)
    sc, co = BC.preparer_scene(cp, echantillons=a.samples, force_soleil=sun, force_ciel=sky)
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    err = L.caler(sc, co, cam_game, res); print('calage camera : ecart max %.3f px' % err); assert err < 0.5, err
    BH._MATS.clear(); M = L.mats(); ROBES = [M['holstein'], M['holstein_noire'], M['holstein_blanche'], M['pie_rousse'], M['rousse_foncee']]
    if a.mode == 'ext': construire_ext(M, rnd, not a.nohumains)
    else:
        import importlib; LI = importlib.import_module(a.intmod); LI.construire_int(sys.modules[__name__], M, rnd, not a.nohumains)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.color = (1.0, 0.92, 0.78)
    sc.cycles.samples = a.samples; sc.render.resolution_percentage = a.pct
    out = a.out or os.path.join(HERE, 'travail', 'v8', 'blender', 'laiterie_%s.png' % a.mode)
    print('scene construite en %.0f s : %d vaches, %d humains' % (time.time() - t0, len(COWS), len(HUMAINS)))
    zone = tuple(float(x) for x in a.zone.split(',')) if a.zone else None
    if backend_vaches() == '3d' and COWS:
        import vaches_3d; os.environ['WSE_MODE'] = a.mode; t3 = time.time(); V3 = vaches_3d.Vaches3D(); st3 = V3.peupler(COWS); print('vaches 3D en scene (%.0f s) : %s' % (time.time() - t3, st3)); STATS3D.update(st3)
    if os.environ.get('WSE_ILOTS'):                                      # contrôle 3D : îlots de maillage par vache (pièces flottantes), puis arrêt sans rendu
        import ilots_vaches_3d; ilots_vaches_3d.analyser(sortie=os.environ['WSE_ILOTS']); sys.exit(0)
    if os.environ.get('WSE_COUCHE_VACHES') == '1':                      # contrôle : rendu RGBA de la seule couche vaches 3D (composantes connexes, lèvres flottantes)
        col_v = bpy.data.collections.get('vaches3d')
        gardes = set(col_v.all_objects) if col_v else set()
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH', 'CURVE', 'SURFACE', 'FONT') and ob not in gardes: ob.hide_render = True
        print('couche vaches seule : %d objets gardés' % len(gardes))
    BC.rendre(sc, out, zone=zone)
    if backend_vaches() == 'lib' and COWS: ajouter_vaches_lib(sc, co, cp, res, a.pct, zone, out)
    grade(out)
    json.dump(dict(mode=a.mode, vaches=COWS, humains=HUMAINS, camera=res, backend=backend_vaches(), lisses=[[list(p), list(q)] for (p, q) in getattr(sys.modules.get(a.intmod), 'RAILS', [])], ouvertures=OUV_LOG, vaches3d=STATS3D), open(out.replace('.png', '_meta.json'), 'w'))
    print('rendu en %.0f s -> %s' % (time.time() - t0, out))


if __name__ == '__main__':
    principal()
