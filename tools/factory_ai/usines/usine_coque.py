#!/usr/bin/env python3
"""Coque d'une usine f2 (hall + annexe + quai surélevé + sol de parcelle), lue dans le PLAN. Même bâtiment dehors et dedans :
mode 'ext' = bâtiment fermé ; mode 'int' = coupe isométrique (toit et murs +u / +v ôtés au-dessus du soubassement de 0,5 m ; encadrements de portes conservés)."""
import math
import usine_commun as C
from usine_commun import FZ, CX, CY
import blender_guichets_lib as L

SILL = 0.5      # soubassement de la coupe


def mats(S):
    """Matériaux de la coque selon la palette du plan."""
    p = S.plan['palette']; m = S.mats
    m['beton'] = L.concrete('#b4b0a6', 0.14, 0.88, name='beton_mur'); m['socle'] = L.concrete(p.get('socle', '#9c998f'), 0.16, 0.9, name='socle')
    m['brique'] = C.brique(p['brique1'], p['brique2'], p.get('mortier', '#cdc4b0'), name='brique_mur')
    m['crepi'] = C.crepi(p.get('crepi', '#e6dcc3'), 0.38)
    m['tole'] = C.tole_nervuree(p['bardage'], 0.25, patine=0.32)
    m['tole2'] = C.tole_nervuree(p.get('bardage2', p['bardage']), 0.25, patine=0.28, name='tole2')
    m['toit'] = C.toit_joint(p['toit'], 0.62, 'X', 0.35)
    m['toit_plat'] = L.paint('#6f7478', 0.8, bev=0, name='toit_plat')
    m['int_mur'] = L.paint(p.get('mur_int', '#dcd9d0'), 0.8, bev=0.01, name='mur_int'); m['dado'] = L.paint(p.get('dado', '#3d6f94'), 0.55, bev=0.01, name='dado')
    m['cadre'] = L.paint(p.get('cadre', '#3b4046'), 0.5, metal=0.5, bev=0.01, name='cadre'); m['acier'] = L.metal('#9aa0a6', 0.34, 0.01, name='acier')
    m['acier_fonce'] = L.paint('#2e3236', 0.55, metal=0.6, bev=0.01, name='acier_f'); m['inox'] = L.metal('#c5c9cc', 0.24, 0.006, name='inox')
    m['accent'] = L.paint(p['accent'], 0.45, metal=0.0, coat=0.3, bev=0.012, name='accent'); m['accent2'] = L.paint(p.get('accent2', '#d6a31b'), 0.45, bev=0.012, name='accent2')
    m['jaune'] = L.paint('#e8b81a', 0.5, coat=0.2, bev=0.01, name='jaune_secu'); m['noir'] = L.paint('#1b1d20', 0.7, bev=0.01, name='noir'); m['caoutchouc'] = L.paint('#17181a', 0.92, bev=0.02, name='caoutchouc')
    m['rouge'] = L.paint('#b32a22', 0.5, coat=0.3, bev=0.01, name='rouge'); m['vert_secu'] = L.paint('#1f8a4c', 0.5, bev=0.005, name='vert_secu'); m['bleu_secu'] = L.paint('#1f5fae', 0.5, bev=0.005, name='bleu_secu')
    m['blanc'] = L.paint('#f1efe8', 0.55, bev=0.008, name='blanc'); m['gris'] = L.paint('#8a8f93', 0.6, bev=0.01, name='gris')
    m['verre'] = C.vitre_ext() if S.passe != 'emission' else C.glow('#ffd28a', 3.2)
    m['glow_lampe'] = C.glow('#ffe3ae', 7.0); m['glow_rouge'] = C.glow('#ff2a1a', 6.0); m['glow_vert'] = C.glow('#2cff7a', 6.0); m['glow_ambre'] = C.glow('#ffa21a', 7.0); m['glow_four'] = C.glow('#ff7a1a', 9.0)
    m['asphalte'] = L.asphalt('#3d3f44'); m['dalle'] = L.concrete('#a9a69c', 0.13, 0.86, joints=3.75, name='dalle_quai'); m['dalle_s'] = L.concrete('#8f8c83', 0.2, 0.9, joints=3.75, name='dalle_sale')
    m['gazon'] = L.pelouse('#5b8a38', '#7aa046'); m['gravier'] = L.gravier('#a39a88'); m['epoxy'] = C.epoxy(p.get('sol_int', '#8f9a90'), 0.12, 3.0)
    m['marq_jaune'] = L.paint('#e8c21a', 0.7, bev=0, spec=0.2, name='marq_jaune'); m['marq_blanc'] = L.paint('#ecebe4', 0.7, bev=0, spec=0.2, name='marq_blanc')
    m['marq_vert'] = L.paint('#2a9a58', 0.7, bev=0, spec=0.2, name='marq_vert'); m['marq_rouge'] = L.paint('#b22b24', 0.7, bev=0, spec=0.2, name='marq_rouge')
    m['huile'] = L.paint('#16181a', 0.16, bev=0, spec=0.9, name='huile'); m['bois'] = C.bois_palette('#b58a55'); m['carton'] = L.paint('#b98d58', 0.85, bev=0.006, name='carton')
    m['feuille'] = L.paint('#4f7a35', 0.85, bev=0, spec=0.1, name='feuillage'); m['feuille2'] = L.paint('#6d9442', 0.85, bev=0, spec=0.1, name='feuillage2'); m['tronc'] = L.paint('#5a4330', 0.9, bev=0, name='tronc')
    m['film'] = C.film_etirable()
    return m


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Sol de la parcelle (plat, sans épaisseur)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def sol(S):
    m = S.mats; PU, PV = C.PARC
    S.bx(m['asphalte'], 0, PU, 0, PV, -0.001, 0.0)                              # sol de base : plan sans épaisseur (la boîte de 1 mm est sous z = 0)
    # aire de manoeuvre en béton devant les quais (dalle sale devant les portes, propre plus loin)
    S.poly(m['dalle'], [(10.8, 0.5), (PU, 0.5), (PU, 7.5), (10.8, 7.5)], 0.0, 0.004)
    S.poly(m['dalle_s'], [(10.8, 0.9), (13.4, 0.9), (13.4, 6.9), (10.8, 6.9)], 0.004, 0.006)           # zone d'attaque des roues, plus sombre (traces de roues)
    # caniveau le long du quai
    S.bx(m['acier_fonce'], 11.0, 11.25, 0.55, 7.2, 0.0, 0.012)
    # bordures et gazon : coin avant-gauche, bande arrière droite, coin avant-droit
    S.poly(m['gazon'], [(0.0, 9.6), (4.0, 9.6), (4.0, 10.0), (0.0, 10.0)], 0.0, 0.01)
    S.poly(m['gazon'], [(11.6, 0.0), (PU, 0.0), (PU, 0.5), (11.6, 0.5)], 0.0, 0.01)
    S.poly(m['gazon'], [(16.6, 9.2), (PU, 9.2), (PU, PV), (16.6, PV)], 0.0, 0.01)
    S.bx(m['socle'], 0.0, 4.0, 9.56, 9.62, 0.0, 0.07); S.bx(m['socle'], 16.6, PU, 9.16, 9.22, 0.0, 0.07)       # bordurettes
    # parking : une place le long de u (voiture de 4 m), cheminement piéton protégé le long du hall
    pk = S.plan.get('parking', (11.6, 15.8, 8.0, 9.95))
    S.bx(m['marq_blanc'], pk[0], pk[1], pk[2], pk[2] + 0.08, 0.0, 0.007); S.bx(m['marq_blanc'], pk[0], pk[1], pk[3] - 0.08, pk[3], 0.0, 0.007); S.bx(m['marq_blanc'], pk[0], pk[0] + 0.08, pk[2], pk[3], 0.0, 0.007)
    # marquage de quai : chevrons jaunes devant chaque porte, bandes d'interdiction de stationner
    for dv in (S.plan['portes_quai'][0]['v'], S.plan['portes_quai'][1]['v']):
        S.bx(m['marq_jaune'], 10.95, 11.05, dv - 1.4, dv + 1.4, 0.0, 0.008)
    S.bx(m['marq_jaune'], 11.6, 11.75, 0.7, 7.1, 0.0, 0.008)
    # taches d'huile et poussière sur l'aire (états : sale devant le quai)
    S.B.sph(m['huile'], S.w(12.1, 2.4, 0.003), 0.75, 0.5, 0.004, seg=14, rings=2, zmin=0.0, zmax=1.0)
    S.B.sph(m['huile'], S.w(12.6, 5.9, 0.003), 0.5, 0.65, 0.004, seg=14, rings=2, zmin=0.0, zmax=1.0)
    S.B.sph(m['huile'], S.w(12.6, 9.0, 0.003), 0.3, 0.3, 0.004, seg=12, rings=2, zmin=0.0, zmax=1.0)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Murs à ouvertures
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def _segments(a0, a1, ouvs):
    """Découpe [a0, a1] autour des ouvertures (a, b, za, zb) ; renvoie (segments pleins pleine hauteur, ouvertures triées)."""
    ouvs = sorted(ouvs, key=lambda o: o[0]); segs = []; cur = a0
    for (a, b, za, zb) in ouvs:
        if a > cur: segs.append((cur, a))
        cur = max(cur, b)
    if cur < a1: segs.append((cur, a1))
    return segs, ouvs


def mur(S, axe, c, a0, a1, z0, z1, ouvs, ext_dir, outer, inner, th=0.3, cut_h=None, ouvrir=True):
    """Mur plein selon l'axe 'u' (le mur court le long de u à v = c) ou 'v' (court le long de v à u = c). Épaisseur th du côté intérieur à partir de c, parement extérieur `outer` (0,06 m) côté ext_dir (+1/-1).
    ouvs : (a, b, za, zb) en coordonnées absolues ; cut_h : hauteur maxi (coupe : mur ôté au-dessus)."""
    zt = z1 if cut_h is None else min(z1, z0 + cut_h)
    segs, ouvs = _segments(a0, a1, ouvs)
    def box(mat, p0, p1, q0, q1, za, zb):
        if axe == 'u': S.bx(mat, p0, p1, q0, q1, za, zb)
        else: S.bx(mat, q0, q1, p0, p1, za, zb)
    inn0, inn1 = (c - th, c) if ext_dir > 0 else (c, c + th)
    out0, out1 = (c, c + 0.06) if ext_dir > 0 else (c - 0.06, c)
    for (p0, p1) in segs:
        box(inner, p0, p1, inn0, inn1, z0, zt); box(outer, p0, p1, out0, out1, z0, zt)
    for (a, b, za, zb) in ouvs:
        if zb < zt:    # linteau au-dessus de l'ouverture
            box(inner, a, b, inn0, inn1, zb, zt); box(outer, a, b, out0, out1, zb, zt)
        if za > z0:    # allège sous l'ouverture
            box(inner, a, b, inn0, inn1, z0, min(za, zt)); box(outer, a, b, out0, out1, z0, min(za, zt))


def fenetre(S, axe, c, a, b, za, zb, ext_dir, sens=1.0):
    """Fenêtre à cadre acier et vitrage (vitre = glow en passe d'émission)."""
    m = S.mats
    def box(mat, p0, p1, q0, q1, z0, z1):
        if axe == 'u': S.bx(mat, p0, p1, q0, q1, z0, z1)
        else: S.bx(mat, q0, q1, p0, p1, z0, z1)
    q0, q1 = (c - 0.12, c + 0.1) if ext_dir > 0 else (c - 0.1, c + 0.12)
    ve0, ve1 = (c + 0.02, c + 0.05) if ext_dir > 0 else (c - 0.05, c - 0.02)
    box(m['verre'], a, b, ve0, ve1, za, zb)
    f = 0.06
    for (p0, p1, z0, z1) in ((a - f, b + f, za - f, za), (a - f, b + f, zb, zb + f)):
        box(m['cadre'], p0, p1, c - 0.02 if ext_dir > 0 else c - 0.06, c + 0.06 if ext_dir > 0 else c + 0.02, z0, z1)
    for p in (a - f, b):
        box(m['cadre'], p, p + f, c - 0.02 if ext_dir > 0 else c - 0.06, c + 0.06 if ext_dir > 0 else c + 0.02, za - f, zb + f)
    n = max(1, int((b - a) / 0.9))
    for k in range(1, n): box(m['cadre'], a + (b - a) * k / n - 0.02, a + (b - a) * k / n + 0.02, c - 0.02 if ext_dir > 0 else c - 0.06, c + 0.06 if ext_dir > 0 else c + 0.02, za, zb)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Portes
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def porte_quai(S, v, w=2.6, h=2.8, ouverte=True, ident='D', cut=False):
    """Porte sectionnelle de quai sur la face +u du hall (u = hall.u1) : encadrement, porte relevée, abri d'étanchéité, butoirs, niveleur, feu de quai."""
    m = S.mats; hl = S.plan['hall']; u = hl['u1']; z0 = FZ
    # encadrement acier
    S.bx(m['cadre'], u - 0.05, u + 0.1, v - w / 2 - 0.12, v - w / 2, z0, z0 + h + 0.12); S.bx(m['cadre'], u - 0.05, u + 0.1, v + w / 2, v + w / 2 + 0.12, z0, z0 + h + 0.12)
    S.bx(m['cadre'], u - 0.05, u + 0.1, v - w / 2 - 0.12, v + w / 2 + 0.12, z0 + h, z0 + h + 0.14)
    # porte : panneaux relevés (rail + rouleau visible sous le linteau) ou fermée
    if ouverte:
        S.bx(m['acier_fonce'], u - 0.35, u - 0.05, v - w / 2, v + w / 2, z0 + h - 0.12, z0 + h + 0.0)
        S.bx(m['blanc'], u - 0.30, u - 0.12, v - w / 2 + 0.02, v + w / 2 - 0.02, z0 + h - 0.45, z0 + h - 0.12)
        for sd in (-1, 1): S.bx(m['acier'], u - 0.30, u - 0.12, v + sd * (w / 2 - 0.04) - 0.02, v + sd * (w / 2 - 0.04) + 0.02, z0 + 0.1, z0 + h)
    else:
        for k in range(4): S.bx(m['blanc'], u - 0.12, u - 0.02, v - w / 2, v + w / 2, z0 + k * h / 4 + 0.01, z0 + (k + 1) * h / 4 - 0.01)
    # abri d'étanchéité : joues noires et auvent (ôtés en coupe : ils masqueraient le quai)
    if not cut:
      for sd in (-1, 1): S.bx(m['caoutchouc'], u + 0.1, u + 0.42, v + sd * (w / 2 + 0.06) - (0.0 if sd > 0 else 0.22), v + sd * (w / 2 + 0.06) + (0.22 if sd > 0 else 0.0), z0 + 0.1, z0 + h)
      S.bx(m['caoutchouc'], u + 0.1, u + 0.42, v - w / 2 - 0.16, v + w / 2 + 0.16, z0 + h, z0 + h + 0.22)
    # butoirs en caoutchouc au bas de la porte, niveleur (plaque de 2,1 m de large) et rampe de bordure
    for sd in (-1, 1): S.bx(m['caoutchouc'], u + 0.0, u + 0.22, v + sd * (w / 2 - 0.1) - 0.1, v + sd * (w / 2 - 0.1) + 0.1, z0 - 0.35, z0 - 0.08)
    S.bx(m['acier'], u + 0.0, u + 0.34, v - 1.0, v + 1.0, z0 - 0.04, z0 + 0.0); S.bx(m['jaune'], u + 0.3, u + 0.34, v - 1.0, v + 1.0, z0 - 0.04, z0 + 0.0)
    # feu de quai (rouge / vert) au-dessus de la porte et potence d'éclairage (fixés au mur : absents en coupe)
    if not cut:
        S.bx(m['noir'], u + 0.1, u + 0.2, v - 0.14, v + 0.14, z0 + h + 0.32, z0 + h + 0.76)
        S.bx(m['glow_rouge'] if ouverte is False else m['glow_vert'], u + 0.2, u + 0.23, v - 0.07, v + 0.07, z0 + h + 0.58, z0 + h + 0.7)
        S.bx(m['glow_rouge'] if ouverte else m['glow_vert'], u + 0.2, u + 0.23, v - 0.07, v + 0.07, z0 + h + 0.42, z0 + h + 0.54)
        S.tube_uv(m['acier_fonce'], [(u + 0.12, v + w / 2 + 0.35, z0 + h - 0.1), (u + 0.5, v + w / 2 + 0.35, z0 + h + 0.35), (u + 0.9, v + w / 2 + 0.3, z0 + h + 0.2)], 0.025)
        S.bx(m['glow_lampe'], u + 0.82, u + 1.02, v + w / 2 + 0.22, v + w / 2 + 0.38, z0 + h + 0.12, z0 + h + 0.2)
    S.reg(ident, 'porte_quai', u, v, z0, 0, raison='porte sectionnelle de quai (2,6 x 2,8 m) : réception ou expédition', largeur=w, face='+u', visible_ext=True, visible_int=True)


def porte_pieton(S, axe, c, p, ext_dir, w=0.95, h=2.15, z0=FZ, ouverte=True, vert=False, ident='P', col='accent2', visible_int=True):
    """Porte piéton avec encadrement, poignée, seuil, plaque pictogramme. axe 'u' : la porte est dans un mur qui court selon u (à v = c, centre u = p)."""
    m = S.mats
    def box(mat, a0, a1, q0, q1, za, zb):
        if axe == 'u': S.bx(mat, a0, a1, q0, q1, za, zb)
        else: S.bx(mat, q0, q1, a0, a1, za, zb)
    q0, q1 = (c - 0.06, c + 0.1) if ext_dir > 0 else (c - 0.1, c + 0.06)
    for sd in (-1, 1): box(m['cadre'], p + sd * (w / 2 + 0.07) - 0.035, p + sd * (w / 2 + 0.07) + 0.035, q0, q1, z0, z0 + h + 0.07)
    box(m['cadre'], p - w / 2 - 0.1, p + w / 2 + 0.1, q0, q1, z0 + h, z0 + h + 0.08)
    box(m['socle'], p - w / 2, p + w / 2, c - 0.06 if ext_dir > 0 else c - 0.1, c + 0.1 if ext_dir > 0 else c + 0.06, z0 - 0.02, z0 + 0.02)
    if ouverte:   # vantail ouvert à 80° vers l'extérieur : jour dans l'ouverture
        t0 = c if ext_dir > 0 else c
        for k in range(1):
            if axe == 'u': S.bx(m[col] if col in m else m['accent2'], p - w / 2, p - w / 2 + 0.05, c + (0.0 if ext_dir > 0 else -w), c + (w if ext_dir > 0 else 0.0), z0 + 0.02, z0 + h)
            else: S.bx(m[col] if col in m else m['accent2'], c + (0.0 if ext_dir > 0 else -w), c + (w if ext_dir > 0 else 0.0), p - w / 2, p - w / 2 + 0.05, z0 + 0.02, z0 + h)
        # intérieur : plancher + éclairage visible dans l'ouverture
        box(m['glow_lampe'] if S.passe == 'emission' else m['int_mur'], p - w / 2 + 0.02, p + w / 2 - 0.02, c - 0.2 if ext_dir > 0 else c + 0.0, c - 0.02 if ext_dir > 0 else c + 0.2, z0 + 0.02, z0 + h)
    else:
        box(m[col] if col in m else m['accent2'], p - w / 2, p + w / 2, c - 0.0 if ext_dir > 0 else c - 0.04, c + 0.04 if ext_dir > 0 else c + 0.0, z0 + 0.02, z0 + h)
        hx = p + w / 2 - 0.12
        box(m['inox'], hx, hx + 0.03, c + (0.04 if ext_dir > 0 else -0.09), c + (0.09 if ext_dir > 0 else -0.04), z0 + 1.0, z0 + 1.1)
    if vert:   # signalétique issue de secours : plaque verte (pictogramme) au-dessus
        box(m['vert_secu'], p - 0.3, p + 0.3, c + (0.06 if ext_dir > 0 else -0.1), c + (0.1 if ext_dir > 0 else -0.06), z0 + h + 0.18, z0 + h + 0.5)
        box(m['glow_vert'] if True else m['blanc'], p - 0.06, p + 0.06, c + (0.1 if ext_dir > 0 else -0.12), c + (0.12 if ext_dir > 0 else -0.1), z0 + h + 0.24, z0 + h + 0.44)
    S.reg(ident, 'porte_pieton', (c if axe == 'v' else p), (p if axe == 'v' else c), z0, 0, raison='porte piéton (0,95 x 2,15 m)' + (' / issue de secours' if vert else ''), largeur=w, face='+u' if (axe == 'v' and ext_dir > 0) else '+v', visible_ext=ext_dir > 0, visible_int=visible_int)


def escalier(S, u0, v0, axe_marche='u', sens=1, n=7, larg=1.2, haut=FZ, long_marche=0.3, ident='esc'):
    """Escalier extérieur de n marches vers le plancher (haut m) avec garde-corps latéral. (u0, v0) = pied de la 1re marche, la marche monte dans le sens `sens` de l'axe_marche."""
    m = S.mats; hmar = haut / n
    for k in range(n):
        a0 = k * long_marche
        if axe_marche == 'u':
            ua, ub = (u0 + sens * a0, u0 + sens * (a0 + long_marche)); S.bx(m['acier'], min(ua, ub), max(ua, ub), v0, v0 + larg, 0.0, hmar * (n - k))
        else:
            va, vb = (v0 + sens * a0, v0 + sens * (a0 + long_marche)); S.bx(m['acier'], u0, u0 + larg, min(va, vb), max(va, vb), 0.0, hmar * (n - k))
    # garde-corps (main courante + montants) du côté libre
    for k in range(n + 1):
        a = k * long_marche
        if axe_marche == 'u':
            uu = u0 + sens * a; S.bx(m['jaune'], uu - 0.02, uu + 0.02, v0 + larg - 0.03, v0 + larg + 0.01, hmar * (n - k) * 1.0, hmar * (n - k) + 0.95)
        else:
            vv = v0 + sens * a; S.bx(m['jaune'], u0 + larg - 0.03, u0 + larg + 0.01, vv - 0.02, vv + 0.02, hmar * (n - k) * 1.0, hmar * (n - k) + 0.95)
    if axe_marche == 'u':
        pts = [(u0, v0 + larg - 0.01, hmar * n + 0.95), (u0 + sens * n * long_marche, v0 + larg - 0.01, 0.95)]
    else:
        pts = [(u0 + larg - 0.01, v0, hmar * n + 0.95), (u0 + larg - 0.01, v0 + sens * n * long_marche, 0.95)]
    S.tube_uv(m['jaune'], pts, 0.025, seg=6)
    S.reg(ident, 'escalier', u0, v0, 0.0, 0, raison='escalier extérieur (%d marches) vers la porte piéton' % n)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Hall, annexe, toit
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def coque(S):
    m = mats(S); pl = S.plan; hl = pl['hall']; an = pl['annexe']; cut = S.mode == 'int'
    sol(S)
    u0, u1, v0, v1 = hl['u0'], hl['u1'], hl['v0'], hl['v1']; eave = FZ + hl['eave']; ridge = FZ + hl['ridge']; th = hl.get('th', 0.3)
    # --- soubassement (quai surélevé) : hall + annexe ---------------------------------------------------------------------------------------------------
    S.bx(m['socle'], u0, u1, v0, v1, 0.0, FZ); S.bx(m['socle'], an['u0'], an['u1'], an['v0'], an['v1'], 0.0, FZ)
    S.bx(m['acier_fonce'], u1 - 0.0, u1 + 0.04, v0, v1, FZ - 0.14, FZ + 0.0)                      # cornière d'arête du quai
    S.bx(m['jaune'], u1 + 0.04, u1 + 0.1, v0 + 0.1, v1 - 0.1, FZ - 0.06, FZ + 0.0)
    S.bx(m['epoxy'], u0, u1, v0, v1, FZ, FZ + 0.01); S.bx(m['epoxy'], an['u0'], an['u1'], an['v0'], an['v1'], FZ, FZ + 0.01)
    # bornes jaunes de protection au coin du quai
    for (bu, bv) in ((u1 + 0.5, v0 + 0.25), (u1 + 0.5, v1 + 0.3), (an['u1'] + 0.25, an['v1'] + 0.25)):
        S.cyl_v(m['jaune'], bu, bv, 0.0, 0.95, 0.09, seg=12); S.cyl_v(m['marq_blanc'], bu, bv, 0.55, 0.65, 0.092, seg=12)
    # --- ouvertures --------------------------------------------------------------------------------------------------------------------------------------
    dq = pl['portes_quai']
    ou_u1 = [(d['v'] - d['w'] / 2, d['v'] + d['w'] / 2, FZ, FZ + d['h']) for d in dq]                # +u : portes de quai
    # fenêtres hautes : entre et autour des portes (ruban de claire-voie z 3,7 à 4,9)
    clair = []
    for (a, b) in ((v0 + 0.5, dq[0]['v'] - 1.0), (dq[0]['v'] + 1.0, dq[1]['v'] - 1.0), (dq[1]['v'] + 1.0, v1 - 0.4)):
        if b - a > 0.5: clair.append((a, b, FZ + 3.7, FZ + 4.9))
    ou_u1 += clair
    pv = pl['portes_pieton']
    ou_v1 = [(p['u'] - p['w'] / 2, p['u'] + p['w'] / 2, FZ, FZ + p['h']) for p in pv if p['face'] == '+v' and p['zone'] == 'hall']
    clair_v = [(a, b, FZ + 3.2, FZ + 4.6) for (a, b) in ((u0 + 0.5, an['u1'] - 0.2), (an['u1'] + 0.9, pv[1]['u'] - 1.0), (pv[1]['u'] + 1.0, u1 - 1.0)) if b - a > 0.6]
    ou_v1 += clair_v
    clair_u0 = [(v0 + 0.8, v0 + 2.6, FZ + 2.6, FZ + 4.4), (v0 + 3.2, v0 + 5.0, FZ + 2.6, FZ + 4.4)]
    clair_v0 = [(u0 + 1.2, u0 + 3.2, FZ + 2.6, FZ + 4.4), (u0 + 4.2, u0 + 6.2, FZ + 2.6, FZ + 4.4), (u0 + 7.2, u0 + 9.2, FZ + 2.6, FZ + 4.4)]
    ch = SILL if cut else None
    # --- murs du hall --------------------------------------------------------------------------------------------------------------------------------
    # base (brique) sur 1,4 m puis bardage ; on construit le parement en deux hauteurs
    def murs_hall():
        # +u (face quai) : visible, coupé en int
        mur(S, 'v', u1, v0, v1, FZ, eave, ou_u1, +1, m['tole'], m['int_mur'], th, cut_h=ch)
        # +v : coupé en int
        mur(S, 'u', v1, u0, u1, FZ, eave, ou_v1, +1, m['tole'], m['int_mur'], th, cut_h=ch)
        # -u et -v : murs du fond, hauteur complète dans les deux modes
        mur(S, 'v', u0, v0, v1, FZ, eave, [(a, b, za, zb) for (a, b, za, zb) in clair_u0], -1, m['tole'], m['int_mur'], th)
        mur(S, 'u', v0, u0, u1, FZ, eave, [(a, b, za, zb) for (a, b, za, zb) in clair_v0], -1, m['tole'], m['int_mur'], th)
    murs_hall()
    # bandeau de brique en bas du parement extérieur (z FZ..FZ+1.3), poteaux de façade, soubassement intérieur peint (dado)
    _bandeau_brique(S, hl, dq, cut)
    _poteaux(S, hl, cut, eave)
    _dado(S, hl, cut, dq, ou_v1)
    if not cut:   # en coupe, les parois +u et +v sont ôtées : leurs fenêtres aussi (pas de vitrage en lévitation)
        for (a, b, za, zb) in clair: fenetre(S, 'v', u1, a, b, za, zb, +1)
        for (a, b, za, zb) in clair_v: fenetre(S, 'u', v1, a, b, za, zb, +1)
    for (a, b, za, zb) in clair_u0: fenetre(S, 'v', u0, a, b, za, zb, -1)
    for (a, b, za, zb) in clair_v0: fenetre(S, 'u', v0, a, b, za, zb, -1)
    # --- portes ------------------------------------------------------------------------------------------------------------------------------------------
    for k, d in enumerate(dq): porte_quai(S, d['v'], d['w'], d['h'], ouverte=d.get('ouverte', True), ident=d['id'], cut=cut)
    for p in pv:
        if p['zone'] == 'hall' and p['face'] == '+v': porte_pieton(S, 'u', v1, p['u'], +1, p['w'], p['h'], FZ, p.get('ouverte', False), vert=p.get('issue', False), ident=p['id'], col='vert_secu' if p.get('issue') else 'accent2')
    # --- annexe (vestiaires / sas / bureau) ----------------------------------------------------------------------------------------------------------------
    ha = FZ + an['h']
    pa = pl['porte_annexe']; ou_a_u = [(pa['v'] - pa['w'] / 2, pa['v'] + pa['w'] / 2, FZ, FZ + pa['h'])]; fen_a_u = []
    ou_a_v = [(an['u0'] + 0.5, an['u0'] + 1.7, FZ + 0.9, FZ + 2.3), (an['u0'] + 2.1, an['u1'] - 0.5, FZ + 0.9, FZ + 2.3)]
    mur(S, 'v', an['u1'], an['v0'], an['v1'], FZ, ha, ou_a_u + fen_a_u, +1, m['crepi'], m['int_mur'], 0.25, cut_h=ch)
    mur(S, 'u', an['v1'], an['u0'], an['u1'], FZ, ha, ou_a_v, +1, m['crepi'], m['int_mur'], 0.25, cut_h=ch)
    mur(S, 'v', an['u0'], an['v0'], an['v1'], FZ, ha, [], -1, m['crepi'], m['int_mur'], 0.25)
    if not cut:
        for (a, b, za, zb) in fen_a_u: fenetre(S, 'v', an['u1'], a, b, za, zb, +1)
        for (a, b, za, zb) in ou_a_v: fenetre(S, 'u', an['v1'], a, b, za, zb, +1)
    porte_pieton(S, 'v', an['u1'], pa['v'], +1, pa['w'], pa['h'], FZ, pa.get('ouverte', True), ident=pa['id'], col='accent')
    escalier(S, an['u1'], pa['v'] - 0.6, 'u', +1, 7, 1.2, FZ, 0.3, 'esc_annexe')
    # auvent au-dessus de la porte d'annexe et bandeau de couleur de la marque (accent)
    S.bx(m['accent'], an['u1'] + 0.0, an['u1'] + 0.9, pa['v'] - 0.9, pa['v'] + 0.9, FZ + 2.35, FZ + 2.43)
    for sd in (-1, 1): S.bx(m['acier_fonce'], an['u1'] + 0.82, an['u1'] + 0.86, pa['v'] + sd * 0.85 - 0.02, pa['v'] + sd * 0.85 + 0.02, FZ + 0.1, FZ + 2.35)
    # annexe : toit plat (ext seulement) avec relevé d'acrotère et groupe de ventilation
    if not cut:
        S.bx(m['toit_plat'], an['u0'] - 0.05, an['u1'] + 0.1, an['v0'], an['v1'] + 0.1, ha, ha + 0.14)
        S.bx(m['crepi'], an['u0'] - 0.1, an['u1'] + 0.15, an['v1'] + 0.0, an['v1'] + 0.16, ha, ha + 0.4); S.bx(m['crepi'], an['u1'], an['u1'] + 0.16, an['v0'], an['v1'] + 0.16, ha, ha + 0.4)
        S.reg('clim_annexe', 'groupe_ventilation', 2.4, 8.3, ha + 0.14, 0, raison='ventilation vestiaires / bureau (équipement technique de toit)')
        with S.at(2.4, 8.3, ha + 0.14, 0):
            S.B.box(m['blanc'], -0.6, 0.6, -0.45, 0.45, 0.0, 0.55); S.B.cyl(m['acier_fonce'], (-0.3, 0, 0.55), (-0.3, 0, 0.6), 0.28, 0.28, 14); S.B.cyl(m['acier_fonce'], (0.3, 0, 0.55), (0.3, 0, 0.6), 0.28, 0.28, 14)
    # --- toit du hall (ext seulement) ----------------------------------------------------------------------------------------------------------------
    if not cut: toit(S, hl, eave, ridge)
    # bandeau de couleur (accent) au sommet du mur +u et +v : repère visuel du type d'usine
    for (axe, c, a0, a1) in (('v', u1, v0, v1), ('u', v1, u0, u1)):
        zt = eave - 0.5 if not cut else FZ + SILL
        if not cut:
            if axe == 'v': S.bx(m['accent'], c + 0.05, c + 0.11, a0 + 0.05, a1 - 0.05, eave - 0.9, eave - 0.45)
            else: S.bx(m['accent'], a0 + 0.05, a1 - 0.05, c + 0.05, c + 0.11, eave - 0.9, eave - 0.45)
    if cut:
        # coupe : tranche des murs avant (liseré de coupe) et cadres de portes conservés pleine hauteur
        for d in dq:
            for sd in (-1, 1): S.bx(m['cadre'], u1 - 0.05, u1 + 0.1, d['v'] + sd * (d['w'] / 2 + 0.06) - 0.06, d['v'] + sd * (d['w'] / 2 + 0.06) + 0.06, FZ + SILL, FZ + d['h'] + 0.12)
            S.bx(m['cadre'], u1 - 0.05, u1 + 0.1, d['v'] - d['w'] / 2 - 0.12, d['v'] + d['w'] / 2 + 0.12, FZ + d['h'], FZ + d['h'] + 0.14)
    return m


def _bandeau_brique(S, hl, dq, cut):
    """Parement de brique sur 1,3 m (en saillie de 4 cm) : face +u (hors portes), +v, et fonds."""
    m = S.mats; u0, u1, v0, v1 = hl['u0'], hl['u1'], hl['v0'], hl['v1']; zt = FZ + (S_SILL(S) if cut else 1.3)
    segs, _ = _segments(v0, v1, [(d['v'] - d['w'] / 2 - 0.12, d['v'] + d['w'] / 2 + 0.12, 0, 0) for d in dq])
    for (a, b) in segs: S.bx(m['brique'], u1 + 0.06, u1 + 0.1, a, b, FZ, zt)
    S.bx(m['brique'], u0, u1, v1 + 0.06, v1 + 0.1, FZ, zt)
    S.bx(m['brique'], u0 - 0.1, u0 - 0.06, v0, v1, FZ, FZ + 1.3); S.bx(m['brique'], u0, u1, v0 - 0.1, v0 - 0.06, FZ, FZ + 1.3)


def S_SILL(S):
    return SILL


def _poteaux(S, hl, cut, eave):
    """Poteaux de façade (couvre-joints acier) tous les ~2,6 m sur les faces visibles, et gouttière / descentes."""
    m = S.mats; u0, u1, v0, v1 = hl['u0'], hl['u1'], hl['v0'], hl['v1']; zt = (FZ + SILL) if cut else eave
    for k in range(0, 5):
        uu = u0 + k * (u1 - u0) / 4
        S.bx(m['cadre'], uu - 0.09, uu + 0.09, v1 + 0.1, v1 + 0.18, FZ, zt)
    for k in range(0, 4):
        vv = v0 + k * (v1 - v0) / 3
        S.bx(m['cadre'], u1 + 0.1, u1 + 0.18, vv - 0.09, vv + 0.09, FZ, zt)
    if not cut:
        # gouttières (sous le débord du toit) et descentes d'eau aux angles
        S.bx(m['acier'], u0 - 0.3, u1 + 0.3, v1 + 0.34, v1 + 0.5, eave - 0.18, eave - 0.02); S.bx(m['acier'], u0 - 0.3, u1 + 0.3, v0 - 0.5, v0 - 0.34, eave - 0.18, eave - 0.02)
        for (pu, pv_) in ((u1 + 0.12, v1 + 0.42), (u0 - 0.1, v1 + 0.42)):
            S.cyl_v(m['acier'], pu, pv_, 0.0, eave - 0.1, 0.05, seg=10)


def _dado(S, hl, cut, dq, ou_v1):
    """Soubassement peint (1,2 m) collé sur la face intérieure des murs du fond (-u et -v), + appliques murales (visibles aussi en coupe : elles tiennent au mur du fond)."""
    m = S.mats; u0, u1, v0, v1 = hl['u0'], hl['u1'], hl['v0'], hl['v1']; th = hl.get('th', 0.3)
    S.bx(m['dado'], u0 + th - 0.025, u0 + th, v0 + th, v1 - th, FZ + 0.01, FZ + 1.2); S.bx(m['dado'], u0 + th, u1 - th, v0 + th - 0.025, v0 + th, FZ + 0.01, FZ + 1.2)
    S.bx(m['jaune'], u0 + th - 0.03, u0 + th, v0 + th, v1 - th, FZ + 1.2, FZ + 1.23); S.bx(m['jaune'], u0 + th, u1 - th, v0 + th - 0.03, v0 + th, FZ + 1.2, FZ + 1.23)
    for uu in (2.2, 5.4, 8.6):         # appliques sur le mur -v
        S.bx(m['acier_fonce'], uu - 0.22, uu + 0.22, v0 + th - 0.1, v0 + th, FZ + 3.55, FZ + 3.62); S.bx(m['glow_lampe'], uu - 0.2, uu + 0.2, v0 + th - 0.09, v0 + th - 0.03, FZ + 3.43, FZ + 3.55)
    for vv in (2.0, 5.6):              # appliques sur le mur -u
        S.bx(m['acier_fonce'], u0 + th - 0.1, u0 + th, vv - 0.22, vv + 0.22, FZ + 3.55, FZ + 3.62); S.bx(m['glow_lampe'], u0 + th - 0.09, u0 + th - 0.03, vv - 0.2, vv + 0.2, FZ + 3.43, FZ + 3.55)
    S.reg('appliques', 'luminaire', 5.4, v0 + th, FZ + 3.5, 0, raison='appliques murales qui éclairent les postes du fond (visibles la nuit sur la couche d\'émission)', n=5)


def toit(S, hl, eave, ridge):
    m = S.mats; u0, u1, v0, v1 = hl['u0'], hl['u1'], hl['v0'], hl['v1']; vm = (v0 + v1) / 2
    d_e, d_g = 0.45, 0.3                                                         # débord d'égout et de pignon
    ya = CY - (v0 - d_e); yb = CY - (v1 + d_e); ym = CY - vm                      # en Y monde : v0 est côté +Y
    ze = eave; zr = ridge; ep = 0.18
    prof = [(ya, ze), (ym, zr), (yb, ze), (yb, ze - ep), (ym, zr - ep), (ya, ze - ep)]
    # un seul matériau de toit (joints debout parallèles à la pente : espacement selon X)
    S.B.prism_yz(m['toit'], prof, u0 - d_g - CX, u1 + d_g - CX)
    # sous-face du débord et rives (acier foncé)
    S.B.prism_yz(m['acier_fonce'], [(ya, ze - ep), (ym, zr - ep), (yb, ze - ep), (yb, ze - ep - 0.04), (ym, zr - ep - 0.04), (ya, ze - ep - 0.04)], u0 - d_g - CX, u1 + d_g - CX)
    # faîtière
    S.bx(m['acier'], u0 - d_g, u1 + d_g, vm - 0.22, vm + 0.22, zr - 0.02, zr + 0.1)
    # lanterneaux translucides (bandes de lumière) sur les deux pans : plaques polycarbonate
    verre_t = L.paint('#cfe3ea', 0.2, alpha=0.5, bev=0, name='polycarbonate') if S.passe != 'emission' else C.glow('#ffd9a0', 1.8)
    slope = (zr - ze) / (vm - v0 + 1e-9)
    for (ua, ub) in ((u0 + 1.6, u0 + 3.8), (u0 + 5.4, u0 + 7.6)):
        for (va, vb) in ((v0 + 0.8, vm - 0.5), (vm + 0.5, v1 - 0.8)):
            pa = [(CY - va, ze + (zr - ze) * (va - v0 + d_e * 0.0) / (vm - v0) if va < vm else zr - (zr - ze) * (va - vm) / (v1 - vm)), (CY - vb, ze + (zr - ze) * (vb - v0) / (vm - v0) if vb < vm else zr - (zr - ze) * (vb - vm) / (v1 - vm))]
            za_, zb_ = pa[0][1] + 0.03, pa[1][1] + 0.03
            S.B.prism_yz(verre_t, [(CY - va, za_), (CY - vb, zb_), (CY - vb, zb_ + 0.05), (CY - va, za_ + 0.05)], ua - CX, ub - CX)
    if S.plan.get('ventilateurs'):      # extracteurs statiques (éoliens) sur le faîtage : usine à fumées / poussières
        for uu in S.plan['ventilateurs']:
            S.cyl_v(m['acier'], uu, vm, ridge + 0.05, ridge + 0.45, 0.28, seg=16); S.cyl_v(m['acier_fonce'], uu, vm, ridge + 0.45, ridge + 0.75, 0.30, 0.04, seg=16)
            for k_ in range(8):
                a_ = k_ * math.pi / 4; S.B.box(m['acier'], uu - CX + 0.3 * math.cos(a_) - 0.02, uu - CX + 0.3 * math.cos(a_) + 0.02, CY - vm + 0.3 * math.sin(a_) - 0.02, CY - vm + 0.3 * math.sin(a_) + 0.02, ridge + 0.1, ridge + 0.45)
        S.reg('ventilateurs', 'extracteurs_toit', S.plan['ventilateurs'][0], vm, ridge, 0, raison='extracteurs statiques de toit (fumées et poussières de soudage / découpe)')
    S.reg('lanterneaux', 'lanterneau', (u0 + u1) / 2, vm, ridge, 0, raison='éclairage zénithal (équipement technique de toit)')
    # panneaux photovoltaïques sur le pan tourné vers +v (visible) : 2 rangées
    pan = L.paint('#1b2f4a', 0.25, coat=0.5, bev=0.004, name='pv'); cadre_pv = L.paint('#aab0b6', 0.4, metal=0.8, bev=0.004, name='cadre_pv')
    if S.plan.get('panneaux_pv', True):
        for k in range(4):
            ua = u0 + 5.2 + k * 1.2; ub = ua + 1.1
            va, vb = vm + 1.0, vm + 2.4
            za1 = zr - (zr - ze) * (va - vm) / (v1 - vm) + 0.07; zb1 = zr - (zr - ze) * (vb - vm) / (v1 - vm) + 0.07
            S.B.prism_yz(cadre_pv, [(CY - va, za1 - 0.03), (CY - vb, zb1 - 0.03), (CY - vb, zb1 + 0.05), (CY - va, za1 + 0.05)], ua - CX, ub - CX)
            S.B.prism_yz(pan, [(CY - va - 0.04 * 0, za1 + 0.05), (CY - vb, zb1 + 0.05), (CY - vb, zb1 + 0.065), (CY - va, za1 + 0.065)], ua + 0.04 - CX, ub - 0.04 - CX)
        S.reg('pv', 'panneaux_pv', u0 + 7.0, vm + 1.7, ze + 0.8, 0, raison='panneaux photovoltaïques (énergie, équipement technique de toit)')
