#!/usr/bin/env python3
"""Briques Blender pour la laiterie « dans l'axe » : repère (X, Y, Z) = (u, -v, z) du jeu, helpers de géométrie (boîtes, tubes, clôtures, polygones), matériaux procéduraux,
vache 3D procédurale (Holstein, 4 poses : debout / tête basse / marche / couchée), caméra calée sur la projection du gabarit (pixels du gabarit = pixels de l'image).
Ne se lance pas seul.  python3 (module bpy) : nice -n 10 python3 blender_laiterie_axe.py ..."""
import math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import blender_iso_commun as BC
from blender_iso_commun import Builder, mat_simple, mat_metal, mat_gravier, mat_gazon, _n, _lk, _principled, _rgba, coords_triplanaires, _bevel

def P(u, v, z=0.0): return (u, -v, z)


# --------------------------------------------------------------------------------------------------------------------------- géométrie
def box_uv(B, mat, u0, v0, u1, v1, z0, z1): B.box(mat, min(u0, u1), max(u0, u1), -max(v0, v1), -min(v0, v1), z0, z1)
def flat(B, mat, u0, v0, u1, v1, z0, ep=0.02): box_uv(B, mat, u0, v0, u1, v1, z0, z0 + ep)


def cyl(B, mat, a, b, r, seg=10, r1=None, caps=True, smooth=True):
    """Cylindre / tronc de cône entre deux points monde (X, Y, Z)."""
    a = Vector(a); b = Vector(b); ax = b - a; ln = ax.length
    if ln < 1e-6: return
    ax /= ln; t = ax.cross(Vector((0, 0, 1))); t = t.normalized() if t.length > 1e-6 else Vector((1, 0, 0)); s = ax.cross(t).normalized(); r1 = r if r1 is None else r1
    v = []
    for p, rr in ((a, r), (b, r1)):
        for i in range(seg):
            an = 2 * math.pi * i / seg; v.append(tuple(p + rr * (math.cos(an) * t + math.sin(an) * s)))
    f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    B.add(mat, v, f, smooth)
    if caps:
        B.add(mat, v, [tuple(reversed(range(seg)))], False); B.add(mat, v, [tuple(range(seg, 2 * seg))], False)


def tube_uv(B, mat, p, q, r, seg=6): cyl(B, mat, P(*p), P(*q), r, seg)


def ellipsoid(B, mat, c, rx, ry, rz, n=10, seg=14, xf=None):
    """Ellipsoïde autour de c (repère local, x = avant) ; xf(p) transforme en monde."""
    prof = [(math.sin(math.pi * k / n), -math.cos(math.pi * k / n)) for k in range(0, n + 1)]
    v = []; f = []
    for (s_, c_) in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg; p = (c[0] + rx * c_ * 1.0, c[1] + ry * s_ * math.cos(a), c[2] + rz * s_ * math.sin(a)); v.append(xf(p) if xf else p)
    # axe local = x
    for k in range(n):
        for i in range(seg):
            j = (i + 1) % seg; f.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    B.add(mat, v, f, True)


def fence_uv(B, mat_post, mat_rail, pts, h=1.3, rails=3, r_post=0.045, pas=2.5, r_rail=0.025):
    for (a, b) in zip(pts[:-1], pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(round(ln / pas)))
        for k in range(n + 1):
            u = a[0] + (b[0] - a[0]) * k / n; v = a[1] + (b[1] - a[1]) * k / n; cyl(B, mat_post, P(u, v, 0), P(u, v, h), r_post, 6)
        for j in range(rails):
            z = h * (0.28 + 0.72 * j / max(1, rails - 1)); cyl(B, mat_rail, P(a[0], a[1], z), P(b[0], b[1], z), r_rail, 6)


def poly_uv(B, mat, pts, z0, z1):
    B.extrude(mat, [(u, -v) for (u, v) in pts], (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), z0, z1)


def gable_uv(B, mat, u0, u1, v0, v1, z_e, z_f, ep=0.25, axe='v', sur=0.45):
    """Toit à deux pans (dalle d'épaisseur ep), faîtage le long de `axe`; débords `sur`."""
    um = (u0 + u1) / 2; vm = (v0 + v1) / 2
    if axe == 'v':
        for (ua, ub) in ((u0 - sur, um), (u1 + sur, um)):
            za = z_e - 0.18 * (abs(ua - um) - (um - u0)) / max(1e-6, (um - u0)) * 0 + 0.0
            zz = z_e - sur * (z_f - z_e) / (um - u0) if ua < um else z_e - sur * (z_f - z_e) / (u1 - um)
            poly = [(ua, zz), (um, z_f), (um, z_f + ep), (ua, zz + ep)]
            B.extrude(mat, poly, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v0 - sur, v1 + sur)
    else:
        for (va, vb) in ((v0 - sur, vm), (v1 + sur, vm)):
            zz = z_e - sur * (z_f - z_e) / (vm - v0) if va < vm else z_e - sur * (z_f - z_e) / (v1 - vm)
            poly = [(va, zz), (vm, z_f), (vm, z_f + ep), (va, zz + ep)]
            B.extrude(mat, [(-a, b) for (a, b) in poly], (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), u0 - sur, u1 + sur)


def gable_wall_uv(B, mat, u0, u1, v, z_e, z_f, ep=0.3, face='v'):
    """Pignon (mur triangulaire) à v = const (face='v') : pentagone u..u, z_e, faîte."""
    um = (u0 + u1) / 2
    B.extrude(mat, [(u0, 0), (u1, 0), (u1, z_e), (um, z_f), (u0, z_e)], (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), v, v + ep)


# --------------------------------------------------------------------------------------------------------------------------- matériaux
def mat_bruit(nom, c1, c2, echelle=1.0, rug=0.8, bump=0.0, bscale=40.0, fin=0.0, metal=0.0, detail=5.0, bevel=0.0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=metal)
    co = coords_triplanaires(nt)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = echelle; nz.inputs['Detail'].default_value = detail
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, nz.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    col = mx.outputs[2]
    if fin > 0:
        n2 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, n2.inputs['Vector']); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 3.0
        mm = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = fin; _lk(nt, col, mm.inputs[6]); _lk(nt, n2.outputs['Color'], mm.inputs[7]); col = mm.outputs[2]
    _lk(nt, col, p.inputs['Base Color'])
    if bump > 0:
        n3 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, n3.inputs['Vector']); n3.inputs['Scale'].default_value = bscale; n3.inputs['Detail'].default_value = 4.0
        bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.03; _lk(nt, n3.outputs['Fac'], bp.inputs['Height'])
        if bevel:
            bv = _bevel(nt, bevel, 3); _lk(nt, bv.outputs[0], bp.inputs['Normal'])
        _lk(nt, bp.outputs[0], p.inputs['Normal'])
    elif bevel:
        bv = _bevel(nt, bevel, 3); _lk(nt, bv.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_tole(nom, couleur, pas=0.2, bump=0.5, rug=0.45, metal=0.5):
    """Tôle nervurée (toit / bardage) : bosse en sinusoïde le long de la pente (coordonnée monde X+Y)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=metal); p.inputs['Base Color'].default_value = _rgba(couleur)
    g = _n(nt, 'ShaderNodeNewGeometry'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, g.outputs['Position'], sp.inputs[0])
    a = _n(nt, 'ShaderNodeMath', operation='ADD'); _lk(nt, sp.outputs['X'], a.inputs[0]); _lk(nt, sp.outputs['Y'], a.inputs[1])
    s = _n(nt, 'ShaderNodeMath', operation='MULTIPLY'); _lk(nt, a.outputs[0], s.inputs[0]); s.inputs[1].default_value = 2 * math.pi / pas
    w = _n(nt, 'ShaderNodeMath', operation='SINE'); _lk(nt, s.outputs[0], w.inputs[0])
    w2 = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, w.outputs[0], w2.inputs[0]); w2.inputs[1].default_value = 0.5; w2.inputs[2].default_value = 0.5
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, g.outputs['Position'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 0.6
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 0.22; mx.inputs[6].default_value = _rgba(couleur); _lk(nt, nz.outputs['Color'], mx.inputs[7]); _lk(nt, mx.outputs[2], p.inputs['Base Color'])
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.04; _lk(nt, w2.outputs[0], bp.inputs['Height']); _lk(nt, bp.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_crepi(nom, couleur, bump=0.25):
    return mat_bruit(nom, tuple(c * 0.93 for c in couleur), couleur, echelle=3.0, rug=0.9, bump=bump, bscale=60.0, fin=0.12, bevel=0.02)


def mat_vache(nom, noir=(0.012, 0.011, 0.011), blanc=(0.82, 0.80, 0.76), seuil=0.52, echelle=0.8):
    """Robe Holstein : taches (bruit seuillé, coordonnées d'OBJET décalées par un aléa d'objet), un seul matériau pour toutes les vaches."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=0.62)
    tc = _n(nt, 'ShaderNodeTexCoord'); oi = _n(nt, 'ShaderNodeObjectInfo')
    ad = _n(nt, 'ShaderNodeVectorMath', operation='ADD'); _lk(nt, tc.outputs['Object'], ad.inputs[0])
    rr = _n(nt, 'ShaderNodeVectorMath', operation='SCALE'); rr.inputs['Scale'].default_value = 50.0; sx = _n(nt, 'ShaderNodeCombineXYZ'); _lk(nt, oi.outputs['Random'], sx.inputs['X']); _lk(nt, oi.outputs['Random'], sx.inputs['Y']); _lk(nt, oi.outputs['Random'], sx.inputs['Z'])
    _lk(nt, sx.outputs[0], rr.inputs[0]); _lk(nt, rr.outputs[0], ad.inputs[1])
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, ad.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = echelle; nz.inputs['Detail'].default_value = 3.0; nz.inputs['Roughness'].default_value = 0.6
    cr = _n(nt, 'ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'LINEAR'; cr.color_ramp.elements[0].position = seuil - 0.015; cr.color_ramp.elements[1].position = seuil + 0.015
    cr.color_ramp.elements[0].color = _rgba(noir); cr.color_ramp.elements[1].color = _rgba(blanc); _lk(nt, nz.outputs['Fac'], cr.inputs['Fac'])
    nz2 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, tc.outputs['Object'], nz2.inputs['Vector']); nz2.inputs['Scale'].default_value = 120.0
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.01; _lk(nt, nz2.outputs['Fac'], bp.inputs['Height']); _lk(nt, bp.outputs[0], p.inputs['Normal'])
    _lk(nt, cr.outputs[0], p.inputs['Base Color']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mats():
    M = {}
    M['beton'] = mat_bruit('beton', (0.50, 0.49, 0.46), (0.60, 0.59, 0.55), 0.9, 0.85, 0.5, 60.0, 0.15)
    M['beton_clair'] = mat_bruit('beton_clair', (0.60, 0.59, 0.56), (0.68, 0.67, 0.63), 1.1, 0.8, 0.35, 70.0, 0.1)
    M['beton_sombre'] = mat_bruit('beton_sombre', (0.33, 0.32, 0.30), (0.42, 0.40, 0.37), 1.4, 0.85, 0.5, 50.0, 0.2)
    M['fumier'] = mat_bruit('fumier', (0.16, 0.115, 0.07), (0.26, 0.19, 0.11), 2.5, 0.40, 0.6, 30.0, 0.25)
    M['mur'] = mat_crepi('mur', (0.86, 0.82, 0.70))
    M['mur_blanc'] = mat_crepi('mur_blanc', (0.90, 0.90, 0.88))
    M['toit'] = mat_tole('toit', (0.34, 0.36, 0.38), 0.22, 0.6)
    M['toit_clair'] = mat_tole('toit_clair', (0.58, 0.60, 0.61), 0.2, 0.5)
    M['galva'] = mat_metal('galva', (0.62, 0.64, 0.66), 0.38, bevel=0.01)
    M['inox'] = mat_metal('inox', (0.78, 0.80, 0.82), 0.2, bevel=0.01, bruit=0.1)
    M['inox_mat'] = mat_metal('inox_mat', (0.70, 0.72, 0.74), 0.32, bevel=0.01, bruit=0.12)
    M['vert'] = mat_simple('vert', (0.05, 0.27, 0.16), 0.5, 0.2, bevel=0.01)
    M['etiquette'] = mat_simple('etiquette', (0.95, 0.95, 0.92), 0.6, 0.0, bevel=0.0)
    M['cadre'] = mat_simple('cadre_porte', (0.66, 0.68, 0.70), 0.45, 0.0, bevel=0.01)
    M['fantome'] = mat_simple('mur_fantome', (0.80, 0.82, 0.78), 0.7, 0.0, bevel=0.0, alpha=0.14)
    M['tuyau_lait'] = mat_simple('tuyau_lait', (0.07, 0.30, 0.78), 0.30, 0.0, bevel=0.0)
    M['fantome_leger'] = mat_simple('mur_fantome_leger', (0.80, 0.82, 0.78), 0.7, 0.0, bevel=0.0, alpha=0.05)
    M['verre_fant'] = mat_simple('verre_fantome', (0.62, 0.78, 0.84), 0.08, 0.0, bevel=0.0, alpha=0.09)
    M['jaune'] = mat_simple('jaune', (0.90, 0.72, 0.05), 0.5, 0.0, bevel=0.01)
    M['bleu'] = mat_simple('bleu', (0.08, 0.28, 0.62), 0.45, 0.1, bevel=0.01)
    M['bleu_eau'] = mat_simple('bleu_eau', (0.14, 0.36, 0.52), 0.05, 0.0, bevel=0.0, extra={'Transmission Weight': 0.0})
    M['paille'] = mat_bruit('paille', (0.80, 0.66, 0.34), (0.92, 0.79, 0.45), 14.0, 0.95, 0.8, 90.0, 0.30, detail=2.0)
    M['foin'] = mat_bruit('foin', (0.55, 0.45, 0.18), (0.74, 0.62, 0.26), 12.0, 0.95, 0.8, 80.0, 0.35, detail=2.0)
    M['foin_vert'] = mat_bruit('foin_vert', (0.28, 0.32, 0.10), (0.44, 0.48, 0.16), 10.0, 0.95, 0.8, 70.0, 0.3, detail=2.0)
    M['ensilage'] = mat_bruit('ensilage', (0.52, 0.50, 0.16), (0.66, 0.62, 0.22), 8.0, 0.9, 0.6, 50.0, 0.3)
    M['bache'] = mat_simple('bache', (0.03, 0.12, 0.05), 0.35, 0.0, bevel=0.0)
    M['pneu'] = mat_simple('pneu', (0.02, 0.02, 0.02), 0.9, 0.0, bevel=0.02)
    M['herbe'] = mat_gazon('herbe', (0.20, 0.32, 0.09), (0.28, 0.40, 0.12))
    M['gravier'] = mat_gravier('gravier')
    M['asphalte'] = mat_bruit('asphalte', (0.10, 0.10, 0.11), (0.16, 0.16, 0.17), 3.0, 0.9, 0.5, 80.0, 0.2)
    M['terre'] = mat_bruit('terre', (0.30, 0.22, 0.13), (0.42, 0.32, 0.20), 2.0, 0.95, 0.9, 40.0, 0.3)
    M['lisier'] = mat_simple('lisier', (0.07, 0.055, 0.03), 0.12, 0.0, bevel=0.0)
    M['verre'] = mat_simple('verre', (0.10, 0.17, 0.21), 0.08, 0.0, bevel=0.0)
    M['sombre'] = mat_simple('sombre', (0.05, 0.05, 0.055), 0.7, 0.0, bevel=0.01)
    M['marquage'] = mat_simple('marquage', (0.90, 0.88, 0.78), 0.8, 0.0, bevel=0.0)
    M['rouge'] = mat_simple('rouge', (0.62, 0.08, 0.06), 0.4, 0.1, bevel=0.01)
    M['tracteur'] = mat_simple('tracteur', (0.07, 0.34, 0.12), 0.35, 0.2, bevel=0.01)
    M['jante'] = mat_simple('jante', (0.78, 0.60, 0.12), 0.4, 0.2, bevel=0.01)
    M['cab'] = mat_simple('cab', (0.92, 0.92, 0.90), 0.35, 0.1, bevel=0.015)
    M['hutte'] = mat_simple('hutte', (0.93, 0.93, 0.90), 0.5, 0.0, bevel=0.03)
    M['rose'] = mat_simple('rose', (0.78, 0.50, 0.46), 0.55, 0.0, bevel=0.0)
    M['holstein'] = mat_vache('holstein', seuil=0.49); M['pie_rousse'] = mat_vache('pie_rousse', (0.30, 0.10, 0.04), (0.82, 0.78, 0.72), 0.5)
    M['holstein_noire'] = mat_vache('holstein_noire', seuil=0.44); M['holstein_blanche'] = mat_vache('holstein_blanche', seuil=0.57); M['rousse_foncee'] = mat_vache('rousse_foncee', (0.20, 0.06, 0.03), (0.72, 0.66, 0.60), 0.45)
    M['veau'] = mat_vache('veau', seuil=0.5, echelle=1.6)
    M['pont'] = mat_bruit('pont', (0.22, 0.24, 0.23), (0.30, 0.32, 0.30), 2.0, 0.85, 0.4, 70.0, 0.2)
    M['feuillage'] = BC.mat_feuillage('feuillage', (0.09, 0.20, 0.06), (0.17, 0.31, 0.09))
    M['ecran'] = mat_simple('ecran', (0.02, 0.03, 0.03), 0.3, 0.0, emission=((0.15, 0.9, 0.35), 1.6), bevel=0.0)
    return M


# --------------------------------------------------------------------------------------------------------------------------- vache
def _lofts(B, mat, pts, rings, seg=14, xf=None):
    """pts : sections (x, cy, cz, ry, rz) le long de x local. Anneaux elliptiques."""
    secs = []
    for (x, cy, cz, ry, rz) in rings:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; p = (x, cy + ry * math.cos(a), cz + rz * math.sin(a)); ring.append(Vector(xf(p) if xf else p))
        secs.append(ring)
    B.loft(mat, secs, smooth=True, caps=True)


def vache(B, mat_robe, u, v, th, pose='debout', E=(0.80, 1.0, 0.90), rnd=None, M=None, z0=0.0, claws=False):
    """Vache procédurale au cap th (rad ; 0 = +u, pi/2 = +v). Longueur totale (museau -> fesses) 2,45 m, garrot 1,45 m, largeur 0,74 m à E = (0,80 ; 1,0 ; 0,90).
    (u, v) = milieu du corps (entre museau et queue) au sol. pose : debout | basse (tête dans l'auge / sous le cornadis) | marche | couchee. claws : faisceau de traite sous le pis."""
    rnd = rnd or random.Random(1)
    if not isinstance(E, tuple): E = (E * 0.8, E, E * 0.9)
    fx, fy = math.cos(th), -math.sin(th)                        # avant en (X, Y) monde
    def xf_(p):
        x, y, z = (p[0] - 0.285) * E[0], p[1] * E[1], p[2] * E[2]
        return (u + x * fx + y * (-fy), -v + x * fy + y * fx, z0 + z)
    lying = pose == 'couchee'
    bz = 0.52 if lying else 1.0
    r_torso = [(-1.08, 0, bz + 0.05, 0.20, 0.34), (-0.92, 0, bz + 0.10, 0.30, 0.46), (-0.55, 0, bz + 0.08, 0.35, 0.56), (0.0, 0, bz, 0.37, 0.60), (0.55, 0, bz + 0.02, 0.35, 0.58), (0.92, 0, bz + 0.06, 0.28, 0.50), (1.12, 0, bz + 0.10, 0.20, 0.38)]
    if pose == 'basse': head = [(1.12, 0, bz + 0.1, 0.17, 0.30), (1.30, 0, bz - 0.10, 0.145, 0.24), (1.50, 0, bz - 0.38, 0.13, 0.20), (1.68, 0, bz - 0.62, 0.12, 0.16), (1.86, 0, bz - 0.70, 0.105, 0.12)]
    elif lying: head = [(1.12, 0, bz + 0.1, 0.17, 0.30), (1.32, 0, bz + 0.22, 0.145, 0.22), (1.55, 0, bz + 0.30, 0.13, 0.17), (1.75, 0, bz + 0.30, 0.115, 0.15), (1.94, 0, bz + 0.26, 0.10, 0.11)]
    else: head = [(1.12, 0, bz + 0.1, 0.17, 0.30), (1.30, 0, bz + 0.18, 0.145, 0.24), (1.50, 0, bz + 0.12, 0.13, 0.19), (1.68, 0, bz + 0.0, 0.12, 0.17), (1.86, 0, bz - 0.14, 0.10, 0.12)]
    _lofts(B, mat_robe, None, r_torso + head[1:], 12, xf_)
    hx = head[-1]; ellipsoid(B, M['rose'], (hx[0] + 0.02, 0, hx[2] - 0.01), 0.07, 0.085, 0.075, 6, 10, xf_)
    for sd in (1, -1):
        ellipsoid(B, mat_robe, (head[2][0] - 0.05, sd * 0.22, head[2][2] + 0.17), 0.11, 0.06, 0.04, 5, 8, xf_)
        ellipsoid(B, M['sombre'], (head[3][0] - 0.06, sd * 0.11, head[3][2] + 0.09), 0.025, 0.02, 0.02, 4, 6, xf_)
    cyl(B, mat_robe, xf_((-1.08, 0, bz + 0.38)), xf_((-1.2, 0, bz - 0.15)), 0.028, 6); cyl(B, M['sombre'], xf_((-1.2, 0, bz - 0.15)), xf_((-1.21, 0, bz - 0.55 if not lying else 0.05)), 0.04, 6)
    if not lying: ellipsoid(B, M['rose'], (-0.62, 0, bz - 0.55), 0.2, 0.2, 0.17, 6, 10, xf_)
    def patte(x, y, dx=0.0, dy=0.0, lift=0.0):
        top = (x, y * 0.85, bz - 0.30); kn = (x + dx * 0.5, y * 0.9, 0.55 + lift * 0.4); fo = (x + dx, y * 0.92 + dy, 0.08 + lift)
        cyl(B, mat_robe, xf_(top), xf_(kn), 0.085, 7, 0.06, False); cyl(B, mat_robe, xf_(kn), xf_(fo), 0.055, 7, 0.048, False)
        cyl(B, M['sombre'], xf_((fo[0], fo[1], fo[2] + 0.02)), xf_((fo[0] + 0.03, fo[1], 0.0)), 0.058, 7, 0.062, True)
    if lying:
        for (x, y) in ((0.62, 0.22), (0.62, -0.22)): cyl(B, mat_robe, xf_((x, y, 0.40)), xf_((x + 0.45, y * 1.3, 0.12)), 0.06, 6, 0.05)
        for (x, y) in ((-0.62, 0.30), (-0.62, -0.30)): cyl(B, mat_robe, xf_((x, y, 0.35)), xf_((x - 0.1, y * 1.2, 0.10)), 0.08, 6, 0.05)
    else:
        w = 0.34 if pose == 'marche' else 0.0
        patte(0.70, 0.19, w, 0, 0.12 if w else 0); patte(0.70, -0.19, -w, 0, 0.0); patte(-0.72, 0.20, -w, 0, 0.0); patte(-0.72, -0.20, w, 0, 0.14 if w else 0)
    if claws and not lying:     # faisceau de traite : manchons sous le pis + griffe inox + tuyau
        for (x, y) in ((-0.78, 0.11), (-0.78, -0.11), (-0.50, 0.11), (-0.50, -0.11)): cyl(B, M['inox'], xf_((x, y, bz - 0.62)), xf_((x, y * 0.5, bz - 0.84)), 0.018, 6, 0.012)
        ellipsoid(B, M['inox'], (-0.64, 0, bz - 0.88), 0.09, 0.06, 0.05, 5, 8, xf_); cyl(B, M['sombre'], xf_((-0.64, 0, bz - 0.88)), xf_((-1.05, 0.0, bz - 0.98)), 0.014, 5)


def veau(B, mat_robe, u, v, th, M, rnd=None, pose='debout'): vache(B, mat_robe, u, v, th, pose, E=(0.40, 0.55, 0.50), rnd=rnd, M=M)


# --------------------------------------------------------------------------------------------------------------------------- caméra
def cam_depuis_gabarit(cam_game, res, haut_max=30.0):
    """Paramètres de caméra (dict compatible blender_iso_commun.preparer_scene) pour que le pixel de (u, v, z) = cam_game.p(u, v, z). kx = px par mètre de u (horizontal)."""
    kx = cam_game.kx if hasattr(cam_game, 'kx') else None
    ppm = kx * math.sqrt(2)                              # pixels par mètre le long de la diagonale écran-droite
    W, H = res
    d = 100.0
    return dict(res=(W, H), ortho_scale=W / ppm, rotation_deg=(60.0, 0.0, 45.0), location=(0.6124 * d, -0.6124 * d, 0.5 * d), shift_y=0.0)


def caler(sc, co, cam_game, res):
    """Ajuste shift_x / shift_y et, au besoin, la position, pour que la projection de points de contrôle coïncide avec cam_game.p. Retourne l'écart max en px."""
    from bpy_extras.object_utils import world_to_camera_view
    W, H = res; cd = co.data
    def pix(pt):
        bpy.context.view_layer.update(); r = world_to_camera_view(sc, co, Vector(pt)); return Vector((r.x * W, (1 - r.y) * H))
    pts = [(10.0, 10.0, 0.0), (40.0, 5.0, 0.0), (20.0, 40.0, 0.0), (20.0, 20.0, 5.0)]
    def tgt(p): u, v, z = p[0], -p[1], p[2]; x, y = cam_game.p(u, v, z); return Vector((x, y))
    for it in range(3):
        d = sum(((tgt(p) - pix(p)) for p in pts), Vector((0, 0))) / len(pts)
        cd.shift_x -= d.x / W; cd.shift_y += d.y / W          # shift en fraction de l'échelle ortho (largeur)
        r0 = [(tgt(p) - pix(p)).length for p in pts]
        if max(r0) < 0.4: break
        if it == 1 and max(r0) > 3.0: cd.shift_x += 2 * d.x / W; cd.shift_y -= 2 * d.y / W
    err = max((tgt(p) - pix(p)).length for p in pts); return err
