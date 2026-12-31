#!/usr/bin/env python3
"""Usines, entrepôts et magasins du joueur, génération v5 : volumes et matières d'usines européennes réelles (bardage nervuré, brique, sheds vitrés, quais à sas, silos, tuyauteries, cours en enrobé usé).
  python3 tools/factory_ai/blender_usines_v5.py --id f1_a --ppc 528 --samples 64 --out DOSSIER   (--liste : identifiants)
Même caméra, même soleil et même étalonnage que les immeubles (blender_bat_gen). Une case = 16 m. Sortie : u5_<id>.png + u5_<id>.json (cheminées : points de fumée en pixels).
Repère : X vers la droite-bas de l'image, Y vers le fond ; on voit les faces −Y (éclairée) et +X (à l'ombre). Tout est procédural, sans image tierce ni texte."""
import math, os, sys, argparse, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import blender_iso_commun as C
import blender_bat_lib as L
import blender_bat_gen as G
from blender_bat_lib import Bt, face_moins_y as FY, face_plus_x as FX, mur, boite_f, arbre, buisson, sol_plat
from blender_iso_commun import _n, _lk, _principled, _rgba, _bevel, coords_triplanaires
CASE = 16.0
S = C.mat_simple


# ------------------------------------------------------------------------------------------------ matières
def mat_tole(nom, c, pas=0.33, rug=0.45, metal=0.25, salete=0.35, axe_y=False, rouille=0.0, panneau=3.0):
    """Bardage ou bac acier : nervures (relief), plaques de `panneau` m de teintes voisines, coulures et pied sali, points de rouille."""
    m, nt = L._mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=metal)
    co = coords_triplanaires(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, co, sp.inputs[0]); U = sp.outputs['Y' if axe_y else 'X']
    M = lambda op, a, b=None, c_=None: _mth(nt, op, a, b, c_)
    pl = M('FLOOR', M('DIVIDE', U, panneau)); wn = _n(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='1D'); _lk(nt, pl, wn.inputs['W'])
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 5
    st = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _lk(nt, co, st.inputs[0]); st.inputs[1].default_value = (0.25, 3.2, 1) if axe_y else (3.2, 0.25, 1)
    ns = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, st.outputs[0], ns.inputs['Vector']); ns.inputs['Scale'].default_value = 1; ns.inputs['Detail'].default_value = 6
    g = _n(nt, 'ShaderNodeNewGeometry'); sg = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, g.outputs['Position'], sg.inputs[0])
    pied = _n(nt, 'ShaderNodeMapRange'); _lk(nt, sg.outputs['Z'], pied.inputs['Value']); pied.inputs['From Max'].default_value = 1.6; pied.inputs['To Min'].default_value = 0.4; pied.inputs['To Max'].default_value = 0
    k = M('ADD', M('MULTIPLY', wn.outputs['Value'], 0.10), M('MULTIPLY', nz.outputs['Fac'], 0.22)); k = M('ADD', k, 0.84)
    cv = _n(nt, 'ShaderNodeCombineXYZ')
    for ch, q in zip('XYZ', c): _lk(nt, M('MULTIPLY', k, q), cv.inputs[ch])
    sal = M('MULTIPLY', M('SMOOTHSTEP', ns.outputs['Fac'], 0.48, 0.80) if False else M('MAXIMUM', M('MULTIPLY', M('SUBTRACT', ns.outputs['Fac'], 0.50), 2.6), 0.0), salete)
    sal = M('MINIMUM', M('ADD', sal, M('MULTIPLY', pied.outputs[0], salete * 1.6)), 0.75)
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, sal, mx.inputs[0]); _lk(nt, cv.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = _rgba((c[0] * 0.38 + 0.03, c[1] * 0.34 + 0.02, c[2] * 0.30 + 0.01)); last = mx.outputs[2]
    if rouille:
        r = M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', M('SUBTRACT', M('MULTIPLY', ns.outputs['Fac'], M('ADD', nz.outputs['Fac'], 0.45)), 0.56), 6.0), 0.0), rouille); r = M('MINIMUM', r, 0.85)
        mr = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, r, mr.inputs[0]); _lk(nt, last, mr.inputs[6]); mr.inputs[7].default_value = _rgba((0.28, 0.13, 0.07)); last = mr.outputs[2]
    _lk(nt, last, p.inputs['Base Color'])
    fr = M('FRACT', M('DIVIDE', U, pas)); h = M('MINIMUM', M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', fr, 0.5)), 4.0), 1.0)
    b = _n(nt, 'ShaderNodeBump'); _lk(nt, h, b.inputs['Height']); b.inputs['Strength'].default_value = 1.0; b.inputs['Distance'].default_value = 0.055
    _lk(nt, b.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def _mth(nt, op, a, b=None, c=None):
    m = _n(nt, 'ShaderNodeMath', operation=op)
    for i, q in enumerate((a, b, c)):
        if q is None: continue
        if isinstance(q, (int, float)): m.inputs[i].default_value = q
        else: _lk(nt, q, m.inputs[i])
    return m.outputs[0]


def mat_sol(nom, c, taches=0.5, grain=0.5, dalle=0.0, rug=0.92):
    """Enrobé ou béton de cour : grandes plages, reprises rectangulaires, taches d'huile, grain, joints de dalle éventuels."""
    m, nt = L._mat_vide(nom); out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug); co = coords_triplanaires(nt); M = lambda *a: _mth(nt, *a)
    def bruit(s, d=5):
        q = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, q.inputs['Vector']); q.inputs['Scale'].default_value = s; q.inputs['Detail'].default_value = d; return q.outputs['Fac']
    a, b, g = bruit(0.16), bruit(0.75, 7), bruit(22, 3)
    k = M('ADD', M('MULTIPLY', M('SUBTRACT', a, 0.5), 0.9), 1.0); k = M('ADD', k, M('MULTIPLY', M('SUBTRACT', g, 0.5), 0.55 * grain))
    k = M('SUBTRACT', k, M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', b, 0.58), 0.0), 2.6 * taches))
    if dalle:
        br = _n(nt, 'ShaderNodeTexBrick'); br.offset = 0; _lk(nt, co, br.inputs['Vector']); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = dalle; br.inputs['Row Height'].default_value = dalle
        br.inputs['Mortar Size'].default_value = 0.05; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.86, 0.86, 0.86, 1); br.inputs['Mortar'].default_value = (0.45, 0.45, 0.45, 1)
        sb = _n(nt, 'ShaderNodeSeparateColor'); _lk(nt, br.outputs['Color'], sb.inputs[0]); k = M('MULTIPLY', k, sb.outputs[0])
    k = M('MAXIMUM', k, 0.25); cv = _n(nt, 'ShaderNodeCombineXYZ')
    for ch, q in zip('XYZ', c): _lk(nt, M('MULTIPLY', k, q), cv.inputs[ch])
    _lk(nt, cv.outputs[0], p.inputs['Base Color']); bm = _n(nt, 'ShaderNodeBump'); _lk(nt, g, bm.inputs['Height']); bm.inputs['Strength'].default_value = 0.35; bm.inputs['Distance'].default_value = 0.02
    _lk(nt, bm.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def matieres():
    M = L.materiaux_communs(); BR = lambda n, a, b, s=0.3: L.mat_brique(n, (a, b), (0.46, 0.41, 0.35), salete=s)
    M.br_r = BR('br_r', (0.36, 0.135, 0.085), (0.27, 0.095, 0.062)); M.br_b = BR('br_b', (0.27, 0.15, 0.10), (0.20, 0.11, 0.075), 0.4); M.br_o = BR('br_o', (0.50, 0.27, 0.17), (0.41, 0.21, 0.13))
    M.t_gris = mat_tole('t_gris', (0.50, 0.52, 0.53)); M.t_clair = mat_tole('t_clair', (0.70, 0.70, 0.67), salete=0.3); M.t_anth = mat_tole('t_anth', (0.115, 0.13, 0.145), salete=0.2)
    M.t_bleu = mat_tole('t_bleu', (0.13, 0.21, 0.29), salete=0.25); M.t_sable = mat_tole('t_sable', (0.60, 0.53, 0.41)); M.t_vert = mat_tole('t_vert', (0.16, 0.24, 0.20), salete=0.3); M.t_rouge = mat_tole('t_rouge', (0.30, 0.085, 0.06), salete=0.3)
    M.toit = mat_tole('toit', (0.29, 0.31, 0.33), pas=0.5, rug=0.62, metal=0.12, salete=0.5, rouille=0.35); M.toit_y = mat_tole('toit_y', (0.29, 0.31, 0.33), pas=0.5, rug=0.62, metal=0.12, salete=0.5, axe_y=True, rouille=0.35)
    M.toit_f = mat_tole('toit_f', (0.22, 0.235, 0.25), pas=0.5, rug=0.5, metal=0.3, salete=0.35); M.toit_ox = mat_tole('toit_ox', (0.30, 0.17, 0.12), pas=0.5, rug=0.7, metal=0.1, salete=0.5, rouille=0.8)
    M.memb = mat_sol('memb', (0.30, 0.31, 0.32), 0.45, 0.3, 4.0); M.memb_c = mat_sol('memb_c', (0.58, 0.58, 0.56), 0.4, 0.2, 4.0); M.enrobe = mat_sol('enrobe', (0.150, 0.152, 0.158), 0.55, 0.9); M.dalle = mat_sol('dalle', (0.42, 0.41, 0.385), 0.55, 0.5, 4.0)
    M.enr_rep = mat_sol('enr_rep', (0.095, 0.097, 0.102), 0.2, 0.7); M.trot = C.mat_pavage('trot5', (0.50, 0.49, 0.46), (0.45, 0.44, 0.41), (0.28, 0.27, 0.25), dalle=(1.2, 1.2), joint_taille=0.03)
    M.beton = L.mat_enduit('beton5', (0.52, 0.51, 0.485), (0.45, 0.44, 0.42), rug=0.92, salete=0.6, grain=0.9); M.beton_c = L.mat_enduit('beton5c', (0.70, 0.68, 0.63), (0.64, 0.62, 0.58), rug=0.9, salete=0.45, grain=0.6)
    M.enduit = L.mat_enduit('enduit5', (0.76, 0.72, 0.63), (0.70, 0.66, 0.58), salete=0.45); M.pierre5 = L.mat_pierre2('pierre5', (0.62, 0.59, 0.52), (0.56, 0.53, 0.47), (0.36, 0.34, 0.30), 0.5, 1.2, 0.02, salete=0.25)
    M.acier = C.mat_metal('acier5', (0.42, 0.43, 0.44), 0.45, bruit=0.25); M.galva = C.mat_metal('galva', (0.60, 0.62, 0.63), 0.42, bruit=0.25); M.inox = C.mat_metal('inox5', (0.72, 0.73, 0.74), 0.28, bruit=0.15)
    M.noir = S('noir5', (0.035, 0.037, 0.04), 0.7, bevel=0); M.gris_f = S('gris_f', (0.15, 0.16, 0.17), 0.55, 0.2); M.blanc = S('blanc5', (0.76, 0.76, 0.73), 0.5); M.jaune = S('jaune5', (0.66, 0.42, 0.05), 0.55); M.rouge = S('rouge5', (0.40, 0.055, 0.04), 0.5)
    M.pb = S('pein_b', (0.62, 0.62, 0.59), 0.8, bevel=0); M.pj = S('pein_j', (0.56, 0.40, 0.09), 0.8, bevel=0); M.rouille = mat_tole('rouille5', (0.33, 0.17, 0.10), pas=9, rug=0.85, metal=0.1, rouille=0.9)
    M.bois5 = L.mat_bois('bois5', (0.44, 0.30, 0.17), (0.34, 0.22, 0.12), 0.8); M.lames5 = L.mat_lames('lames5', (0.46, 0.30, 0.17), (0.38, 0.24, 0.13), 0.18); M.carton = S('carton', (0.46, 0.34, 0.21), 0.9)
    M.film = S('film', (0.62, 0.65, 0.66), 0.25); M.verre = L.mat_verre_facade('verre5', (0.045, 0.075, 0.095)); M.v_shed = L.mat_verre_v('v_shed', (0.16, 0.21, 0.23), 0.12); M.sky = L.mat_verre_v('sky5', (0.44, 0.49, 0.50), 0.25)
    M.pv = L.mat_verre_v('pv5', (0.008, 0.012, 0.024), 0.22); M.grille = S('grille', (0.10, 0.12, 0.11), 0.7, alpha=0.32, bevel=0); M.feu = S('feu', (1, 0.5, 0.12), 0.5, emission=((1.0, 0.30, 0.05), 2.4), bevel=0)
    M.vit_int = L.mat_verre_v('vit_int', (0.34, 0.27, 0.17), 0.18); M.st_v, M.st_c = S('st_v', (0.06, 0.15, 0.11), 0.85, bevel=0), S('st_c', (0.62, 0.59, 0.50), 0.85, bevel=0); M.lampe = S('lampe', (1, 0.86, 0.6), 0.5, emission=((1.0, 0.78, 0.45), 2.2), bevel=0); M.mineral = [C.mat_gravier('min%d' % i, a, b) for i, (a, b) in enumerate((((0.20, 0.13, 0.10), (0.13, 0.08, 0.06)), ((0.06, 0.06, 0.065), (0.035, 0.035, 0.04)), ((0.55, 0.45, 0.30), (0.44, 0.35, 0.23))))]
    M.caisses = [S('ca%d' % i, c, 0.35, 0.15) for i, c in enumerate(((0.62, 0.62, 0.60), (0.055, 0.06, 0.07), (0.30, 0.31, 0.32), (0.07, 0.13, 0.24), (0.33, 0.045, 0.04), (0.45, 0.42, 0.36), (0.11, 0.18, 0.15)))]
    M.cont = [mat_tole('ct%d' % i, c, pas=0.42, rug=0.6, metal=0.1, salete=0.5, rouille=0.5, panneau=30) for i, c in enumerate(((0.10, 0.19, 0.30), (0.33, 0.11, 0.07), (0.40, 0.40, 0.38), (0.13, 0.25, 0.20), (0.46, 0.27, 0.10)))]
    M.toile = L.mat_toile('toile5', (0.13, 0.24, 0.19), (0.70, 0.67, 0.58), 0.45); M.fruits = [S('fr%d' % i, c, 0.6, bevel=0) for i, c in enumerate(((0.55, 0.09, 0.05), (0.62, 0.30, 0.05), (0.60, 0.48, 0.10), (0.20, 0.33, 0.08), (0.34, 0.45, 0.13), (0.22, 0.07, 0.15)))]
    return M


# ------------------------------------------------------------------------------------------------ aides de pose
class Loc:
    """Repère tourné par quarts de tour : u = avant, v = gauche."""
    def __init__(s, B, x, y, r): s.B, s.x, s.y, s.c, s.s = B, x, y, *((1, 0), (0, 1), (-1, 0), (0, -1))[r % 4]
    def p(s, u, v, z): return (s.x + u * s.c - v * s.s, s.y + u * s.s + v * s.c, z)
    def box(s, m, u0, u1, v0, v1, z0, z1, sans=''):
        a, b = s.p(u0, v0, 0), s.p(u1, v1, 0); s.B.cub(m, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, sans)
    def profil(s, m, pts, v0, v1):
        n = len(pts)
        for v, o in ((v0, -1), (v1, 1)): s.B.qo(m, [s.p(u, v, z) for u, z in pts], V(s.p(0, o, 0)) - V(s.p(0, 0, 0)))
        cu, cz = sum(q[0] for q in pts) / n, sum(q[1] for q in pts) / n
        for i in range(n):
            (u0, z0), (u1, z1) = pts[i], pts[(i + 1) % n]; nu, nz = z1 - z0, -(u1 - u0)
            if nu * ((u0 + u1) / 2 - cu) + nz * ((z0 + z1) / 2 - cz) < 0: nu, nz = -nu, -nz
            s.B.qo(m, [s.p(u0, v0, z0), s.p(u1, v0, z1), s.p(u1, v1, z1), s.p(u0, v1, z0)], V(s.p(nu, 0, nz)) - V(s.p(0, 0, 0)))
    def roue(s, m, u, v, r, l, m2=None):
        n = 14; P = [[s.p(u + r * math.cos(6.2832 * i / n), v + w, r + r * math.sin(6.2832 * i / n)) for i in range(n)] for w in (-l / 2, l / 2)]
        s.B.loft(m, [[V(q) for q in k] for k in P], smooth=False)
        if m2:
            for w in (-l / 2 - 0.01, l / 2 + 0.01): s.B.ngon(m2, [s.p(u + r * 0.55 * math.cos(6.2832 * i / n), v + w, r + r * 0.55 * math.sin(6.2832 * i / n)) for i in range(n)])


def cylh(B, m, p0, p1, r, seg=16, bout=0.0):
    p0, p1 = V(p0), V(p1); d = (p1 - p0).normalized(); a = d.cross(V((0, 0, 1))); a = a.normalized() if a.length > 1e-3 else V((1, 0, 0)); b = a.cross(d)
    ring = lambda c, q: [c + a * q * math.cos(6.2832 * i / seg) + b * q * math.sin(6.2832 * i / seg) for i in range(seg)]
    R = [ring(p0, r), ring(p1, r)]
    if bout: R = [ring(p0 - d * bout, r * 0.45), ring(p0 - d * bout * 0.6, r * 0.8)] + R + [ring(p1 + d * bout * 0.6, r * 0.8), ring(p1 + d * bout, r * 0.45)]
    B.loft(m, R)


def conduite(B, m, pts, r=0.2):
    for a, b in zip(pts, pts[1:]): cylh(B, m, a, b, r, 10)
    for q in pts[1:-1]: B.sphere(m, *q, r * 1.12, 10)


def voiture(B, M, x, y, r, rng):
    q = Loc(B, x, y, r); c = rng.choice(M.caisses); br = rng.random() < 0.4
    q.profil(c, [(-2.05, 0.32), (2.05, 0.32), (2.12, 0.62), (1.95, 0.84), (1.0, 0.98), (-1.95, 1.0), (-2.12, 0.7)], -0.88, 0.88)
    hz = 1.62 if br else 1.45; q.profil(M.v_sombre, [(1.02, 0.96), (0.28, hz - 0.03), (-1.35 - 0.4 * br, hz - 0.03), (-1.95, 0.98)], -0.74, 0.74)
    q.profil(c, [(0.36, hz - 0.05), (0.26, hz), (-1.3 - 0.4 * br, hz), (-1.42 - 0.4 * br, hz - 0.05)], -0.72, 0.72)
    for u in (-1.3, 1.3):
        for v in (-0.8, 0.8): q.roue(M.noir, u, v, 0.33, 0.22, M.galva)
    q.box(M.blanc, 2.02, 2.1, -0.75, -0.45, 0.62, 0.74); q.box(M.blanc, 2.02, 2.1, 0.45, 0.75, 0.62, 0.74); q.box(M.rouge, -2.12, -2.04, -0.78, -0.5, 0.72, 0.84); q.box(M.rouge, -2.12, -2.04, 0.5, 0.78, 0.72, 0.84)


def fourgon(B, M, x, y, r, m=None):
    q = Loc(B, x, y, r); m = m or M.blanc
    q.profil(m, [(-2.7, 0.4), (2.6, 0.4), (2.72, 0.95), (2.0, 1.25), (1.35, 2.2), (1.1, 2.35), (-2.7, 2.35)], -0.98, 0.98)
    q.profil(M.v_sombre, [(2.02, 1.29), (1.40, 2.16), (1.36, 2.12), (1.96, 1.27)], -0.86, 0.86); q.box(M.v_sombre, 0.55, 1.25, -1.0, 1.0, 1.35, 1.95)
    for u in (-1.75, 1.75):
        for v in (-0.88, 0.88): q.roue(M.noir, u, v, 0.38, 0.24, M.galva)


def camion(B, M, x, y, r, m=None, cab=None, l=8.6, genre='fourgon'):
    """Ensemble tracteur + semi (x, y = arrière de la remorque, avant vers r)."""
    q = Loc(B, x, y, r); cab = cab or M.caisses[0]; m = m or M.blanc
    q.box(M.gris_f, 0.2, l + 2.4, -0.5, 0.5, 0.75, 1.05)
    if genre == 'citerne':
        cylh(B, M.inox, q.p(0.4, 0, 2.15), q.p(l, 0, 2.15), 1.12, 20, 0.35); q.box(M.gris_f, 1, l - 0.6, -0.3, 0.3, 3.24, 3.34); [B.cyl(M.galva, *q.p(u, 0, 0)[:2], 3.2, 3.45, 0.28) for u in (2.2, 4.4, 6.6)]
    elif genre == 'benne':
        q.profil(m, [(0, 1.05), (l, 1.05), (l, 2.7), (-0.2, 2.7)], -1.24, 1.24); q.box(M.mineral[2], 0.1, l - 0.1, -1.1, 1.1, 2.5, 2.78)
        for k in range(9): q.box(m, 0.4 + k * (l - 0.8) / 8 - 0.05, 0.4 + k * (l - 0.8) / 8 + 0.05, -1.3, 1.3, 1.1, 2.6)
    else:
        q.box(m, 0, l, -1.25, 1.25, 1.05, 3.75); q.box(M.gris_f, -0.03, l + 0.03, -1.27, 1.27, 1.0, 1.12); q.box(M.gris_f, -0.03, 0.05, -1.27, 1.27, 3.66, 3.78); q.box(M.galva, -0.03, 0.02, -0.03, 0.03, 1.1, 3.7)
        q.box(M.gris_f, 3.0, l - 2.5, -1.2, 1.2, 0.45, 0.95)
    q.profil(cab, [(l + 0.7, 0.75), (l + 2.75, 0.55), (l + 2.8, 1.7), (l + 2.55, 2.9), (l + 1.9, 3.15), (l + 0.7, 3.35)], -1.2, 1.2)
    q.profil(M.v_sombre, [(l + 2.82, 1.78), (l + 2.60, 2.72), (l + 2.5, 2.72), (l + 2.7, 1.78)], -1.05, 1.05); q.box(M.v_sombre, l + 1.55, l + 2.35, -1.22, 1.22, 1.75, 2.55); q.box(M.noir, l + 2.62, l + 2.86, -1.2, 1.2, 0.5, 0.95)
    for u in (0.9, 2.15, l + 0.55, l + 2.05):
        for v in (-0.98, 0.98): q.roue(M.noir, u, v, 0.5, 0.34, M.galva)


def chariot(B, M, x, y, r, charge=True):
    q = Loc(B, x, y, r); q.box(M.jaune, -1.0, 0.7, -0.55, 0.55, 0.3, 0.95); q.box(M.gris_f, -1.15, -0.7, -0.5, 0.5, 0.4, 1.2)
    for u in (-0.6, 0.55):
        for v in (-0.5, 0.5): B.barre(M.noir, q.p(u, v, 0.9), q.p(u * 0.7, v, 2.1), 0.08); q.roue(M.noir, u, v, 0.3, 0.2)
    q.box(M.noir, -0.55, 0.5, -0.55, 0.55, 2.08, 2.16)
    for v in (-0.35, 0.35): B.barre(M.gris_f, q.p(0.85, v, 0.1), q.p(0.85, v, 2.3), 0.1); q.box(M.gris_f, 0.85, 1.9, v - 0.06, v + 0.06, 0.12, 0.18)
    if charge: q.box(M.bois5, 0.95, 2.0, -0.55, 0.55, 0.18, 0.32); q.box(M.carton, 1.0, 1.95, -0.5, 0.5, 0.32, 1.25)


def palettes(B, M, rng, x0, x1, y0, y1, pas=1.45, h=2):
    y = y0
    while y + 1.0 <= y1 + 0.01:
        x = x0
        while x + 1.2 <= x1 + 0.01:
            if rng.random() < 0.85:
                z = 0.0
                for k in range(rng.randint(1, h)):
                    B.cub(M.bois5, x, x + 1.15, y, y + 0.95, z + 0.02, z + 0.15); hh = rng.uniform(0.7, 1.1); B.cub(rng.choice((M.carton, M.carton, M.film, M.bois5)), x + 0.05, x + 1.1, y + 0.05, y + 0.9, z + 0.15, z + 0.15 + hh); z += 0.15 + hh
            x += pas
        y += pas


def conteneur(B, M, x, y, r, z=0.0, k=0, l=6.1):
    q = Loc(B, x, y, r); m = M.cont[k % 5]; q.box(m, 0.06, l - 0.06, -1.18, 1.18, z + 0.1, z + 2.5)
    for u in (0, l - 0.14): [q.box(m, u, u + 0.14, v, v + 0.14, z, z + 2.59) for v in (-1.22, 1.08)]
    for v in (-1.22, 1.1): q.box(m, 0, l, v, v + 0.12, z + 2.45, z + 2.59); q.box(m, 0, l, v, v + 0.12, z, z + 0.14)
    for v in (-0.7, -0.25, 0.25, 0.7): q.box(M.galva, -0.06, 0.04, v - 0.025, v + 0.025, z + 0.15, z + 2.4)


def cloture(B, M, p0, p1, h=1.9, pas=2.6, mur_=0.0):
    a, b = V((*p0, 0)), V((*p1, 0)); n = max(1, round((b - a).length / pas)); up = V((0, 0, 1))
    B.qo(M.grille, [a + up * mur_, b + up * mur_, b + up * h, a + up * h], (b - a).cross(up))
    for z in (h, h * 0.55, 0.12 + mur_): B.barre(M.gris_f, a + up * z, b + up * z, 0.045)
    for i in range(n + 1): q = a + (b - a) * i / n; B.barre(M.gris_f, q, q + up * (h + 0.08), 0.08)


def terrain(B, M, a, b, cour=None, bord=1.1):
    """Dalle du lot (2a × 2b m) : trottoir, bordure, cour en enrobé avec reprises et grille d'eaux pluviales."""
    sol_plat(B, cour or M.enrobe, -a, a, -b, b, 0.0); t = bord
    for (x0, x1, y0, y1) in ((-a, a, -b, -b + t), (a - t, a, -b + t, b), (-a, a - t, b - t * 0.6, b), (-a, -a + t * 0.6, -b + t, b - t * 0.6)): B.cub(M.trot, x0, x1, y0, y1, 0, 0.13, 'z')
    for (x0, x1, y0, y1) in ((-a + t * 0.6, a - t, -b + t, -b + t + 0.16), (a - t - 0.16, a - t, -b + t, b - t * 0.6)): B.cub(M.bordure, x0, x1, y0, y1, 0, 0.16, 'z')


def reprise(B, M, x0, x1, y0, y1): sol_plat(B, M.enr_rep, x0, x1, y0, y1, 0.006)
def bande(B, m, x0, x1, y0, y1): sol_plat(B, m, x0, x1, y0, y1, 0.012)


def entree(B, M, a, b, x0, x1, t=1.1):   # bateau d'accès : le trottoir s'abaisse
    B.cub(M.enrobe, x0, x1, -b - 0.02, -b + t + 0.2, 0.0, 0.165, 'z'); B.cub(M.pb, x0 + 0.3, x1 - 0.3, -b + t + 0.02, -b + t + 0.17, 0.16, 0.172, 'z')


def places(B, M, rng, x0, y0, n, r=1, remplis=0.7, pas=2.6, prof=5.0):
    """n places perpendiculaires à X ; voitures nez vers ±Y."""
    for i in range(n + 1): bande(B, M.pb, x0 + i * pas - 0.05, x0 + i * pas + 0.05, y0, y0 + prof)
    for i in range(n):
        if rng.random() < remplis: voiture(B, M, x0 + (i + 0.5) * pas, y0 + prof / 2 + rng.uniform(-0.2, 0.2), rng.choice((1, 3)), rng)


def massif(B, M, rng, x0, x1, y0, y1, arbres=0, h=4.6):
    B.cub(M.bordure, x0, x1, y0, y1, 0, 0.15, 'z'); B.cub(M.gazon, x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, 0, 0.19, 'z'); lg = (x1 - x0) >= (y1 - y0); L_ = max(x1 - x0, y1 - y0)
    for i in range(arbres):
        t = (i + 0.5) / arbres; x, y = (x0 + t * (x1 - x0), (y0 + y1) / 2) if lg else ((x0 + x1) / 2, y0 + t * (y1 - y0)); arbre(B, M, x, y, h * rng.uniform(0.85, 1.12), 1.35 * h / 4.6, rng)
    k = max(1, int(L_ / 1.25))
    for i in range(k):
        t = (i + 0.5) / k; x, y = (x0 + t * (x1 - x0), (y0 + y1) / 2) if lg else ((x0 + x1) / 2, y0 + t * (y1 - y0)); buisson(B, M, x, y, 0.55, rng)


# ------------------------------------------------------------------------------------------------ façades et toits
def vitrage_atelier(B, M, F, a, b, c, d, rng, prof=0.22, cadre=None, mx=0.62, mz=0.7, mat=None):
    """Châssis d'atelier : petits carreaux d'acier, quelques vantaux éclairés."""
    n, k = max(1, round((b - a) / mx)), max(1, round((d - c) / mz)); cadre = cadre or M.gris_f
    B.qo(mat or (M.v_allumee if rng.random() < 0.12 else M.v_shed), [F.p(a, c, prof), F.p(b, c, prof), F.p(b, d, prof), F.p(a, d, prof)], F.n)
    for i in range(n + 1): u = a + (b - a) * i / n; boite_f(B, cadre, F, u - 0.035, u + 0.035, c, d, prof - 0.07, prof)
    for i in range(k + 1): z = c + (d - c) * i / k; boite_f(B, cadre, F, a, b, z - 0.035, z + 0.035, prof - 0.08, prof)


def rideau(B, M, F, a, b, h, mat=None, prof=0.28, ouvert=0.0, z0=0.0):
    """Porte sectionnelle : panneaux horizontaux, hublots, encadrement et heurtoirs jaunes."""
    m = mat or M.blanc; zb = z0 + (h - z0) * ouvert
    if ouvert: B.qo(M.noir, [F.p(a, z0, prof + 0.9), F.p(b, z0, prof + 0.9), F.p(b, h, prof + 0.9), F.p(a, h, prof + 0.9)], F.n); B.qo(M.dalle, [F.p(a, z0 + .01, 0), F.p(b, z0 + .01, 0), F.p(b, z0 + .01, 1.2), F.p(a, z0 + .01, 1.2)], F.Z)
    n = max(2, round((h - zb) / 0.62))
    for i in range(n): z = zb + (h - zb) * i / n; boite_f(B, m, F, a, b, z + 0.02, z + (h - zb) / n - 0.02, prof - 0.06, prof)
    for i in range(int((b - a) / 1.0)): u = a + 0.5 + i * 1.0; zz = zb + min(1.55, (h - zb) * 0.6); boite_f(B, M.v_sombre, F, u - 0.26, u + 0.26, zz, zz + 0.26, prof - 0.08, prof)
    for (p, q, c, d) in ((a - 0.14, a, z0, h + 0.14), (b, b + 0.14, z0, h + 0.14), (a, b, h, h + 0.14)): boite_f(B, M.gris_f, F, p, q, c, d, -0.07, 0.05)
    if z0 == 0:
        for u in (a - 0.35, b + 0.35): q = F.p(u, 0, -0.35); B.cyl(M.jaune, q.x, q.y, 0, 1.0, 0.09, 8)


def quai(B, M, F, u, camion_=None, z=1.15, coul=None):
    """Poste de chargement : sas noir à bourrelets, butoirs, numéro remplacé par une plaque claire, projecteur."""
    boite_f(B, M.noir, F, u - 1.75, u + 1.75, z - 0.05, z + 3.35, -0.62, 0.0); boite_f(B, coul or M.blanc, F, u - 1.25, u + 1.25, z, z + 2.75, -0.64, -0.55)
    for k in range(1, 5): boite_f(B, M.gris_f, F, u - 1.25, u + 1.25, z + k * 0.55 - 0.015, z + k * 0.55 + 0.015, -0.66, -0.6)
    for s in (-1.05, 1.05): boite_f(B, M.noir, F, u + s - 0.16, u + s + 0.16, 0.55, 1.1, -0.25, 0)
    boite_f(B, M.jaune, F, u - 1.75, u - 1.62, 0.0, 1.05, -0.2, 0); boite_f(B, M.jaune, F, u + 1.62, u + 1.75, 0.0, 1.05, -0.2, 0); boite_f(B, M.blanc, F, u - 0.3, u + 0.3, z + 3.6, z + 4.1, -0.06, 0)


def porte(B, M, F, u, l=1.0, h=2.15, mat=None, marquise=True):
    boite_f(B, M.gris_f, F, u - l / 2 - 0.09, u + l / 2 + 0.09, 0, h + 0.09, -0.05, 0); boite_f(B, mat or M.gris_f, F, u - l / 2, u + l / 2, 0.02, h, -0.08, 0); boite_f(B, M.v_sombre, F, u - l * 0.25, u + l * 0.25, h * 0.55, h * 0.88, -0.1, 0)
    if marquise: boite_f(B, M.acier, F, u - l * 0.9, u + l * 0.9, h + 0.35, h + 0.45, -1.0, 0); [boite_f(B, M.lampe, F, u - 0.15, u + 0.15, h + 0.27, h + 0.34, -0.55, -0.3)]


def bandeau_fen(B, M, F, a, b, c, d, rng, pas=1.5, mat=None):
    n = max(1, round((b - a) / pas)); boite_f(B, M.gris_f, F, a - 0.08, b + 0.08, c - 0.1, d + 0.08, -0.05, 0.0)
    for i in range(n): u0, u1 = a + (b - a) * i / n + 0.045, a + (b - a) * (i + 1) / n - 0.045; boite_f(B, mat or rng.choice((M.v_sombre, M.v_sombre, M.v_store, M.verre, M.v_allumee)), F, u0, u1, c, d, -0.03, 0.0) if False else boite_f(B, mat or rng.choice((M.v_sombre, M.verre, M.verre, M.v_store)), F, u0, u1, c, d, -0.075, 0.0)
    boite_f(B, M.galva, F, a - 0.12, b + 0.12, c - 0.15, c - 0.09, -0.16, 0)


def descentes(B, M, F, us, h):
    for u in us: q = F.p(u, 0, -0.1); B.cyl(M.galva, q.x, q.y, 0, h, 0.07, 8)


def murs(B, M, m, x0, x1, y0, y1, h, sock=None, sh=0.9, z0=0.0):
    B.cub(m, x0, x1, y0, y1, z0 + (sh if sock else 0), h, 'zZ')
    if sock: B.cub(sock, x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z0, z0 + sh, 'z')


def sheds(B, M, m_mur, x0, x1, y0, y1, h, n, rise=2.0, toit=None, deb=0.25):
    """Toit en dents de scie : versants opaques vers la gauche, verrière verticale vers +X, pignons du matériau du mur."""
    w = (x1 - x0) / n; toit = toit or M.toit
    for i in range(n):
        a, b = x0 + i * w, x0 + (i + 1) * w
        for y, o in ((y0, -1), (y1, 1)): B.qo(m_mur, [(a, y, h), (b, y, h), (b, y, h + rise)], (0, o, 0))
        B.plaque_haut(toit, M.gris_f, [(a - 0.05, y0 - deb, h + 0.03), (b + 0.12, y0 - deb, h + rise + 0.05), (b + 0.12, y1 + deb, h + rise + 0.05), (a - 0.05, y1 + deb, h + 0.03)], 0.14)
        F = FX(b, y0); W = y1 - y0; B.qo(M.gris_f, [(b, y0, h), (b, y1, h), (b, y1, h + rise), (b, y0, h + rise)], (1, 0, 0)); k = max(2, round(W / 1.6))
        for j in range(k): u0, u1 = W * j / k + 0.07, W * (j + 1) / k - 0.07; boite_f(B, M.v_shed, F, u0, u1, h + 0.4, h + rise - 0.22, -0.03, 0)
        boite_f(B, M.galva, F, 0, W, h + 0.06, h + 0.22, -0.22, 0.05)


def pignon(B, M, m_mur, x0, x1, y0, y1, h, rise, axe='x', toit=None, sky=0, deb=0.35, faitage=True):
    """Toit à deux pentes faibles, faîtage selon `axe`, bandes de désenfumage translucides, faîtière ventilée."""
    if axe == 'x':
        ym = (y0 + y1) / 2; t = toit or M.toit
        for x, o in ((x0, -1), (x1, 1)): B.qo(m_mur, [(x, y0, h), (x, y1, h), (x, ym, h + rise)], (o, 0, 0))
        k = rise / (ym - y0)
        B.plaque_haut(t, M.gris_f, [(x0 - deb, y0 - deb, h - deb * k), (x1 + deb, y0 - deb, h - deb * k), (x1 + deb, ym, h + rise), (x0 - deb, ym, h + rise)], 0.16); B.plaque_haut(t, M.gris_f, [(x0 - deb, y1 + deb, h - deb * k), (x1 + deb, y1 + deb, h - deb * k), (x1 + deb, ym, h + rise), (x0 - deb, ym, h + rise)], 0.16)
        for i in range(sky):
            x = x0 + (x1 - x0) * (i + 0.5) / sky; a, b = y0 + (ym - y0) * 0.22, y0 + (ym - y0) * 0.86; z = lambda y: h + (y - y0) * k + 0.05
            B.plaque_haut(M.sky, M.galva, [(x - 0.55, a, z(a) + 0.06), (x + 0.55, a, z(a) + 0.06), (x + 0.55, b, z(b) + 0.06), (x - 0.55, b, z(b) + 0.06)], 0.12)
        if faitage: B.cub(M.galva, x0 + 1, x1 - 1, ym - 0.35, ym + 0.35, h + rise - 0.1, h + rise + 0.32)
        cylh(B, M.galva, (x0 - deb, y0 - deb - 0.08, h - deb * k - 0.1), (x1 + deb, y0 - deb - 0.08, h - deb * k - 0.1), 0.11, 8)
    else:
        xm = (x0 + x1) / 2; t = toit or M.toit_y; k = rise / (xm - x0)
        for y, o in ((y0, -1), (y1, 1)): B.qo(m_mur, [(x0, y, h), (x1, y, h), (xm, y, h + rise)], (0, o, 0))
        for s, xe in ((-1, x0), (1, x1)): B.plaque_haut(t, M.gris_f, [(xe + s * deb, y0 - deb, h - deb * k), (xe + s * deb, y1 + deb, h - deb * k), (xm, y1 + deb, h + rise), (xm, y0 - deb, h + rise)], 0.16)
        for i in range(sky):
            y = y0 + (y1 - y0) * (i + 0.5) / sky
            for s, xe in ((-1, x0), (1, x1)): a, b = xe - s * (xm - x0) * 0.2, xe - s * (xm - x0) * 0.84; z = lambda x: h + abs(x - xe) * k + 0.11; B.plaque_haut(M.sky, M.galva, [(a, y - 0.55, z(a)), (a, y + 0.55, z(a)), (b, y + 0.55, z(b)), (b, y - 0.55, z(b))], 0.12)
        if faitage: B.cub(M.galva, xm - 0.35, xm + 0.35, y0 + 1, y1 - 1, h + rise - 0.1, h + rise + 0.32)
        cylh(B, M.galva, (x1 + deb + 0.08, y0 - deb, h - deb * k - 0.1), (x1 + deb + 0.08, y1 + deb, h - deb * k - 0.1), 0.11, 8)


def plat(B, M, m_mur, x0, x1, y0, y1, h, par=0.7, memb=None, couv=None):
    """Toit plat : membrane, acrotère et couvertine."""
    sol_plat(B, memb or M.memb, x0, x1, y0, y1, h); e = 0.3
    # bandes jointives, jamais superposées : deux faces confondues sortent noires au rendu
    for (a, b, c, d) in ((x0, x1, y0, y0 + e), (x0, x1, y1 - e, y1), (x0, x0 + e, y0 + e, y1 - e), (x1 - e, x1, y0 + e, y1 - e)): B.cub(m_mur, a, b, c, d, h, h + par, 'zZ')
    g = 0.05; m = couv or M.galva
    for (a, b, c, d) in ((x0 - g, x1 + g, y0 - g, y0 + e + g), (x0 - g, x1 + g, y1 - e - g, y1 + g), (x0 - g, x0 + e + g, y0 + e + g, y1 - e - g), (x1 - e - g, x1 + g, y0 + e + g, y1 - e - g)): B.cub(m, a, b, c, d, h + par, h + par + 0.08)


def cta(B, M, x, y, z, l=3.0, w=1.7, h=1.5, r=0):
    """Centrale d'air posée sur châssis, avec gaine qui plonge dans le toit."""
    q = Loc(B, x, y, r); q.box(M.gris_f, -l / 2, l / 2, -w / 2, w / 2, z, z + 0.25); q.box(M.blanc, -l / 2 + 0.05, l / 2 - 0.05, -w / 2 + 0.05, w / 2 - 0.05, z + 0.25, z + h)
    for k in range(6): q.box(M.gris_f, -l / 2 + 0.2, -l / 2 + 1.0, -w / 2 - 0.01, w / 2 + 0.01, z + 0.42 + k * 0.16, z + 0.48 + k * 0.16); q.box(M.gris_f, l / 2 - 0.06, l / 2, -w * 0.36, w * 0.36, z + 0.42 + k * 0.16, z + 0.48 + k * 0.16)
    a = q.p(l * 0.2, 0, 0); B.cyl(M.gris_f, a[0], a[1], z + h, z + h + 0.16, 0.55, 16); B.cyl(M.noir, a[0], a[1], z + h + 0.1, z + h + 0.18, 0.46, 16)
    q.box(M.galva, l / 2, l / 2 + 0.9, -0.4, 0.4, z + 0.5, z + 1.15); q.box(M.galva, l / 2 + 0.55, l / 2 + 0.95, -0.44, 0.44, z, z + 1.19)


def tourelles(B, M, x0, y0, z, n, dx=1.6, dy=0.0):
    for i in range(n): x, y = x0 + i * dx, y0 + i * dy; B.cub(M.galva, x - 0.42, x + 0.42, y - 0.42, y + 0.42, z, z + 0.35); B.cyl(M.galva, x, y, z + 0.35, z + 0.7, 0.3, 14); B.frustum(M.acier, x, y, z + 0.7, z + 0.95, 0.52, 0.2, 14)


def lanterneaux(B, M, x0, x1, y0, y1, z, nx, ny, l=1.6, w=1.0):
    for i in range(nx):
        for j in range(ny): x, y = x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny; B.cub(M.blanc, x - l / 2, x + l / 2, y - w / 2, y + w / 2, z, z + 0.3); B.plaque_haut(M.sky, M.sky, [(x - l / 2 + .06, y - w / 2 + .06, z + 0.32), (x + l / 2 - .06, y - w / 2 + .06, z + 0.32), (x + l / 2 - .06, y + w / 2 - .06, z + 0.5), (x - l / 2 + .06, y + w / 2 - .06, z + 0.5)], 0.18)


def solaire(B, M, x0, x1, y0, y1, z, pas=2.0):
    """Champ solaire : rangées inclinées sur longrines posées, tournées vers −Y."""
    y = y0
    while y + 1.5 <= y1:
        n = int((x1 - x0) / 1.1); xa = x0
        for s in (0.15, 1.35): B.cub(M.beton, x0, x0 + n * 1.1, y + s - 0.1, y + s + 0.1, z, z + 0.14)
        for i in range(n): a = xa + i * 1.1; B.plaque_haut(M.pv, M.galva, [(a + .03, y, z + 0.2), (a + 1.07, y, z + 0.2), (a + 1.07, y + 1.5, z + 0.62), (a + .03, y + 1.5, z + 0.62)], 0.06)
        y += pas


def ossature(B, m, x0, x1, y0, y1, zs, nx=2, ny=1, e=0.2, croix=True):
    X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]; T = max(zs)
    for x in X:
        for y in Y: B.barre(m, (x, y, 0), (x, y, T), e)
    for z in zs:
        for y in Y: B.barre(m, (x0, y, z), (x1, y, z), e * 0.9)
        for x in X: B.barre(m, (x, y0, z), (x, y1, z), e * 0.9)
    if croix:
        zz = [0] + sorted(zs)
        for a, b in zip(zz, zz[1:]): B.barre(m, (X[0], y0, a), (X[1], y0, b), e * 0.5); B.barre(m, (x1, Y[0], a), (x1, Y[1], b), e * 0.5)


def garde(B, m, x0, x1, y0, y1, z, h=1.0, plancher=True):
    if plancher: B.cub(m, x0, x1, y0, y1, z - 0.1, z)
    for (p, q) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        for hh in (h, h * 0.5): B.barre(m, (*p, z + hh), (*q, z + hh), 0.05)
        n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / 1.5))
        for i in range(n): x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; B.barre(m, (x, y, z), (x, y, z + h), 0.05)


def echelle(B, m, x, y, z0, z1, crin=True):
    for s in (-0.22, 0.22): B.barre(m, (x + s, y, z0), (x + s, y, z1), 0.05)
    for i in range(int((z1 - z0) / 0.4)): B.barre(m, (x - 0.22, y, z0 + 0.3 + i * 0.4), (x + 0.22, y, z0 + 0.3 + i * 0.4), 0.035)
    if crin:
        for i in range(int((z1 - z0 - 2.2) / 1.1)):
            z = z0 + 2.3 + i * 1.1; P = [(x + 0.38 * math.cos(t), y - 0.38 - 0.38 * math.sin(t), z) for t in (0, 0.8, 1.57, 2.35, 3.14)]
            for a, b in zip(P, P[1:]): B.barre(m, a, b, 0.035)


def silo(B, M, x, y, h, r, mat=None, pieds=2.2, ech=True):
    """Silo à cône sur jupe ajourée, viroles, évent et échelle à crinoline."""
    m = mat or M.galva; n = 6
    for i in range(n): a = 6.2832 * i / n + 0.3; B.barre(M.acier, (x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a), 0), (x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a), pieds + 0.3), 0.2)
    B.cub(M.beton, x - r - 0.2, x + r + 0.2, y - r - 0.2, y + r + 0.2, 0, 0.25, 'z'); B.frustum(m, x, y, 0.9, pieds, 0.3, r, 24); B.cyl(m, x, y, pieds, h, r, 28); B.frustum(m, x, y, h, h + r * 0.45, r, 0.35, 28)
    z = pieds
    while z <= h: B.cyl(M.acier, x, y, z - 0.05, z + 0.05, r + 0.045, 28); z += 1.7
    B.cyl(M.acier, x, y, h + r * 0.45, h + r * 0.45 + 0.6, 0.2, 10)
    if ech: echelle(B, M.acier, x, y - r - 0.12, 0.3, h + 0.6)


def cuve(B, M, x, y, h, r, mat=None, rail=True):
    m = mat or M.blanc; B.cyl(M.beton, x, y, 0, 0.3, r + 0.3, 30); B.cyl(m, x, y, 0.3, h, r, 36); B.frustum(m, x, y, h, h + 0.35, r, 0.3, 36)
    for z in (h * 0.36, h * 0.68, h - 0.05): B.cyl(M.acier, x, y, z - 0.04, z + 0.04, r + 0.04, 36)
    if rail:
        n = max(8, int(r * 5))
        for i in range(n): a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; P = lambda t, z: (x + (r - 0.05) * math.cos(t), y + (r - 0.05) * math.sin(t), z); B.barre(M.acier, P(a, h), P(a, h + 0.95), 0.045); B.barre(M.acier, P(a, h + 0.95), P(b, h + 0.95), 0.045)
        echelle(B, M.acier, x + r * 0.5, y - r * 0.88 - 0.1, 0.3, h + 0.9)


def chem_brique(B, M, x, y, h, r=1.0, m=None, z0=0.0, fumee=True):
    m = m or M.br_r; B.cub(m, x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0, z0 + 2.4); B.cub(M.pierre5, x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z0 + 2.4, z0 + 2.65)
    B.lathe(m, x, y, [(r * 1.18, z0 + 2.6), (r * 0.80, h - 1.3)], 26, closed=False); B.lathe(m, x, y, [(r * 0.80, h - 1.3), (r * 1.0, h - 1.0), (r * 1.0, h - 0.45), (r * 0.9, h - 0.1), (r * 0.62, h - 0.1), (r * 0.6, h - 1.2)], 26, closed=False); B.cyl(M.noir, x, y, h - 1.3, h - 1.2, r * 0.6, 20)
    for z in (h * 0.42, h * 0.6, h * 0.78): B.cyl(M.gris_f, x, y, z, z + 0.12, r * (1.18 - 0.38 * (z - z0 - 2.6) / (h - 3.9 - z0)) + 0.04, 26)
    if fumee: B.fum.append((x, y, h, r * 0.8))


def chem_acier(B, M, x, y, h, r=0.5, z0=0.0, fumee=True, mat=None, bande=True):
    m = mat or M.galva; B.frustum(m, x, y, z0, z0 + 1.6, r * 1.5, r, 22); B.cyl(m, x, y, z0 + 1.6, h, r, 22, caps=False); B.cyl(M.noir, x, y, h - 0.5, h - 0.4, r * 0.95, 18)
    z = z0 + 3.5
    while z < h: B.cyl(M.acier, x, y, z, z + 0.1, r + 0.05, 22); z += 3.0
    if bande: B.cyl(M.rouge, x, y, h - 1.7, h - 0.5, r + 0.015, 22, caps=False); B.cyl(M.blanc, x, y, h - 2.9, h - 1.7, r + 0.015, 22, caps=False)
    echelle(B, M.acier, x + 0.0, y - r - 0.1, z0 + 0.5, h - 0.8, crin=False)
    if fumee: B.fum.append((x, y, h, r))


def rack(B, M, p0, p1, z, n=4, r=0.16, cols=None, pas=4.0):
    """Pont de tuyauteries : portiques, traverses, n conduites calorifugées."""
    a, b = V((*p0, 0)), V((*p1, 0)); d = (b - a).normalized(); w = V((-d.y, d.x, 0)); k = max(1, round((b - a).length / pas)); W = 0.55 * n; cols = cols or [M.galva, M.inox, M.t_vert, M.galva, M.rouille]
    for i in range(k + 1):
        q = a + (b - a) * i / k
        for s in (-W / 2 - 0.1, W / 2 + 0.1): B.barre(M.acier, q + w * s, q + w * s + V((0, 0, z + 0.9)), 0.2)
        for zz in (z, z + 0.85): B.barre(M.acier, q - w * (W / 2 + 0.25) + V((0, 0, zz - 0.18)), q + w * (W / 2 + 0.25) + V((0, 0, zz - 0.18)), 0.16)
    for j in range(n): o = w * ((j + 0.5) * W / n - W / 2); cylh(B, cols[j % len(cols)], a + o + V((0, 0, z + r)), b + o + V((0, 0, z + r)), r * (1 + 0.35 * (j % 2)), 10)
    for j in range(max(1, n - 2)): o = w * ((j + 1) * W / n - W / 2); cylh(B, cols[(j + 2) % len(cols)], a + o + V((0, 0, z + 0.85 + r)), b + o + V((0, 0, z + 0.85 + r)), r, 10)


def filtre(B, M, x, y, h=5.5, r=0):
    """Dépoussiéreur à manches : caisson sur pieds, trémies, gaine de sortie et ventilateur."""
    q = Loc(B, x, y, r); q.box(M.t_gris, -1.6, 1.6, -1.1, 1.1, h - 3.0, h)
    for u in (-1.5, 1.5):
        for v in (-1.0, 1.0): B.barre(M.acier, q.p(u, v, 0), q.p(u, v, h - 3), 0.18)
    for u in (-0.8, 0.8): c = q.p(u, 0, 0); B.frustum(M.t_gris, c[0], c[1], h - 4.4, h - 3.0, 0.2, 1.05, 4, rot=0.785, smooth=False)
    garde(B, M.jaune, min(q.p(-1.6, -1.1, 0)[0], q.p(1.6, 1.1, 0)[0]), max(q.p(-1.6, -1.1, 0)[0], q.p(1.6, 1.1, 0)[0]), min(q.p(-1.6, -1.1, 0)[1], q.p(1.6, 1.1, 0)[1]), max(q.p(-1.6, -1.1, 0)[1], q.p(1.6, 1.1, 0)[1]), h + 0.02, plancher=False)


def bureaux(B, M, rng, x0, x1, y0, y1, nf, m=None, hf=3.3, verre=False, memb=None):
    """Petit immeuble de bureaux de l'usine : bandeaux vitrés, entrée abritée, toit technique."""
    h = nf * hf + 0.4; m = m or M.enduit; murs(B, M, m, x0, x1, y0, y1, h, M.pierre5, 0.5); A, D = FY(y0, x0), FX(x1, y0)
    for F, W in ((A, x1 - x0), (D, y1 - y0)):
        for f in range(nf):
            z = f * hf
            if verre: bandeau_fen(B, M, F, 0.5, W - 0.5, z + 0.55, z + hf - 0.35, rng, 1.3, M.verre)
            else: bandeau_fen(B, M, F, 0.6, W - 0.6, z + 1.15, z + 2.75, rng, 1.25)
    u = (x1 - x0) * 0.5; boite_f(B, M.gris_f, A, u - 1.3, u + 1.3, 0, 2.7, -0.14, 0); boite_f(B, M.verre, A, u - 1.15, u - 0.05, 0.08, 2.55, -0.18, 0); boite_f(B, M.verre, A, u + 0.05, u + 1.15, 0.08, 2.55, -0.18, 0); boite_f(B, M.t_anth, A, u - 2.0, u + 2.0, 2.85, 3.05, -1.7, 0)
    for s in (-1.85, 1.85): q = A.p(u + s, 0, -1.55); B.cyl(M.gris_f, q.x, q.y, 0, 2.86, 0.06, 8)
    plat(B, M, m, x0, x1, y0, y1, h, 0.6, memb); cta(B, M, (x0 + x1) / 2, (y0 + y1) / 2 + 0.4, h, min(2.8, (x1 - x0) * 0.4), 1.5, 1.3); return h


# ------------------------------------------------------------------------------------------------ usines
def f1_a(B, M, rng):   # atelier de brique à sheds, un quai, cheminée de chaufferie
    a = b = 8.0; terrain(B, M, a, b); entree(B, M, a, b, -2.2, 4.6); x0, x1, y0, y1, h = -7.0, 4.2, -1.6, 7.0, 4.6
    murs(B, M, M.br_r, x0, x1, y0, y1, h, M.pierre5, 0.6); sheds(B, M, M.br_r, x0, x1, y0, y1, h, 3, 1.9); A, D = FY(y0, x0), FX(x1, y0); W = x1 - x0
    for i in range(4): boite_f(B, M.br_b, A, W * i / 3 - (0.45 if i == 3 else 0.0 if i == 0 else 0.22), W * i / 3 + (0.45 if i == 0 else 0.0 if i == 3 else 0.22), 0, h + 0.1, -0.16, 0)
    boite_f(B, M.pierre5, A, 0, W, h - 0.05, h + 0.12, -0.2, 0)
    for i in (0, 2): vitrage_atelier(B, M, A, W * i / 3 + 0.75, W * (i + 1) / 3 - 0.75, 1.3, 3.7, rng, -0.02); boite_f(B, M.pierre5, A, W * i / 3 + 0.6, W * (i + 1) / 3 - 0.6, 1.12, 1.27, -0.14, 0); boite_f(B, M.pierre5, A, W * i / 3 + 0.6, W * (i + 1) / 3 - 0.6, 3.75, 4.0, -0.08, 0)
    rideau(B, M, A, W / 3 + 0.6, W * 2 / 3 - 0.6, 3.5, M.t_vert, 0.02)
    for j in range(3): vitrage_atelier(B, M, D, 0.8 + j * 2.7, 2.9 + j * 2.7, 1.3, 3.6, rng, -0.02); boite_f(B, M.pierre5, D, 0.7 + j * 2.7, 3.0 + j * 2.7, 1.12, 1.27, -0.14, 0)
    descentes(B, M, D, (0.35, 8.4), h); chem_brique(B, M, 5.9, 5.6, 14.5, 0.72); conduite(B, M.galva, [(4.2, 5.6, 3.4), (5.2, 5.6, 3.4)], 0.35)
    fourgon(B, M, 1.3, -4.9, 2); palettes(B, M, rng, -6.6, -3.6, -4.4, -2.4); chariot(B, M, -2.2, -4.0, 2, True)
    for k, (x, y) in enumerate(((5.2, 0.2), (5.8, 0.2), (5.5, 0.75), (5.2, 1.4))): B.cyl((M.cont[0], M.rouille)[k % 2], x, y, 0, 0.9, 0.28, 14)
    massif(B, M, rng, 4.9, 6.7, -6.6, -4.2, 1, 4.2); cloture(B, M, (-7.3, -6.75), (-2.4, -6.75), 1.7); reprise(B, M, -1.2, 1.4, -6.2, -3.4)


def f1_b(B, M, rng):   # atelier contemporain : bardage gris clair et bandeau anthracite, bloc bureaux bardé de bois
    a = b = 8.0; terrain(B, M, a, b); entree(B, M, a, b, -6.4, 0.4); x0, x1, y0, y1, h = -7.0, 5.0, -0.6, 7.0, 5.2
    murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 0.9); pignon(B, M, M.t_clair, x0, x1, y0, y1, h, 1.0, 'x', sky=4); A, D = FY(y0, x0), FX(x1, y0)
    boite_f(B, M.t_anth, A, 0, x1 - x0, h - 1.0, h - 0.3, -0.06, 0); boite_f(B, M.t_anth, D, 0, y1 - y0, h - 1.0, h - 0.3, -0.06, 0)
    rideau(B, M, A, 0.9, 4.3, 3.7, M.gris_f, 0.02, 0.0); rideau(B, M, A, 5.2, 7.6, 3.1, M.gris_f, 0.02)
    X0, X1, Y0, Y1 = 1.4, 6.3, -4.2, -0.4; murs(B, M, M.lames5, X0, X1, Y0, Y1, 3.5, M.beton, 0.4); plat(B, M, M.t_anth, X0, X1, Y0, Y1, 3.5, 0.45); bandeau_fen(B, M, FY(Y0, X0), 0.5, 3.0, 1.0, 2.7, rng); porte(B, M, FY(Y0, X0), 3.95, 1.1); bandeau_fen(B, M, FX(X1, Y0), 0.6, 3.2, 1.0, 2.7, rng); cta(B, M, 3.7, -2.1, 3.5, 2.1, 1.3, 1.1)
    bandeau_fen(B, M, D, 0.7, 6.9, 2.4, 3.5, rng, 1.3, M.v_shed); descentes(B, M, D, (0.2, 7.4), h); silo(B, M, 6.35, 4.6, 7.4, 0.95, M.blanc, 1.9); conduite(B, M.galva, [(6.35, 4.6, 8.0), (5.6, 4.6, 8.3), (3.9, 4.6, 6.2)], 0.16); chem_acier(B, M, -5.4, 5.2, 9.6, 0.32, h + 0.5, True, bande=False)
    camion(B, M, -4.4, -5.0, 0, M.blanc, M.caisses[3], 4.2) if False else fourgon(B, M, -4.4, -4.5, 3); palettes(B, M, rng, -6.9, -5.4, -4.6, -1.6, h=2); chariot(B, M, -1.0, -2.6, 1)
    voiture(B, M, -0.2, -5.4, 1, rng); massif(B, M, rng, 1.4, 6.5, -6.7, -5.2, 2, 3.8); cloture(B, M, (6.7, 0.5), (6.7, 7.2), 1.7)


def f2_a(B, M, rng):   # filature réhabilitée : corps de brique à deux niveaux, halle à sheds, haute cheminée
    a, b = 16.0, 8.0; terrain(B, M, a, b); entree(B, M, a, b, 1.5, 10.5); h = 7.6; x0, x1, y0, y1 = -15.0, -5.4, -3.6, 7.0
    murs(B, M, M.br_o, x0, x1, y0, y1, h, M.pierre5, 0.7); A, D = FY(y0, x0), FX(x1, y0); W, W2 = x1 - x0, y1 - y0
    for F, w, n in ((A, W, 5), (D, W2, 5)):
        boite_f(B, M.pierre5, F, -0.1, w + 0.1, 3.75, 3.95, -0.12, 0); boite_f(B, M.pierre5, F, -0.2, w + 0.2, h - 0.2, h + 0.1, -0.28, 0)
        for i in range(n):
            u = w * (i + 0.5) / n
            for z in (0.95, 4.55): vitrage_atelier(B, M, F, u - 0.62, u + 0.62, z, z + 2.15, rng, -0.02, mx=0.42, mz=0.55); boite_f(B, M.pierre5, F, u - 0.78, u + 0.78, z - 0.16, z, -0.14, 0); boite_f(B, M.br_b, F, u - 0.78, u + 0.78, z + 2.15, z + 2.45, -0.07, 0)
            if i: boite_f(B, M.br_r, F, w * i / n - 0.17, w * i / n + 0.17, 0, h - 0.2, -0.1, 0)
    pignon(B, M, M.br_o, x0, x1, y0, y1, h, 2.5, 'y', L.mat_zinc_joint('zj', (0.20, 0.215, 0.235), 0.6, True), sky=3, faitage=False)
    X0, X1, Y0, Y1, H = -5.4, 12.6, 0.2, 7.0, 4.8; murs(B, M, M.br_o, X0, X1, Y0, Y1, H, M.pierre5, 0.7); sheds(B, M, M.br_o, X0, X1, Y0, Y1, H, 5, 2.0); A2, D2 = FY(Y0, X0), FX(X1, Y0); w = (X1 - X0) / 5
    for i in range(5):
        if i in (2, 3): rideau(B, M, A2, i * w + 0.55, (i + 1) * w - 0.35, 3.6, M.t_bleu, 0.02, 0.45 if i == 2 else 0)
        else: vitrage_atelier(B, M, A2, i * w + 0.6, (i + 1) * w - 0.45, 1.3, 3.9, rng, -0.02); boite_f(B, M.pierre5, A2, i * w + 0.5, (i + 1) * w - 0.35, 1.12, 1.28, -0.14, 0)
        boite_f(B, M.br_r, A2, (i + 1) * w - 0.2, (i + 1) * w + (0 if i == 4 else 0.2), 0, H + 0.05, -0.12, 0)
    for j in range(2): vitrage_atelier(B, M, D2, 0.8 + j * 3.2, 3.2 + j * 3.2, 1.3, 3.8, rng, -0.02)
    chem_brique(B, M, 14.1, 5.6, 21.0, 1.0); conduite(B, M.rouille, [(12.6, 5.6, 3.6), (13.2, 5.6, 3.6)], 0.5); camion(B, M, 5.2, -4.5, 0, M.blanc, M.caisses[3], 5.4); chariot(B, M, 2.9, -1.3, 3); palettes(B, M, rng, -4.8, -0.6, -3.0, -0.6, h=3)
    massif(B, M, rng, -14.8, -5.2, -6.7, -5.0, 3, 4.4); massif(B, M, rng, 11.8, 14.7, -6.7, -5.4, 1, 4.2); silo(B, M, 13.9, 1.6, 6.8, 0.95); reprise(B, M, -3.0, 2.0, -6.4, -4.2); bande(B, M.pj, -0.2, 11.4, -2.35, -2.23)


def f2_b(B, M, rng):   # usine moyenne contemporaine : deux halls bardés décalés, façade de bureaux, silos
    a, b = 16.0, 8.0; terrain(B, M, a, b); entree(B, M, a, b, -8.5, 3.0); x0, x1, y0, y1, h = -15.0, 3.0, -0.8, 7.0, 6.4
    murs(B, M, M.t_gris, x0, x1, y0, y1, h, M.beton, 1.0); plat(B, M, M.t_gris, x0, x1, y0, y1, h, 0.6, couv=M.t_bleu); A, D = FY(y0, x0), FX(x1, y0); boite_f(B, M.t_bleu, A, 0, x1 - x0, h - 1.1, h - 0.1, -0.05, 0)
    for i, u in enumerate((2.4, 6.6, 10.8)): quai(B, M, A, u, coul=M.blanc)
    rideau(B, M, A, 13.6, 16.8, 4.2, M.blanc, 0.02, 0.35); lanterneaux(B, M, x0 + 1, x1 - 6, y0 + 1, y1 - 1, h, 4, 2); cta(B, M, 0.2, 4.6, h, 3.2, 1.8, 1.6); cta(B, M, 0.2, 1.6, h, 3.2, 1.8, 1.6); conduite(B, M.galva, [(-2.6, 5.9, h + 0.5), (1.6, 5.9, h + 0.5)], 0.28)
    X0, X1, Y0, Y1 = 3.0, 12.4, -3.4, 7.0; H = bureaux(B, M, rng, X0, X1, Y0, Y1 - 5.0, 2, M.t_clair, 3.4, True, M.memb_c); murs(B, M, M.t_bleu, X0, X1, 2.0, Y1, 8.4, M.beton, 1.0); plat(B, M, M.t_bleu, X0, X1, 2.0, Y1, 8.4, 0.5); solaire(B, M, X0 + 0.9, X1 - 0.7, 2.7, 6.6, 8.4)
    bandeau_fen(B, M, FX(X1, 2.0), 0.7, 4.3, 5.4, 6.8, rng, 1.2, M.v_shed)
    for k, y in enumerate((5.4, 2.6)): silo(B, M, 14.1, y, 9.2, 1.15, M.blanc if k else M.galva, 2.4, ech=True)
    conduite(B, M.galva, [(14.1, 5.4, 9.9), (14.1, 5.4, 10.6), (14.1, 2.6, 10.6), (14.1, 2.6, 9.9)], 0.15); conduite(B, M.galva, [(14.1, 4.0, 10.6), (11.6, 4.0, 10.6), (11.6, 4.0, 8.4)], 0.15)
    camion(B, M, -8.4, -1.7, 3, M.blanc, M.caisses[4], 1.6) if False else None; camion(B, M, -12.6, -4.6, 0, M.cont[2], M.caisses[0], 6.6); chariot(B, M, -0.2, -2.6, 3); palettes(B, M, rng, 0.6, 2.4, -2.8, -1.4)
    places(B, M, rng, 6.0, -6.8, 3, 1, 0.9, 2.5, 2.9) if False else None; massif(B, M, rng, 4.0, 14.6, -6.6, -4.9, 4, 4.0); [bande(B, M.pj, u - 15 - 1.85, u - 15 - 1.75, -3.2, -1.5) for u in (2.4, 6.6, 10.8)]


def f3_a(B, M, rng):   # grande usine : halle de brique à sheds, halle de production bardée, chaufferie, silos, bureaux
    a = b = 16.0; terrain(B, M, a, b); entree(B, M, a, b, 1.0, 9.0); x0, x1, y0, y1, h = -15.0, 6.0, 3.4, 15.0, 6.6
    murs(B, M, M.br_r, x0, x1, y0, y1, h, M.pierre5, 0.9); sheds(B, M, M.br_r, x0, x1, y0, y1, h, 6, 2.3); A, D = FY(y0, x0), FX(x1, y0); w = (x1 - x0) / 6
    for i in range(6): vitrage_atelier(B, M, A, i * w + 0.6, (i + 1) * w - 0.6, 1.6, 5.4, rng, -0.02); boite_f(B, M.pierre5, A, i * w + 0.45, (i + 1) * w - 0.45, 1.4, 1.58, -0.14, 0); boite_f(B, M.br_b, A, (i + 1) * w - 0.24, (i + 1) * w + (0 if i == 5 else 0.24), 0, h + 0.05, -0.16, 0)
    X0, X1, Y0, Y1, H = -15.0, -1.2, -7.4, 3.4, 8.2; murs(B, M, M.t_gris, X0, X1, Y0, Y1, H, M.beton, 1.1); pignon(B, M, M.t_gris, X0, X1, Y0, Y1, H, 1.3, 'x', sky=5); A2, D2 = FY(Y0, X0), FX(X1, Y0)
    boite_f(B, M.t_anth, A2, 0, X1 - X0, H - 1.2, H - 0.35, -0.06, 0); boite_f(B, M.t_anth, D2, 0, Y1 - Y0, H - 1.2, H - 0.35, -0.06, 0)
    for u in (2.6, 6.8, 11.0): quai(B, M, A2, u, coul=M.blanc)
    bandeau_fen(B, M, A2, 0.8, X1 - X0 - 0.8, 5.5, 6.5, rng, 1.5, M.v_shed); rideau(B, M, D2, 1.0, 5.2, 4.8, M.blanc, 0.02, 0.5); bandeau_fen(B, M, D2, 6.2, 10.2, 4.6, 6.2, rng, 1.3, M.v_shed); descentes(B, M, A2, (0.15, 4.7, 8.9, 13.6), H)
    bureaux(B, M, rng, 6.6, 14.4, -4.6, 1.6, 3, M.enduit, 3.2); chem_brique(B, M, 13.4, 13.0, 25.0, 1.25); murs(B, M, M.br_b, 7.2, 11.6, 9.6, 14.6, 6.0, M.pierre5, 0.8); plat(B, M, M.br_b, 7.2, 11.6, 9.6, 14.6, 6.0, 0.5); conduite(B, M.rouille, [(11.6, 13.0, 4.6), (12.3, 13.0, 4.6)], 0.6); rideau(B, M, FX(11.6, 9.6), 0.8, 2.6, 3.2, M.t_vert, 0.02); vitrage_atelier(B, M, FY(9.6, 7.2), 0.7, 3.7, 1.5, 4.6, rng, -0.02)
    for k, y in enumerate((8.0, 5.4)): silo(B, M, 9.0 + 0 * k, y - 1.4, 9.6, 1.15, None, 2.6, ech=True)
    silo(B, M, 11.8, 6.6, 9.6, 1.15, M.blanc, 2.6); filtre(B, M, 13.6, 4.4, 6.2, 1); conduite(B, M.galva, [(9.0, 6.6, 10.4), (9.0, 6.6, 11.2), (9.0, 4.0, 11.2), (6.0, 4.0, 11.2), (6.0, 4.0, 8.4)], 0.2)
    camion(B, M, -12.4, -8.3, 3, M.blanc, M.caisses[3], 3.4) if False else None; camion(B, M, -8.2, -8.1, 3, M.blanc, M.caisses[3], 3.6); camion(B, M, -2.0, -11.6, 0, M.cont[2], M.caisses[4], 7.4); chariot(B, M, 0.6, -4.0, 0); palettes(B, M, rng, -14.6, -10.4, -11.0, -9.0, h=3)
    places(B, M, rng, 7.0, -13.8, 3, 1, 0.8); massif(B, M, rng, -14.8, -1.0, -14.7, -13.2, 5, 4.6); massif(B, M, rng, 6.6, 14.6, -7.6, -6.2, 3, 4.2); cloture(B, M, (15.0, 3), (15.0, 15), 1.9); reprise(B, M, 0.0, 5.0, -9.0, -5.0)


def f3_b(B, M, rng):   # grande usine récente : grande halle anthracite, tour de process, rack de tuyauteries, quais
    a = b = 16.0; terrain(B, M, a, b); entree(B, M, a, b, -3.0, 6.0); x0, x1, y0, y1, h = -15.0, 7.0, 0.0, 15.0, 8.0
    murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.2); plat(B, M, M.t_clair, x0, x1, y0, y1, h, 0.7, M.memb_c, M.t_anth); A, D = FY(y0, x0), FX(x1, y0); boite_f(B, M.t_anth, A, 0, 22, h - 1.4, h - 0.1, -0.05, 0); boite_f(B, M.t_anth, D, 0, 15, h - 1.4, h - 0.1, -0.05, 0)
    for i in range(4): quai(B, M, A, 2.6 + i * 4.0, coul=M.blanc)
    rideau(B, M, A, 17.4, 21.2, 5.0, M.gris_f, 0.02, 0.4); lanterneaux(B, M, x0 + 1, x1 - 9, y0 + 1, y1 - 1, h, 4, 3, 2.0, 1.1); [cta(B, M, 1.6, 3.0 + 3.6 * k, h, 3.6, 2.0, 1.7) for k in range(3)]; conduite(B, M.galva, [(4.3, 2.6, h + 0.8), (4.3, 13.0, h + 0.8)], 0.38); tourelles(B, M, -13.0, 13.8, h, 6, 2.0)
    murs(B, M, M.t_bleu, -15, -8.6, 8.2, 15, 14.0, None, z0=h); plat(B, M, M.t_bleu, -15, -8.6, 8.2, 15, 14.0, 0.6); bandeau_fen(B, M, FY(8.2, -15), 0.8, 5.6, 11.0, 12.6, rng, 1.2, M.v_shed); chem_acier(B, M, -10.0, 12.6, 20.0, 0.55, 14.0); chem_acier(B, M, -12.6, 12.6, 18.4, 0.45, 14.0)
    for k, y in enumerate((12.6, 8.9, 5.2)): cuve(B, M, 11.6, y, 6.4 - 0.5 * (k == 1), 1.55, (M.blanc, M.inox, M.blanc)[k])
    rack(B, M, (8.7, 1.2), (8.7, 14.2), 4.2, 3); [conduite(B, M.galva, [(8.7, y, 4.4), (10.4, y, 4.4), (10.4, y, 3.0)], 0.13) for y in (12.6, 8.9, 5.2)]; conduite(B, M.inox, [(8.2, 1.6, 5.2), (7.0, 1.6, 5.2)], 0.2)
    B.cub(M.beton, 13.7, 13.9, 3.0, 14.6, 0, 0.8); B.cub(M.beton, 9.6, 13.9, 3.0, 3.2, 0, 0.8); bureaux(B, M, rng, 7.6, 14.6, -9.4, -3.4, 2, M.t_anth, 3.4, True, M.memb_c)
    camion(B, M, -12.4, -0.9, 3, M.blanc, M.caisses[0], 6.0); camion(B, M, -4.4, -0.9, 3, M.cont[2], M.caisses[3], 6.0); palettes(B, M, rng, 0.4, 2.2, -3.6, -1.2, h=2); chariot(B, M, 4.4, -2.0, 1)
    massif(B, M, rng, -14.8, -4.6, -14.7, -12.8, 4, 4.6); massif(B, M, rng, 7.4, 14.7, -14.7, -13.2, 3, 4.4); places(B, M, rng, 0.2, -12.4 + 0.0, 0, 1); [bande(B, M.pj, x0 + 0.55 + i * 4.0, x0 + 0.65 + i * 4.0, -8.5, -0.8) for i in range(5)]; [voiture(B, M, 8.8 + 2.6 * i, -11.4, 1, rng) for i in range(2)]


def f4_a(B, M, rng):   # complexe industriel 3×3 : grandes halles, tour de process, parc de cuves, rack, chaufferie, quais
    a = b = 24.0; terrain(B, M, a, b); entree(B, M, a, b, -2.0, 7.0); entree(B, M, a, b, -20.0, -13.0); x0, x1, y0, y1, h = -22.8, 5.4, 6.0, 22.8, 10.0
    murs(B, M, M.t_gris, x0, x1, y0, y1, h, M.beton, 1.4); sheds(B, M, M.t_gris, x0, x1, y0, y1, h, 7, 2.8); A = FY(y0, x0); boite_f(B, M.t_anth, A, 0, x1 - x0, h - 1.5, h - 0.2, -0.05, 0)
    X0, X1, Y0, Y1, H = -22.8, -3.0, -9.2, 6.0, 8.2; murs(B, M, M.t_clair, X0, X1, Y0, Y1, H, M.beton, 1.2); plat(B, M, M.t_clair, X0, X1, Y0, Y1, H, 0.7, M.memb_c, M.t_anth); A2, D2 = FY(Y0, X0), FX(X1, Y0); boite_f(B, M.t_bleu, A2, 0, X1 - X0, H - 1.4, H - 0.2, -0.05, 0); boite_f(B, M.t_bleu, D2, 0, Y1 - Y0, H - 1.4, H - 0.2, -0.05, 0)
    for i in range(4): quai(B, M, A2, 2.6 + i * 4.8, coul=M.blanc)
    solaire(B, M, X0 + 1.2, X0 + 11.5, Y0 + 1.4, Y1 - 1.0, H); [cta(B, M, -6.8, -6.6 + 3.6 * k, H, 3.6, 2.0, 1.7) for k in range(3)]; rideau(B, M, D2, 2.0, 6.4, 5.0, M.blanc, 0.02, 0.4); bandeau_fen(B, M, D2, 8.0, 14.2, 3.4, 5.4, rng, 1.4, M.v_shed)
    # tour de process en ossature apparente
    ox0, ox1, oy0, oy1 = 8.0, 15.0, 11.5, 17.5; ossature(B, M.acier, ox0, ox1, oy0, oy1, (5, 10, 15), 2, 2, 0.32); [garde(B, M.jaune, ox0, ox1, oy0, oy1, z + 0.1) for z in (10, 15)]; B.cub(M.t_gris, ox0 + 0.6, ox1 - 0.6, oy0 + 0.6, oy1 - 0.6, 0.2, 4.6)
    for (x, y, r, z0, z1, m) in ((9.9, 13.0, 1.2, 5.2, 9.2, M.inox), (13.1, 13.0, 1.0, 5.2, 9.0, M.blanc), (10.2, 15.9, 1.1, 5.2, 14.0, M.inox), (13.2, 15.6, 1.2, 10.4, 14.2, M.galva), (10.0, 13.0, 0.8, 10.4, 18.5, M.inox)): B.lathe(m, x, y, [(0.3, z0), (r, z0 + 0.6), (r, z1 - 0.5), (r * 0.6, z1), (0.1, z1 + 0.1)], 24); [B.cyl(M.acier, x, y, zz, zz + 0.1, r + 0.04, 24) for zz in (z0 + 1.0, (z0 + z1) / 2, z1 - 0.9)]
    chem_acier(B, M, 19.6, 20.4, 31.0, 0.95); chem_acier(B, M, 16.6, 20.8, 27.0, 0.75); murs(B, M, M.t_anth, 8.2, 14.4, 18.6, 22.8, 8.0, M.beton, 1.0); plat(B, M, M.t_anth, 8.2, 14.4, 18.6, 22.8, 8.0, 0.5); conduite(B, M.galva, [(14.4, 20.8, 6.0), (15.9, 20.8, 6.0)], 0.7); conduite(B, M.galva, [(14.4, 19.6, 4.2), (18.7, 19.6, 4.2), (18.7, 20.4, 4.2)], 0.6)
    for i, (x, y, r) in enumerate(((19.4, 13.6, 2.7), (19.4, 7.2, 2.7), (13.2, 6.6, 2.2))): cuve(B, M, x, y, 7.4 - 1.0 * (i == 2), r, (M.blanc, M.blanc, M.inox)[i])
    for (p, q, r_, s) in ((10.2, 22.7, 3.4, 3.65), (22.45, 22.7, 3.4, 17.0)): B.cub(M.beton, p, q, r_, s, 0, 1.0)
    rack(B, M, (6.9, -1.0), (6.9, 21.0), 5.0, 4, 0.2); rack(B, M, (6.9, 9.6), (17.0, 9.6), 5.0, 3, 0.18); conduite(B, M.inox, [(6.4, -0.6, 6.0), (-3.0, -0.6, 6.0)], 0.24); conduite(B, M.galva, [(8.0, 14.0, 6.2), (6.9, 14.0, 6.2)], 0.3)
    bureaux(B, M, rng, 9.6, 21.6, -12.4, -5.4, 4, M.enduit, 3.3); silo(B, M, 1.6, 2.6, 12.2, 1.6, None, 3.0); silo(B, M, 1.6, -1.6, 12.2, 1.6, None, 3.0); conduite(B, M.galva, [(1.6, 2.6, 13.2), (1.6, 2.6, 14.2), (1.6, -1.6, 14.2), (1.6, -1.6, 13.2)], 0.22); conduite(B, M.galva, [(1.6, 0.5, 14.2), (1.6, 8.0, 14.2), (1.6, 8.0, 11.5)], 0.22)
    camion(B, M, -20.2, -10.1, 3, M.blanc, M.caisses[3], 7.2); camion(B, M, -10.6, -10.1, 3, M.cont[2], M.caisses[0], 7.2); camion(B, M, 4.2, -9.0, 1, None, M.caisses[4], 7.0, 'citerne'); palettes(B, M, rng, -5.6, -2.6, -14.0, -11.0, h=3); chariot(B, M, -1.0, -6.4, 0); [conteneur(B, M, -15.0, -18.4 + 2.7 * (i % 2), 0, 2.6 * (i // 2), i) for i in range(4)]
    places(B, M, rng, 9.6, -19.0, 5, 1, 0.85); massif(B, M, rng, 9.4, 22.6, -22.6, -20.6, 5, 5.0); massif(B, M, rng, -12.4, -2.6, -22.6, -21.0, 4, 4.8); cloture(B, M, (22.8, -4.5), (22.8, 3.0), 2.0); [bande(B, M.pj, X0 + 0.15 + i * 4.8, X0 + 0.27 + i * 4.8, -18.0, -9.8) for i in range(5)]; reprise(B, M, -1.0, 6.0, -20.0, -14.0)


def fonderie(B, M, rng):   # fonderie : halle haute de brique à lanterneau, four rougeoyant, cubilot et dépoussiérage
    a = b = 8.0; terrain(B, M, a, b, M.dalle); entree(B, M, a, b, -1.6, 5.4); x0, x1, y0, y1, h = -7.0, 2.6, -2.2, 7.0, 6.6
    murs(B, M, M.br_b, x0, x1, y0, y1, h, M.pierre5, 0.9); pignon(B, M, M.br_b, x0, x1, y0, y1, h, 1.7, 'x', M.toit_ox, faitage=False); ym = (y0 + y1) / 2
    B.cub(M.t_anth, x0 + 1, x1 - 1, ym - 1.3, ym + 1.3, h + 1.1, h + 2.7, 'z'); F = FY(ym - 1.3, x0 + 1); boite_f(B, M.v_allumee, F, 0.3, x1 - x0 - 2.3, h + 1.7, h + 2.5, -0.03, 0); [boite_f(B, M.gris_f, F, 0.3 + i * 0.73, 0.36 + i * 0.73, h + 1.7, h + 2.5, -0.06, 0) for i in range(11)]; B.plaque_haut(M.toit_ox, M.gris_f, [(x0 + 0.7, ym - 1.7, h + 2.65), (x1 - 0.7, ym - 1.7, h + 2.65), (x1 - 0.7, ym, h + 3.3), (x0 + 0.7, ym, h + 3.3)], 0.12); B.plaque_haut(M.toit_ox, M.gris_f, [(x0 + 0.7, ym + 1.7, h + 2.65), (x1 - 0.7, ym + 1.7, h + 2.65), (x1 - 0.7, ym, h + 3.3), (x0 + 0.7, ym, h + 3.3)], 0.12)
    A, D = FY(y0, x0), FX(x1, y0); boite_f(B, M.noir, A, 3.2, 6.4, 0, 4.2, -0.03, 0); boite_f(B, M.feu, A, 4.45, 5.15, 0.9, 1.5, -0.06, 0); boite_f(B, M.gris_f, A, 3.0, 3.2, 0, 4.4, -0.15, 0); boite_f(B, M.gris_f, A, 6.4, 6.6, 0, 4.4, -0.15, 0); boite_f(B, M.gris_f, A, 3.0, 6.6, 4.2, 4.5, -0.2, 0)
    for u in (0.7, 7.3): vitrage_atelier(B, M, A, u, u + 1.6, 1.6, 5.2, rng, -0.02, mat=M.v_allumee); boite_f(B, M.pierre5, A, u - 0.12, u + 1.72, 1.42, 1.58, -0.14, 0)
    for j in range(3): vitrage_atelier(B, M, D, 0.7 + j * 2.9, 2.6 + j * 2.9, 1.6, 5.2, rng, -0.02); boite_f(B, M.br_r, D, 2.75 + j * 2.9, 3.2 + j * 2.9, 0, h, -0.14, 0) if j < 2 else None
    B.cyl(M.rouille, 4.8, 4.9, 0, 9.0, 0.95, 22); B.frustum(M.rouille, 4.8, 4.9, 9.0, 10.2, 0.95, 0.5, 22); B.cyl(M.galva, 4.8, 4.9, 10.2, 15.6, 0.48, 20, caps=False); [B.cyl(M.acier, 4.8, 4.9, z, z + 0.14, 1.02, 22) for z in (1.2, 3.4, 5.6, 7.8)]; B.fum.append((4.8, 4.9, 15.6, 0.6)); garde(B, M.jaune, 3.5, 6.1, 3.6, 6.2, 6.6); [B.barre(M.acier, (x, y, 0), (x, y, 6.5), 0.18) for x in (3.6, 6.0) for y in (3.7, 6.1)]; echelle(B, M.acier, 5.9, 3.55, 0.2, 7.4)
    conduite(B, M.galva, [(4.8, 4.9, 12.0), (4.8, 1.6, 12.0), (4.8, 1.6, 5.8)], 0.32); filtre(B, M, 4.9, 0.9, 5.6, 0)
    for i, x in enumerate((-6.9, -4.6)): B.cub(M.beton, x, x + 0.18, -5.8, -3.4, 0, 1.5); B.frustum(M.mineral[i], x + 1.2, -4.5, 0, 1.35, 1.05, 0.15, 11, smooth=False)
    B.cub(M.beton, -6.9, -2.2, -3.4, -3.2, 0, 1.5); B.cub(M.beton, -2.3, -2.12, -5.8, -3.4, 0, 1.5); chariot(B, M, 0.4, -4.2, 1, False); [B.cub(M.inox, 2.6 + 0.8 * (i % 2), 3.3 + 0.8 * (i % 2), -4.4, -3.5, 0.02 + 0.3 * (i // 2), 0.28 + 0.3 * (i // 2)) for i in range(6)]; massif(B, M, rng, 5.0, 6.7, -6.6, -3.0, 1, 3.8)


def entrepot(B, M, rng):   # entrepôt de quartier : 1 case, deux quais, camion à quai
    a = b = 8.0; terrain(B, M, a, b); entree(B, M, a, b, -6.5, 5.5); x0, x1, y0, y1, h = -7.0, 6.2, 0.4, 7.0, 6.2
    murs(B, M, M.t_sable, x0, x1, y0, y1, h, M.beton, 1.1); pignon(B, M, M.t_sable, x0, x1, y0, y1, h, 1.0, 'x', sky=5); A, D = FY(y0, x0), FX(x1, y0); boite_f(B, M.t_rouge, A, 0, x1 - x0, h - 1.1, h - 0.35, -0.06, 0); boite_f(B, M.t_rouge, D, 0, y1 - y0, h - 1.1, h - 0.35, -0.06, 0)
    quai(B, M, A, 2.6); quai(B, M, A, 6.6); rideau(B, M, A, 9.2, 12.3, 4.1, M.blanc, 0.02, 0.4); porte(B, M, D, 1.2); bandeau_fen(B, M, D, 2.6, 6.0, 3.0, 4.2, rng, 1.1, M.v_shed)
    camion(B, M, -4.4, -0.6, 3, M.blanc, M.caisses[3], 3.0); chariot(B, M, 3.6, -1.6, 1); palettes(B, M, rng, 4.8, 6.4, -4.8, -1.8, h=3); [bande(B, M.pj, x, x + 0.1, -5.8, -0.5) for x in (-6.4, -2.45, 1.5)]; massif(B, M, rng, 5.6, 6.8, -6.7, -5.4, 1, 3.6)


def logistique(B, M, rng):   # plate-forme logistique 2×2 : grande nef blanche, sept quais, bureaux d'angle, solaire
    a = b = 16.0; terrain(B, M, a, b); entree(B, M, a, b, -12.0, -4.0); x0, x1, y0, y1, h = -15.0, 14.6, -1.6, 15.0, 9.2
    murs(B, M, M.t_clair, x0, x1, y0, y1, h, M.beton, 1.2); plat(B, M, M.t_clair, x0, x1, y0, y1, h, 0.7, M.memb_c, M.t_anth); A, D = FY(y0, x0), FX(x1, y0); boite_f(B, M.t_bleu, A, 0, x1 - x0, h - 2.0, h - 0.2, -0.05, 0); boite_f(B, M.t_bleu, D, 0, y1 - y0, h - 2.0, h - 0.2, -0.05, 0)
    for i in range(5): quai(B, M, A, 2.5 + i * 4.1)
    bureaux(B, M, rng, 6.6, 14.9, -5.4, 0.4, 2, M.t_anth, 3.4, True, M.memb_c); solaire(B, M, x0 + 1.4, 3.0, y0 + 1.4, y1 - 1.0, h); lanterneaux(B, M, 4.6, 13.4, 2.0, 14.0, h, 3, 4, 1.7, 1.1); descentes(B, M, D, (3.0, 8.0, 13.0), h); [boite_f(B, M.beton, D, u, u + 0.12, 0, h - 2.0, -0.06, 0) for u in (5.5, 11.0)]
    for i, m in ((0, M.blanc), (2, M.cont[2]), (3, M.blanc)): camion(B, M, x0 + 2.5 + i * 4.1, y0 - 0.9, 3, m, M.caisses[(3, 0, 0, 4)[i]], 6.4)
    [bande(B, M.pj, x0 + 0.4 + i * 4.1, x0 + 0.5 + i * 4.1, -9.6, y0 - 0.8) for i in range(6)]; places(B, M, rng, 5.6, -13.4, 3, 1, 0.9); massif(B, M, rng, 5.2, 14.6, -8.0, -6.6, 3, 4.4); massif(B, M, rng, -3.2, 14.6, -14.7, -13.7, 0); chariot(B, M, -6.2, -4.6, 0)


# ------------------------------------------------------------------------------------------------ magasins
def etal(B, M, rng, x, y, r, l=2.2):
    q = Loc(B, x, y, r)
    for v in (-0.3, 0.35): q.box(M.bois5, 0, l, v - 0.3, v + 0.3, 0.0 if v > 0 else 0.0, 0.85 if v > 0 else 0.55)
    n = int(l / 0.5)
    for i in range(n):
        for v, z in ((-0.3, 0.56), (0.35, 0.86)):
            m = rng.choice(M.fruits); u = 0.25 + i * (l - 0.1) / n; q.box(M.bois5, u - 0.21, u + 0.21, v - 0.27, v + 0.27, z, z + 0.12)
            for k in range(7): p = q.p(u + rng.uniform(-0.14, 0.14), v + rng.uniform(-0.2, 0.2), z + 0.17); B.sphere(m, *p, 0.085, 6)


def store(B, M, F, a, b, z, prof=1.3, mat=None):
    n = max(3, round((b - a) / 0.42)) | 1   # lés de toile alternés
    for i in range(n): u0, u1, m = a + (b - a) * i / n, a + (b - a) * (i + 1) / n, mat or (M.st_c if i % 2 else M.st_v); B.plaque_haut(m, m, [F.p(u0, z, 0), F.p(u1, z, 0), F.p(u1, z - 0.55, -prof), F.p(u0, z - 0.55, -prof)], 0.05); B.qo(m, [F.p(u0, z - 0.55, -prof), F.p(u1, z - 0.55, -prof), F.p(u1, z - 0.78, -prof), F.p(u0, z - 0.78, -prof)], F.n)


def vitrine(B, M, F, a, b, c, d, rng, cadre=None, pas=1.5, eclair=0.45):
    eclair *= 0.45
    cadre = cadre or M.gris_f; boite_f(B, cadre, F, a - 0.1, b + 0.1, c - 0.1, d + 0.1, -0.06, 0); n = max(1, round((b - a) / pas))
    for i in range(n): u0, u1 = a + (b - a) * i / n + 0.05, a + (b - a) * (i + 1) / n - 0.05; boite_f(B, M.vit_int if rng.random() < eclair * 1.6 else M.verre, F, u0, u1, c, d, -0.09, 0)


def s1_a(B, M, rng):   # épicerie-marché d'angle : rez-de-chaussée commercial, étage de brique, toit d'ardoise
    a = b = 8.0; terrain(B, M, a, b, M.sol_cour, 1.6); x0, x1, y0, y1 = -6.6, 4.6, -3.2, 6.6; h = 6.6; murs(B, M, M.br_o, x0, x1, y0, y1, h, M.pierre5, 0.5); A, D = FY(y0, x0), FX(x1, y0); vert = S('dev_vert', (0.045, 0.11, 0.085), 0.4)
    for F, W in ((A, x1 - x0), (D, y1 - y0)):
        boite_f(B, vert, F, 0.2, W - 0.2, 0.05, 3.55, -0.12, 0); boite_f(B, vert, F, 0.1, W - 0.1, 3.05, 3.65, -0.26, 0); boite_f(B, M.pierre5, F, -0.12, W + 0.12, 3.7, 3.9, -0.3, 0); vitrine(B, M, F, 0.6, W * 0.38, 0.75, 2.8, rng, vert); vitrine(B, M, F, W * 0.62, W - 0.6, 0.75, 2.8, rng, vert); boite_f(B, M.v_allumee, F, W * 0.43, W * 0.57, 0.1, 2.6, -0.16, 0)
        n = max(2, round(W / 2.3)); boite_f(B, M.pierre5, F, -0.15, W + 0.15, h - 0.22, h + 0.08, -0.3, 0)
        for i in range(n): u = W * (i + 0.5) / n; boite_f(B, M.pierre5, F, u - 0.72, u + 0.72, 4.3, 6.0, -0.06, 0); vitrage_atelier(B, M, F, u - 0.52, u + 0.52, 4.45, 5.85, rng, -0.07, M.blanc, 0.52, 0.7, M.v_sombre); boite_f(B, M.pierre5, F, u - 0.8, u + 0.8, 4.18, 4.32, -0.18, 0)
        store(B, M, F, 0.5, W - 0.5, 3.1, 1.5)
    pignon(B, M, M.br_o, x0, x1, y0, y1, h, 2.9, 'x', L.mat_zinc_joint('zs1', (0.13, 0.145, 0.165), 0.6), faitage=False); L.cheminee(B, M, 2.6, 3.4, h + 1.4, 2.6, 1.0, 0.7, 3, M.br_r)
    etal(B, M, rng, -5.9, -5.3, 0, 3.0); etal(B, M, rng, 0.2, -5.3, 0, 3.0); etal(B, M, rng, 6.4, -1.6, 1, 2.6); etal(B, M, rng, 6.4, 2.2, 1, 2.6); arbre(B, M, 6.7, -6.7, 4.6, 1.3, rng); [buisson(B, M, x, -6.9, 0.45, rng) for x in (-6.9, -1.4)]


def s1_b(B, M, rng):   # halle de marché : charpente apparente, verrière de faîtage, étals sous la halle
    a = b = 8.0; terrain(B, M, a, b, M.sol_cour, 1.6); x0, x1, y0, y1, h = -6.4, 5.6, -5.0, 5.8, 3.9; sol_plat(B, M.dalle, x0, x1, y0, y1, 0.02); acier = S('fonte5', (0.055, 0.095, 0.085), 0.45, 0.3)
    for i in range(5):
        for y in (y0 + 0.3, y1 - 0.3): x = x0 + 0.3 + (x1 - x0 - 0.6) * i / 4; B.cyl(M.pierre5, x, y, 0, 0.5, 0.26, 10); B.cyl(acier, x, y, 0.5, h, 0.12, 10); [B.barre(acier, (x, y, h - 0.9), (x + s, y, h - 0.05), 0.08) for s in (-0.8, 0.8)]
    [B.barre(acier, (x0, y, h), (x1, y, h), 0.26) for y in (y0 + 0.3, y1 - 0.3)]; [B.barre(acier, (x, y0, h), (x, y1, h), 0.26) for x in (x0 + 0.3, x1 - 0.3)]
    z = L.mat_zinc_joint('zj5', (0.27, 0.295, 0.315), 0.55); pignon(B, M, M.verre, x0, x1, y0, y1, h + 0.15, 2.5, 'x', z, faitage=False, deb=0.7); ym = (y0 + y1) / 2
    F = FX(x1, y0); [B.barre(acier, (x1 + 0.03, y0 + (y1 - y0) * i / 8, h + 0.15), (x1 + 0.03, y0 + (y1 - y0) * i / 8, h + 0.15 + 2.5 * (1 - abs(i - 4) / 4)), 0.08) for i in range(1, 8)]
    B.cub(M.verre, x0 + 1.2, x1 - 1.2, ym - 1.0, ym + 1.0, h + 2.0, h + 3.2, 'z'); [B.barre(acier, (x0 + 1.2 + i * 0.96, ym - 1.03, h + 2.2), (x0 + 1.2 + i * 0.96, ym - 1.03, h + 3.2), 0.06) for i in range(11)]; [B.plaque_haut(z, M.gris_f, [(x0 + 0.9, ym + s * 1.35, h + 3.15), (x1 - 0.9, ym + s * 1.35, h + 3.15), (x1 - 0.9, ym, h + 3.75), (x0 + 0.9, ym, h + 3.75)], 0.1) for s in (-1, 1)]
    B.cub(M.br_o, x0 + 0.8, x1 - 3.4, y1 - 2.6, y1 - 0.5, 0, 3.2); vitrine(B, M, FY(y1 - 2.6, x0 + 0.8), 0.5, 7.0, 0.7, 2.6, rng, acier, 1.4, 0.7)
    for i in range(4): etal(B, M, rng, x0 + 0.9 + i * 2.8, y0 + 0.9, 0, 2.2); etal(B, M, rng, x0 + 0.9 + i * 2.8, y0 + 3.6, 0, 2.2) if i < 4 else None
    [etal(B, M, rng, x1 - 0.7, y0 + 1.4 + i * 3.2, 1, 2.3) for i in range(3)]; fourgon(B, M, -4.2, -6.7, 0, M.caisses[5]) if False else None; arbre(B, M, 6.8, -6.8, 4.4, 1.2, rng); arbre(B, M, -7.0, -6.8, 4.4, 1.2, rng)


def _grande_surface(B, M, rng, a, niv, hyper):
    """Supermarché (2×2) ou hypermarché (3×3), trois niveaux : la façade d'entrée, l'abri et les équipements progressent."""
    b = a; terrain(B, M, a, b); d = 1.5 if hyper else 1.0; x0, x1, y1 = -a + 1.0, a - 1.6, b - 1.0; y0 = -0.10 * b if not hyper else -0.14 * b; h = 7.0 if hyper else 5.6; W = x1 - x0; entree(B, M, a, b, a * 0.35, a * 0.35 + 7.5)
    m = (M.t_clair, M.lames5, M.pierre5)[niv - 1]; ac = (M.t_vert, M.t_anth, M.t_anth)[niv - 1]; murs(B, M, m if niv > 1 else M.t_clair, x0, x1, y0, y1, h, M.pierre5, 0.8); plat(B, M, m if niv > 1 else M.t_clair, x0, x1, y0, y1, h, 0.8, M.memb_c if niv > 1 else M.memb, ac); A, D = FY(y0, x0), FX(x1, y0)
    if niv == 1: boite_f(B, ac, A, 0, W, h - 1.5, h + 0.75, -0.08, 0); boite_f(B, ac, D, 0, y1 - y0, h - 1.5, h + 0.75, -0.08, 0)
    e0, e1 = W * 0.52, W * 0.52 + (11 if hyper else 7.5); vitrine(B, M, A, 1.2, e0 - 1.2, 0.5, 3.4, rng, None, 1.8, 0.5); he = h + (2.2 if niv > 1 else 1.2)   # pavillon d'entrée
    px0, px1, py0 = x0 + e0, x0 + e1, y0 - (3.0 if hyper else 2.2); murs(B, M, M.beton_c if niv < 3 else M.t_anth, px0, px1, py0, y0 + 3.0, he, M.pierre5, 0.4); plat(B, M, M.beton_c if niv < 3 else M.t_anth, px0, px1, py0, y0 + 3.0, he, 0.4, None, M.t_anth); E = FY(py0, px0); w = px1 - px0
    nz = 3 if hyper else 2
    for k in range(nz + 0): vitrine(B, M, E, 0.7, w - 0.7, 0.15 + k * 2.55, 2.5 + k * 2.55, rng, None, 1.4, 0.6 if k == 0 else 0.35) if 2.5 + k * 2.55 < he - 0.4 else None
    vitrine(B, M, FX(px1, py0), 0.4, y0 - py0 - 0.3, 0.4, he - 1.6, rng, None, 1.3, 0.3); boite_f(B, ac, E, -0.6, w + 0.6, 2.75, 3.0, -2.6, 0); [B.cyl(M.gris_f, *E.p(u, 0, -2.35)[:2], 0, 2.76, 0.08, 8) for u in (-0.3, w / 3, w * 2 / 3, w + 0.3)]
    vitrine(B, M, A, e1 + 1.0, W - 0.8, 0.5, 3.4, rng, None, 1.8, 0.4) if W - e1 > 4 else None
    if niv > 1: boite_f(B, M.t_anth, A, 0.2, e0 - 0.4, 3.75, 3.95, -1.6, 0); [boite_f(B, M.gris_f, A, u, u + 0.08, 3.2, 3.76, -1.45, -1.38) for u in (1, e0 / 2, e0 - 1.4)]
    if niv == 3: solaire(B, M, x0 + 1.2, x0 + W * 0.62, y0 + 4.2, y1 - 1.2, h); lanterneaux(B, M, x0 + W * 0.66, x1 - 1.0, y0 + 4.5, y1 - 5.0, h, 2, 2)
    else: lanterneaux(B, M, x0 + 1.0, x0 + W * 0.62, y0 + 1.5, y1 - 1.0, h, 4 if hyper else 3, 3 if hyper else 2, 1.9, 1.1)
    if niv == 2: solaire(B, M, x0 + W * 0.64, x1 - 1.0, y0 + 4.2, y1 - 5.0, h)
    for k in range(3 if hyper else 2): cta(B, M, x1 - 2.6 - k * 4.4, y1 - 2.2, h, 3.2, 1.9, 1.6)
    n = 4 if hyper else 2   # flanc droit : livraisons
    for k in range(n): quai(B, M, D, (y1 - y0) * (0.42 + 0.52 * k / max(1, n - 1)) if n > 2 else (y1 - y0) * (0.55 + 0.3 * k), z=0.9) if False else boite_f(B, M.gris_f, D, (y1 - y0) * (k + 0.5) / n - 1.3, (y1 - y0) * (k + 0.5) / n + 1.3, 0.1, 3.2, -0.05, 0)
    descentes(B, M, D, [(y1 - y0) * k / n for k in range(1, n)], h)
    # parc de stationnement
    ry = -b + 1.6; pas = 2.6; nb = int((a * 1.32) / pas); prof = 4.8; rng2 = rng
    for r in range(2 if not hyper else 3):
        yy = ry + 0.2 + r * (prof + (3.6 if not hyper else 3.4))
        if yy + prof > py0 - 1.2: break
        places(B, M, rng2, -a + 1.8, yy, nb, 1, 0.68, pas, prof)
    ax = -a + 1.8 + nb * pas + 0.4; 
    if hyper: [massif(B, M, rng, -a + 1.4 + nb * pas / 2 * k + 0.5, -a + 1.4 + nb * pas / 2 * (k + 1) - 1.5, ry + prof + 0.35, ry + prof + 1.55, 3, 4.0) for k in range(2)]
    else: massif(B, M, rng, -a + 2.0, -a + 1.8 + nb * pas - 0.4, ry + prof + 0.3, ry + prof + 1.4, 3, 3.6)
    massif(B, M, rng, a - 2.9, a - 1.4, -b + 1.5, py0 - 0.5 if py0 + b > 6 else -b + 6, 3 if hyper else 2, 4.4)
    cx, cy = px0 - 4.2, y0 - 1.9; [B.barre(M.gris_f, (cx + i, cy + j, 0), (cx + i, cy + j, 2.1), 0.07) for i in (0, 3.2) for j in (0, 1.3)]; B.cub(M.sky, cx - 0.2, cx + 3.4, cy - 0.2, cy + 1.5, 2.1, 2.18)   # abri à chariots
    for k in range(6): B.barre(M.galva, (cx + 0.3 + k * 0.42, cy + 0.25, 0.95), (cx + 0.3 + k * 0.42, cy + 1.05, 0.95), 0.05); B.cub(M.galva, cx + 0.3 + k * 0.42, cx + 0.36 + k * 0.42, cy + 0.25, cy + 1.05, 0.45, 0.9)
    if niv > 1: [arbre(B, M, x0 + e0 * t, y0 - 1.6, 3.8, 1.0, rng) for t in (0.2, 0.5)]


def mega(B, M, rng):   # centre commercial 3×3 : volumes de pierre et de verre autour d'une verrière cintrée, terrasses plantées, parvis
    a = b = 24.0; terrain(B, M, a, b, M.dalle, 1.4); H = 11.0; vols = ((-22.8, -4.0, -3.0, 22.8, 11.0, M.pierre5), (4.6, 22.0, -5.0, 22.8, 9.2, M.beton_c), (-4.0, 4.6, 15.0, 22.8, 12.0, M.t_anth))
    for (x0, x1, y0, y1, h, m) in vols: murs(B, M, m, x0, x1, y0, y1, h, M.pierre5, 0.6); plat(B, M, m, x0, x1, y0, y1, h, 0.9, M.memb_c, M.t_anth)
    A, A2, D2 = FY(-3.0, -22.8), FY(-5.0, 4.6), FX(22.0, -5.0)
    for F, W, h in ((A, 18.8, 11.0), (A2, 17.4, 9.2), (D2, 27.8, 9.2)):
        n = round(W / 6.2)
        for i in range(n):
            u0, u1 = W * i / n + 0.5, W * (i + 1) / n - 0.5; vitrine(B, M, F, u0, u1, 0.25, 3.5, rng, None, 1.7, 0.6); boite_f(B, M.t_anth, F, u0 - 0.2, u1 + 0.2, 3.75, 3.95, -1.3, 0); vitrine(B, M, F, u0 + 0.3, u1 - 0.3, 5.1, h - 1.8, rng, None, 1.5, 0.25) if (i % 3 != 1) else [boite_f(B, M.lames5, F, u0 + 0.3 + j * 0.42, u0 + 0.5 + j * 0.42, 5.0, h - 1.4, -0.14, 0) for j in range(int((u1 - u0 - 0.6) / 0.42))]
    # verrière cintrée de l'atrium
    n = 14; xa, xb, r = -4.0, 4.6, 4.3; xm = (xa + xb) / 2; ys = [-6.0 + i * 21.0 / 14 for i in range(15)]; hb = 9.0; P = lambda t, y: V((xm - r * math.cos(math.pi * t), y, hb + r * 0.85 * math.sin(math.pi * t)))
    for i in range(14):
        for j in range(n): B.qo(M.verre if (i * 7 + j * 3) % 5 else M.sky, [P(j / n, ys[i]), P((j + 1) / n, ys[i]), P((j + 1) / n, ys[i + 1]), P(j / n, ys[i + 1])], (P((j + 0.5) / n, ys[i]) - V((xm, ys[i], hb))))
    for y in ys: [B.barre(M.blanc, P(j / n, y), P((j + 1) / n, y), 0.16) for j in range(n)]
    for j in range(0, n + 1, 2): B.barre(M.blanc, P(j / n, ys[0]), P(j / n, ys[-1]), 0.10)
    E = FY(-6.0, xa); B.cub(M.verre, xa, xb, -6.0, 15, 0.2, hb, 'zZY'); B.qo(M.verre, [P(j / n, -6.0) for j in range(n + 1)], (0, -1, 0)); [boite_f(B, M.blanc, E, u - 0.07, u + 0.07, 0.2, hb + r * 0.85 * math.sqrt(max(0, 1 - ((u - r) / r) ** 2)), -0.1, 0) for u in [0.07 + i * 8.46 / 6 for i in range(7)]]; [boite_f(B, M.blanc, E, 0, 8.6, z, z + 0.14, -0.1, 0) for z in (3.4, 6.2, hb)]; boite_f(B, M.v_allumee, E, 2.3, 6.3, 0.2, 3.2, -0.05, 0); boite_f(B, M.t_anth, E, 0.6, 8.0, 3.4, 3.65, -2.8, 0); [B.cyl(M.blanc, *E.p(u, 0, -2.5)[:2], 0, 3.4, 0.1, 10) for u in (1.0, 7.6)]
    solaire(B, M, -21.4, -9.0, 4.0, 21.4, 11.0); [cta(B, M, -6.4, 2.0 + 4.0 * k, 11.0, 3.2, 2.0, 1.7, 1) for k in range(4)]; massif_toit = [(6.0, 20.6, -3.8, 3.6)]
    for (x0, x1, y0, y1) in massif_toit: B.cub(M.gazon, x0, x1, y0, y1, 9.2, 9.45); [buisson(B, M, x0 + 1 + i * 1.6, y0 + 1.2, 0.01, rng) if False else None for i in range(3)]; B.cub(M.bois5, x0 + 5, x1 - 5, y0 + 2, y1 - 1.5, 9.45, 9.55)
    lanterneaux(B, M, 6.0, 20.6, 6.0, 21.0, 9.2, 4, 4, 1.9, 1.2)
    for k in range(3): massif(B, M, rng, -21.6 + k * 6.2, -17.2 + k * 6.2, -8.6, -6.6, 2, 4.6)
    for k in range(2): massif(B, M, rng, 7.0 + k * 7.0, 11.8 + k * 7.0, -9.8, -8.0, 2, 4.6)
    B.cyl(M.pierre5, 0.3, -13.0, 0, 0.55, 2.6, 36); B.cyl(S('eau5', (0.09, 0.20, 0.24), 0.05, bevel=0), 0.3, -13.0, 0.5, 0.58, 2.25, 36); B.cyl(M.pierre5, 0.3, -13.0, 0.5, 1.3, 0.4, 20)
    B.cub(M.enrobe, -22.4, 22.4, -22.4, -16.4, 0, 0.02, 'z'); places(B, M, rng, -21.8, -22.2, 7, 1, 0.75); places(B, M, rng, 5.0, -22.2, 6, 1, 0.75); entree(B, M, a, b, -2.6, 4.0, 1.4); [arbre(B, M, x, -15.4, 5.0, 1.5, rng) for x in (-20, -14, -8, 8, 14, 20)]; [B.cub(M.bois5, x, x + 2, -11.4, -10.9, 0.4, 0.5) for x in (-6, 5)]


def port(B, M, rng):   # terminal à conteneurs 2×2 : piles, portique sur pneus, bureaux, atelier
    a = b = 16.0; terrain(B, M, a, b, M.dalle, 0.9); rnd = rng
    for i in range(3):
        for j in range(5):
            for k in range(rnd.randint(2, 4)): conteneur(B, M, -14.6 + i * 6.35, 13.2 - j * 2.75, 0, 2.6 * k, rnd.randrange(5))
    x0, x1, y0, y1, z = -8.6, 1.2, -0.2, 15.2, 13.4; jb = S('portique5', (0.12, 0.20, 0.30), 0.5, 0.2)
    for x in (-8.55, -2.1):
        for y in (y0, y1): B.barre(jb, (x, y, 0.6), (x, y, z), 0.6); [Loc(B, x + s, y, 0).roue(M.noir, 0, 0, 0.6, 0.5, M.galva) for s in (-0.8, 0.8)]
        B.barre(jb, (x, y0, z), (x, y1, z), 0.85); garde(B, M.jaune, x - 0.5, x + 0.5, y0, y1, z + 0.5, 0.9, False)
    for y in (y0, y1): B.barre(jb, (-8.55, y, z), (-2.1, y, z), 0.6); B.barre(jb, (-8.55, y, 1.0), (-2.1, y, 1.0), 0.5)
    B.cub(M.jaune, -8.9, -1.8, 5.4, 7.6, z + 0.5, z + 1.5); B.cub(M.blanc, -3.4, -1.6, 4.2, 5.6, z - 1.9, z + 0.2); B.cub(M.v_sombre, -3.3, -1.55, 4.15, 5.5, z - 1.5, z - 0.6); [B.barre(M.noir, (x, y, z + 0.5), (x, y, 11.1), 0.06) for x in (-7.6, -2.6) for y in (6.0, 7.0)]; conteneur(B, M, -8.1, 6.5, 0, 8.4, 4); B.cub(M.jaune, -8.0, -2.1, 5.6, 7.4, 11.0, 11.2)
    murs(B, M, M.t_gris, 5.6, 14.6, 4.6, 15.0, 6.4, M.beton, 1.0); pignon(B, M, M.t_gris, 5.6, 14.6, 4.6, 15.0, 6.4, 1.2, 'y', sky=4); rideau(B, M, FY(4.6, 5.6), 0.9, 4.2, 4.6, M.t_bleu, 0.02, 0.4); rideau(B, M, FY(4.6, 5.6), 5.0, 8.2, 4.6, M.t_bleu, 0.02); bandeau_fen(B, M, FX(14.6, 4.6), 0.8, 9.4, 3.2, 4.6, rng, 1.4, M.v_shed); bureaux(B, M, rng, 6.4, 14.2, -9.0, -3.2, 3, M.beton_c, 3.2, True, M.memb_c)
    camion(B, M, -13.6, -5.4, 0, M.cont[1], M.caisses[0], 6.4); camion(B, M, 3.2, -11.6, 2, M.cont[0], M.caisses[4], 6.4); [bande(B, M.pj, -14.8, 4.0, y, y + 0.12) for y in (-3.4, -7.4, -13.4)]; places(B, M, rng, 6.4, -14.6, 3, 1, 0.8); [(B.barre(M.galva, (x, y, 0), (x, y, 15.0), 0.22), B.cub(M.blanc, x - 0.8, x + 0.8, y - 0.25, y + 0.25, 14.8, 15.1)) for (x, y) in ((4.4, 14.6), (4.4, -2.0), (-15.0, -9.6))]; B.cub(M.noir, 14.9, 15.6, -14, 14, 0.13, 0.5)


CAT = {   # id : (cases x, cases y, fonction, px par case)
    'f1_a': (1, 1, f1_a, 560), 'f1_b': (1, 1, f1_b, 560), 'f2_a': (2, 1, f2_a, 470), 'f2_b': (2, 1, f2_b, 470), 'f3_a': (2, 2, f3_a, 430), 'f3_b': (2, 2, f3_b, 430), 'f4_a': (3, 3, f4_a, 350), 'fonderie': (1, 1, fonderie, 560), 'entrepot': (1, 1, entrepot, 560), 'logistique': (2, 2, logistique, 430),
    's1_a': (1, 1, s1_a, 560), 's1_b': (1, 1, s1_b, 560), 'mega': (3, 3, mega, 350), 'port': (2, 2, port, 430)}
for n_ in (1, 2, 3): CAT['s2_n%d' % n_] = (2, 2, (lambda k: lambda B, M, r: _grande_surface(B, M, r, 16.0, k, False))(n_), 430); CAT['s3_n%d' % n_] = (3, 3, (lambda k: lambda B, M, r: _grande_surface(B, M, r, 24.0, k, True))(n_), 350)


def rendre(id_, ppc, samples, out, soleil=5.0, ciel=0.05):
    cx, cy, fn, p0 = CAT[id_]; ppc = ppc or p0; graine = sum(map(ord, id_)) + 5
    def scene(ppc_, sm, hm):
        cam = C.camera_case(CASE, (cx, cy), ppc_, hm, marge_px=int(24 * ppc_ / 396)); sc, co = L.preparer(cam, sm, soleil, ciel); ok, mes = C.verifier_camera(sc, co, cam, CASE, (cx, cy), ppc_)
        if not ok: raise RuntimeError('caméra : %s' % (mes,))
        B = Bt(id_); B.fum = []; fn(B, matieres(), random.Random(graine)); return sc, co, cam, B
    sc, co, cam, B = scene(200, 8, 30.0); top = max(v[2] for sl in B.g.values() for v in sl['v']); sc, co, cam, B = scene(ppc, samples, top + 1.0)
    B.finish(sc.collection, recalc=False); f = os.path.join(out, 'u5_%s.png' % id_); C.rendre(sc, f); G.post(f)
    from bpy_extras.object_utils import world_to_camera_view as wv; W, H = cam['res']; F = []
    for (x, y, z, r) in B.fum: q = wv(sc, co, V((x, y, z))); F.append([round(q.x * W, 1), round((1 - q.y) * H, 1), round(r * ppc / (CASE * 1.4142), 1)])
    json.dump({'id': id_, 'cases': [cx, cy], 'ppc': ppc, 'res': [W, H], 'fum': F}, open(f[:-4] + '.json', 'w')); print('OK', id_, W, H, round(top, 1), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=48); ap.add_argument('--out', default='/tmp/u5'); ap.add_argument('--liste', action='store_true'); a = ap.parse_args()
    if a.liste: print(' '.join(CAT)); sys.exit()
    os.makedirs(a.out, exist_ok=True)
    for i in (a.id.split(',') if a.id else CAT): rendre(i, a.ppc, a.samples, a.out)
