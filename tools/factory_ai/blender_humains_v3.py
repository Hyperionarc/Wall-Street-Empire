#!/usr/bin/env python3
"""Acteurs humains 3D (Blender) pour Wall Street Empire : personnages x poses d'action x 8 orientations, rendus à la caméra EXACTE du jeu.

Usage (module Python `bpy`, ou `blender -b -P ... -- args`) :
    nice -n 10 python3 tools/factory_ai/blender_humains_v3.py --apercu ouvrier_usine marche            # planche rapide 8 directions (basse définition)
    nice -n 10 python3 tools/factory_ai/blender_humains_v3.py --livrer                                  # tout : atlas, ombres, index JSON
    nice -n 10 python3 tools/factory_ai/blender_humains_v3.py --livrer --perso cadre --pose assis        # un seul couple
    python3 tools/factory_ai/blender_humains_v3.py --verifier                                           # contrôle numérique de la caméra / de l'échelle (sans rendu)

Caméra : celle de `blender_iso_gabarit.py` (ortho, rotation 60° / 0° / 45°, pente de dalle 0,500), ppc = 132 x ECH px par case de 10 m (ECH 3 = « @1x », 6 = « @2x » ; on rend en @2x puis on réduit pour @1x).
  Pixels par mètre au sol = ppc / (10 sqrt2) ; par mètre vertical = 8,091 x ppc / 132 ; humain 1,75 m = 85 px (@2x) / 42,5 px (@1x).
Axes : monde Blender (X, Y) = (u, -v) du jeu ; direction « S » = vers le spectateur = (1, -1)/sqrt2 ; « E » = vers la droite de l'écran = (1, 1)/sqrt2.
Soleil : celui du jeu (propagation (0,80 ; 0,35 ; -0,70)) : flanc gauche clair, flanc droit sombre, ombre vers le bas-droite. L'ombre est rendue À PART (récepteur d'ombre Cycles) : atlas `_ombre`.
Chaque personnage est un maillage articulé low-poly (tubes lissés, vêtements à plis, mains à doigts et pouce, chaussures), posé par cinématique inverse analytique (mains aux accessoires, pieds au sol).
"""
import math, os, sys, json, argparse, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import blender_iso_gabarit as GAB

REPO = os.path.dirname(os.path.dirname(HERE))
SORTIE = os.path.join(REPO, 'wall-street-empire', 'assets', 'humains_v3')
APERCUS = os.path.join(REPO, 'wall-street-empire', 'assets', '_apercus_jeu', 'humains_v3')
DIRS = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO']
# direction regardée sur l'écran -> vecteur monde (X, Y) ; S = vers le spectateur
DIR_VEC = {'S': (1, -1), 'E': (1, 1), 'N': (-1, 1), 'O': (-1, -1), 'NE': (0, 1), 'SE': (1, 0), 'SO': (0, -1), 'NO': (-1, 0)}
PPC_BASE = 132
ECH = 6                                   # @2x : 6 x 132 = 792 px par case ; @1x = 3 x 132 = 396
CELL = (288, 224)                         # cellule @2x (largeur, hauteur) ; @1x = moitié (ombre de 2,3 m = 130 px à droite, brouette de 1,9 m vers le spectateur = 54 px sous les pieds)
ANCRE = (136, 144)                        # pieds (x, y) dans la cellule @2x
V3 = Vector


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Matériaux, maillages
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


_MATS = {}


def M(col, rough=0.78, metal=0.0, emit=0.0, spec=0.25, sheen=0.0):
    k = (col, round(rough, 2), metal, emit, spec, sheen)
    if k in _MATS:
        try:
            _MATS[k].name; return _MATS[k]
        except ReferenceError: pass
    m = bpy.data.materials.new('m_' + col.lstrip('#')); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexlin(col)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for n, v in (('Specular IOR Level', spec), ('Sheen Weight', sheen), ('Sheen Roughness', 0.5)):
        if n in b.inputs: b.inputs[n].default_value = v
    if emit and 'Emission Strength' in b.inputs:
        b.inputs['Emission Color'].default_value = hexlin(col); b.inputs['Emission Strength'].default_value = emit
    _MATS[k] = m; return m


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None: ob.parent = parent
    return ob


def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.02; return link(e, parent)


def _resample(rings, step):
    out = []
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]; n = max(1, int(math.ceil(abs(b[0] - a[0]) / step)))
        for j in range(n):
            u = j / n; out.append(tuple(a[q] + (b[q] - a[q]) * u for q in range(5)))
    out.append(tuple(rings[-1])); return out


def loft(name, rings, axis='z', sides=14, mat=None, zones=None, folds=None, cap0=0.0, cap1=0.0, step=0.014, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    """Tube lofté : rings = [(t, rx, ry, ox, oy)] ; axe z : (a, b) = (x, y) ; axe y : (x, z) ; axe x : (y, z). zones = [(t0, t1, matériau)]. folds = [(t0, t1, période, amplitude, m, phase)] (plis hélicoïdaux)."""
    rings = [tuple(r) + (0.0,) * (5 - len(r)) for r in rings]
    d = 1 if rings[-1][0] >= rings[0][0] else -1
    R = _resample(rings, step)
    caps0 = []; caps1 = []
    for ca, (cl, base, sgn) in enumerate(((cap0, R[0], -1), (cap1, R[-1], +1))):
        if cl > 0:
            pts = []
            for ang in (22, 45, 65, 80):
                s_, c_ = math.sin(math.radians(ang)), math.cos(math.radians(ang))
                pts.append((base[0] + d * sgn * cl * s_, base[1] * c_, base[2] * c_, base[3], base[4]))
            (caps0 if ca == 0 else caps1).extend(pts)
    R = list(reversed(caps0)) + R + caps1
    bm = bmesh.new(); rv = []
    for (t, rx, ry, ox, oy) in R:
        row = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides; f = 1.0
            if folds:
                for (t0, t1, per, amp, m_, ph) in folds:
                    lo, hi = min(t0, t1), max(t0, t1)
                    if amp and lo <= t <= hi:
                        env = max(0.0, math.sin(math.pi * (t - lo) / (hi - lo))) ** 0.8
                        f += amp * env * math.cos(2 * math.pi * t / per + m_ * ang + ph)
            a = ox + rx * f * math.cos(ang); b = oy + ry * f * math.sin(ang)
            p = (a, b, t) if axis == 'z' else ((a, t, b) if axis == 'y' else (t, a, b))
            row.append(bm.verts.new(p))
        rv.append(row)
    mats = [mat] if mat is not None else []
    if zones:
        for (_, _, zm) in zones:
            if zm not in mats: mats.append(zm)

    def zidx(tm):
        if zones:
            for (t0, t1, zm) in zones:
                if min(t0, t1) <= tm <= max(t0, t1): return mats.index(zm)
        return 0
    for i in range(len(rv) - 1):
        mi = zidx((R[i][0] + R[i + 1][0]) / 2)
        for k in range(sides):
            f = bm.faces.new((rv[i][k], rv[i][(k + 1) % sides], rv[i + 1][(k + 1) % sides], rv[i + 1][k])); f.material_index = mi
    for (row, tt) in ((rv[0], R[0][0]), (rv[-1], R[-1][0])):
        c = bm.verts.new((sum(v.co.x for v in row) / sides, sum(v.co.y for v in row) / sides, sum(v.co.z for v in row) / sides)); mi = zidx(tt)
        for k in range(sides):
            f = bm.faces.new((row[k], row[(k + 1) % sides], c)); f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    for m_ in mats: me.materials.append(m_)
    ob = bpy.data.objects.new(name, me); link(ob, parent); ob.location = loc; ob.rotation_euler = tuple(math.radians(r) for r in rot)
    return ob


def clip_mesh(ob, n, c):
    """Garde la partie du maillage (repère local) où n·p >= c (n non normalisé)."""
    n = Vector(n); L = n.length; n = n / L; c = c / L
    bm = bmesh.new(); bm.from_mesh(ob.data); geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=n * c, plane_no=n, clear_inner=True, clear_outer=False)
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True


def ellipsoid(name, c, r, mat, parent=None, rot=(0, 0, 0), n=9, sides=12, clip=None):
    rings = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n; rings.append((r[2] * math.sin(a), max(r[0] * math.cos(a), 1e-4), max(r[1] * math.cos(a), 1e-4), 0, 0))
    ob = loft(name, rings, 'z', sides, mat, step=10, parent=parent, loc=c, rot=rot)
    if clip: clip_mesh(ob, clip[0], clip[1])
    return ob


def box(name, size, loc, mat, parent=None, rot=(0, 0, 0), bevel=0.0, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bevel > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if bevel > 0:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); link(ob, parent); ob.location = loc; ob.rotation_euler = tuple(math.radians(r) for r in rot); return ob


def cyl(name, r, h, loc, mat, parent=None, rot=(0, 0, 0), sides=16, r2=None, cap=0.0):
    r2 = r if r2 is None else r2
    return loft(name, [(-h / 2, r, r, 0, 0), (h / 2, r2, r2, 0, 0)], 'z', sides, mat, step=h, parent=parent, loc=loc, rot=rot, cap0=cap, cap1=cap)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Corps : proportions, rig, cinématique inverse
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
class Body:
    def __init__(s, sex='m', k=1.0, w=1.0, belly=0.0, bust=0.0, shoulder=1.0, hip=1.0, leg=1.0, arm=1.0, head=1.0, torso=1.0, neck=1.0):
        s.sex, s.k, s.w, s.belly, s.bust, s.sh, s.hp, s.legk, s.armk, s.headk, s.tl, s.nk = sex, k, w, belly, bust, shoulder, hip, leg, arm, head, torso, neck
        s.ank = 0.075; s.shin = 0.415 * leg; s.thigh = 0.41 * leg
        s.hipZ = s.ank + s.shin + s.thigh
        s.waistZ = s.hipZ + 0.13 * torso; s.chestZ = s.waistZ + 0.20 * torso; s.shZ = s.waistZ + 0.41 * torso
        s.headZ = s.shZ + 0.10 * neck           # pivot du crâne
        s.hipX = 0.095 * hip; s.shX = (0.205 if sex == 'm' else 0.178) * shoulder * (0.55 + 0.45 * w)
        s.L1 = 0.29 * arm; s.L2 = 0.26 * arm
        s.top = s.headZ + 0.09 * head + 0.125 * head
        s.cw = (0.180 if sex == 'm' else 0.158) * shoulder * (0.55 + 0.45 * w); s.cd = 0.108 * (0.85 + 0.15 * w)
        s.hipw = (0.158 if sex == 'm' else 0.172) * hip * (0.55 + 0.45 * w)


def Rx(a): return Matrix.Rotation(math.radians(a), 4, 'X')
def Ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
def Rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def Tm(*p):
    v = p[0] if len(p) == 1 else p
    return Matrix.Translation(V3(v))


def mat_from_axes(X, Y, Z, o):
    m = Matrix.Identity(4)
    for i in range(3): m[i][0] = X[i]; m[i][1] = Y[i]; m[i][2] = Z[i]; m[i][3] = o[i]
    return m


def ik2(S, T, L1, L2, pole):
    """IK à deux segments : renvoie (matrice du segment haut, du segment bas, E, direction du segment bas). Les segments pendent selon -Z local ; la flexion se fait autour de X local."""
    S = V3(S); T = V3(T); v = T - S; D = v.length
    D = min(D, (L1 + L2) * 0.9995); D = max(D, abs(L1 - L2) + 1e-3)
    u = v.normalized() if v.length > 1e-6 else V3((0, 0, -1)); T2 = S + u * D
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    p = V3(pole); n = p - u * p.dot(u)
    if n.length < 1e-5: n = V3((0, 1, 0)) - u * u.y
    n.normalize(); E = S + u * a + n * h
    d1 = (E - S).normalized(); d2 = (T2 - E).normalized()
    yp = d2 - d1 * d2.dot(d1)
    yu = (-n - d1 * (-n).dot(d1)).normalized() if yp.length < 1e-4 else yp.normalized()
    Z = -d1; X = yu.cross(Z).normalized(); Yy = Z.cross(X).normalized()
    Mu = mat_from_axes(X, Yy, Z, S)
    phi = math.atan2(d1.cross(d2).length, d1.dot(d2))
    Mf = Mu @ Rx(math.degrees(phi)); Mf.translation = E
    return Mu, Mf, E, d2


JOINTS = ['pelvis', 'waist', 'chest', 'head', 'uarm_R', 'farm_R', 'hand_R', 'uarm_L', 'farm_L', 'hand_L', 'thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L']


def make_rig(root):
    r = {j: empty(j, root) for j in JOINTS}
    for s in 'RL':
        h = r['hand_' + s]
        r['fing1_' + s] = empty('fing1_' + s, h); r['fing2_' + s] = empty('fing2_' + s, r['fing1_' + s]); r['thumb_' + s] = empty('thumb_' + s, h)
    return r


def solve(body, P):
    """Pose (dict) -> dict nom d'articulation : matrice dans le repère du personnage (pieds à z = 0, regarde +Y)."""
    b = body; out = {}
    pp = V3(P.get('pelvis_pos', (0, 0, b.hipZ))); pr = P.get('pelvis_rot', (0, 0, 0)); wa = P.get('waist', (0, 0, 0)); ch = P.get('chest', (0, 0, 0)); hr = P.get('head', (0, 0, 0))
    Mp = Tm(pp) @ Rz(pr[2]) @ Ry(pr[1]) @ Rx(pr[0]); out['pelvis'] = Mp
    Ms = Mp @ Tm(0, 0, b.waistZ - b.hipZ) @ Rz(wa[2]) @ Ry(wa[1]) @ Rx(wa[0]); out['waist'] = Ms
    Mc = Ms @ Tm(0, 0, b.chestZ - b.waistZ) @ Rz(ch[2]) @ Ry(ch[1]) @ Rx(ch[0]); out['chest'] = Mc
    Mh = Mc @ Tm(0, 0, b.headZ - b.chestZ) @ Rz(hr[2]) @ Ry(hr[1]) @ Rx(hr[0]); out['head'] = Mh
    out['joints'] = {}
    for s, side in (('R', 1), ('L', -1)):
        S = Mc @ V3((side * b.shX, 0, b.shZ - b.chestZ))
        H = P.get('hand_' + s) or dict(pos=(side * (b.shX + 0.045), 0.02, b.shZ - 0.52 * b.armk))
        T = V3(H['pos']); pole = V3(H.get('pole', P.get('pole_arm', (side * 0.55, -0.85, -0.25))))
        Mu, Mf, E, d2 = ik2(S, T, b.L1, b.L2, pole); out['uarm_' + s] = Mu; out['farm_' + s] = Mf
        f = V3(H['f']).normalized() if 'f' in H else (d2 * 0.8 + V3((0, 0.25, 0))).normalized()
        n = V3(H.get('n', (-side, 0.25, 0.0))); n = n - f * n.dot(f); n = n.normalized() if n.length > 1e-5 else V3((-side, 0, 0))
        Z = -f; X = (-n if side > 0 else n); Y = Z.cross(X).normalized(); X = Y.cross(Z).normalized()
        out['hand_' + s] = mat_from_axes(X, Y, Z, T); out['grip_' + s] = H.get('grip', 0.25)
        out['joints']['elbow_' + s] = E; out['joints']['wrist_' + s] = T
        F = P.get('foot_' + s) or dict(pos=(side * b.hipX * 1.05, 0.0, 0.0))
        hip = Mp @ V3((side * b.hipX, 0, 0)); ank = V3(F['pos']) + V3((0, 0, b.ank))
        polek = V3(F.get('pole', P.get('pole_leg', (side * 0.12, 1.0, 0))))
        Mt, Msh, K, _ = ik2(hip, ank, b.thigh, b.shin, polek); out['thigh_' + s] = Mt; out['shin_' + s] = Msh
        out['foot_' + s] = Tm(ank) @ Rz(F.get('yaw', 0)) @ Rx(F.get('pitch', 0)); out['joints']['knee_' + s] = K; out['joints']['ankle_' + s] = ank
    return out


def apply_pose(rig, body, P):
    J = solve(body, P)
    for k, m in J.items():
        if k in rig: rig[k].matrix_basis = m
    for s, side in (('R', 1), ('L', -1)):
        g = J['grip_' + s]
        rig['fing1_' + s].matrix_basis = Tm(0, 0, -0.092) @ Ry(side * (8 + 72 * g))
        rig['fing2_' + s].matrix_basis = Tm(0, 0, -0.042) @ Ry(side * (6 + 78 * g))
        rig['thumb_' + s].matrix_basis = Tm(-side * 0.008, 0.030, -0.024) @ Ry(side * (12 + 38 * g)) @ Rx(-8 + 22 * g)
    bpy.context.view_layer.update()
    return J


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Fabrication d'un personnage
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
class Actor:
    def __init__(a, spec):
        a.spec = spec; a.body = Body(**spec.get('body', {})); a.root = empty('root_' + spec['id']); a.props_root = empty('props', a.root)
        a.rig = make_rig(a.root); a.parts = []; a.props = []; a.build()
        a.root.scale = (a.body.k,) * 3; a.props_root.scale = (1 / a.body.k,) * 3

    def reg(a, ob):
        a.parts.append(ob); return ob

    def build(a):
        sp = a.spec; b = a.body; sk = M(sp.get('skin', '#d9a27a'), 0.55, spec=0.35, emit=0.12)
        top = sp.get('top', {}); shirt = M(top.get('col', '#4a6fa5'), 0.85, sheen=0.3); slc = top.get('sleeve', 'short'); scol = M(top.get('scol', top.get('col', '#4a6fa5')), 0.85, sheen=0.3)
        pants = M(sp.get('pants', '#3b4a63'), 0.88, sheen=0.2); shoes = M(sp.get('shoes', '#2a2420'), 0.55)
        rg = a.rig; w = b.w
        # ---- bassin ---------------------------------------------------------------------------------------------------------------------------------------------
        hipw = b.hipw; ph = 0.105 * (0.8 + 0.2 * w)
        a.rp = {}; a.ph = ph
        a.rp['pelvis'] = [(-0.11, hipw * 0.80, ph * 0.9, 0, 0), (-0.04, hipw, ph, 0, 0), (0.05, hipw * 0.99, ph, 0, 0), (0.15, hipw * 0.93, ph * 0.98, 0, 0.003 + 0.02 * b.belly), (0.19, hipw * 0.9, ph * 0.98, 0, 0.006 + 0.03 * b.belly)]
        a.reg(loft('bassin', a.rp['pelvis'], 'z', 16, pants, parent=rg['pelvis'], cap0=0.03, folds=[(0.10, 0.19, 0.045, 0.02, 2, 0.5)]))
        # ---- ventre (taille -> mi-thorax) et thorax -----------------------------------------------------------------------------------------------------------
        cw, cd = b.cw, b.cd; bl = 0.13 * b.belly
        lw = (0.143 if b.sex == 'm' else 0.126) * (0.55 + 0.45 * w) * (1 + 0.25 * b.belly)
        ab = [(-0.11, lw * 1.04, cd * 0.95 + bl * 0.5, 0, bl * 0.4), (-0.03, lw, cd * 0.92 + bl, 0, bl * 0.7 + 0.004), (0.03, lw * 0.98, cd * 0.9 + bl * 0.9, 0, bl * 0.8),
              (0.11, lw * 1.05, cd * 0.95 + bl * 0.45, 0, bl * 0.35 + 0.004), (0.21, cw * 0.96, cd * 1.0 + b.bust * 0.02, 0, b.bust * 0.03 + 0.003)]
        a.rp['abd'] = ab
        a.reg(loft('abdomen', ab, 'z', 16, shirt, parent=rg['waist'], cap0=0.03, folds=[(-0.09, 0.04, 0.04, 0.025, 2, 1.2)]))
        zb = [(0.0, cw * 0.96, cd * 1.0 + b.bust * 0.02, 0, b.bust * 0.03 + 0.003), (0.08, cw * 1.0, cd * 1.02 + b.bust * 0.04, 0, 0.005 + b.bust * 0.045), (0.17, cw * 1.02, cd * 0.98 + b.bust * 0.02, 0, 0.004 + b.bust * 0.018),
              (0.22, cw * 1.01, cd * 0.88, 0, 0.0), (0.245, cw * 0.86, cd * 0.76, 0, -0.003), (0.268, cw * 0.58, cd * 0.58, 0, -0.004), (0.288, cw * 0.34, cd * 0.42, 0, -0.004)]
        a.rp['thorax'] = zb
        a.reg(loft('thorax', zb, 'z', 16, shirt, parent=rg['chest'], cap0=0.025, cap1=0.012, folds=[(0.02, 0.17, 0.05, 0.014, 1, 2.0)]))
        nr = 0.052 * (0.85 if b.sex == 'f' else 1.0) * (0.8 + 0.2 * w)
        a.reg(loft('cou', [(0.17, nr * 1.1, nr * 1.1, 0, 0.0), (0.27, nr, nr, 0, 0.004), (0.40, nr * 0.95, nr * 0.95, 0, 0.012)], 'z', 12, sk, parent=rg['chest'], step=0.03))
        # ---- tête ------------------------------------------------------------------------------------------------------------------------------------------------
        hk = b.headk
        headr = [(-0.108, 0.020, 0.030, 0, 0.050), (-0.096, 0.040, 0.052, 0, 0.034), (-0.074, 0.060, 0.078, 0, 0.012), (-0.040, 0.073, 0.092, 0, 0.004), (0.000, 0.078, 0.097, 0, 0.000),
                 (0.050, 0.076, 0.098, 0, -0.002), (0.090, 0.062, 0.086, 0, -0.004), (0.112, 0.036, 0.056, 0, -0.004)]
        if b.sex == 'f': headr = [(t, rx * 0.94, ry * 0.95, ox, oy) for (t, rx, ry, ox, oy) in headr]
        hc = (0, 0.0, 0.09 * hk)
        a.reg(loft('tete', [(t * hk, rx * hk, ry * hk, ox * hk, oy * hk) for (t, rx, ry, ox, oy) in headr], 'z', 18, sk, step=0.012, parent=rg['head'], loc=hc, cap0=0.012 * hk, cap1=0.012 * hk))
        a.head_c = hc; a.hk = hk
        hp = a.hp
        hcol = sp.get('hair', {}).get('col', '#3a2a1c')
        a.reg(ellipsoid('nez', hp(0, 0.094, -0.012), (0.011 * hk, 0.022 * hk, 0.017 * hk), sk, rg['head'], rot=(-20, 0, 0), n=6, sides=8))
        for sd in (1, -1):
            a.reg(ellipsoid('oreille', hp(sd * 0.077, -0.004, -0.010), (0.009 * hk, 0.018 * hk, 0.027 * hk), sk, rg['head'], n=6, sides=8))
            a.reg(ellipsoid('oeil', hp(sd * 0.031, 0.084, 0.022), (0.0105 * hk, 0.008 * hk, 0.0105 * hk), M('#1b1613', 0.3), rg['head'], n=6, sides=8))
            a.reg(box('sourcil', (0.030 * hk, 0.006 * hk, 0.0058 * hk), hp(sd * 0.032, 0.089, 0.041), M(hcol, 0.8), rg['head'], rot=(0, sd * -9, 0)))
        a.reg(ellipsoid('bouche', hp(0, 0.088, -0.051), (0.022 * hk, 0.006 * hk, 0.0065 * hk), M('#8f4a44' if b.sex == 'f' else '#a8645a', 0.5), rg['head'], n=6, sides=8))
        a.hair(sp.get('hair', {}), hp, hk)
        # ---- bras ------------------------------------------------------------------------------------------------------------------------------------------------
        L1, L2 = b.L1, b.L2; ak = (0.9 if b.sex == 'f' else 1.0) * (0.8 + 0.2 * w); ar = ak * 1.14   # ar : rayons des bras, 14 % plus épais qu'en v2
        for s, sd in (('R', 1), ('L', -1)):
            ua = [(0.0, 0.061 * ar, 0.059 * ar), (0.06, 0.057 * ar, 0.055 * ar), (L1 * 0.55, 0.050 * ar, 0.048 * ar), (L1 * 0.96, 0.044 * ar, 0.043 * ar)]
            ua = [(-p[0], p[1], p[2], 0, 0) for p in ua]
            if slc == 'short': zl = [(-L1 * 0.52, 0.12, scol), (-L1 * 1.3, -L1 * 0.52, sk)]
            elif slc == 'none': zl = [(-L1 * 1.3, 0.12, sk)]
            else: zl = [(-L1 * 1.3, 0.12, scol)]
            a.reg(loft('bras_' + s, ua, 'z', 14, scol, parent=rg['uarm_' + s], cap0=0.045, cap1=0.03, zones=zl, folds=[(-L1 * 0.9, -L1 * 0.2, 0.05, 0.04 if slc != 'none' else 0, 1, sd)]))
            a.reg(ellipsoid('epaule_' + s, (0, 0, -0.012), (0.056 * ak, 0.054 * ak, 0.056 * ak), sk if slc == 'none' else scol, rg['uarm_' + s], n=8, sides=12))
            fa = [(0.0, 0.044 * ar, 0.045 * ar), (L2 * 0.35, 0.044 * ar, 0.043 * ar), (L2 * 0.8, 0.037 * ar, 0.035 * ar), (L2 * 1.04, 0.034 * ar, 0.032 * ar)]
            fa = [(-p[0], p[1], p[2], 0, 0) for p in fa]
            zf = [(-L2 * 1.3, 0.1, scol)] if slc == 'long' else [(-L2 * 1.3, 0.1, sk)]
            a.reg(loft('avantbras_' + s, fa, 'z', 14, sk, parent=rg['farm_' + s], cap0=0.036, cap1=0.012, zones=zf, folds=[(-L2 * 0.9, -L2 * 0.1, 0.04, 0.03 if slc == 'long' else 0, 1, sd * 2)]))
            if slc == 'long' and top.get('cuff'):
                a.reg(loft('poignet_' + s, [(-L2 * 0.88, 0.0345 * ar, 0.033 * ar), (-L2 * 1.02, 0.0345 * ar, 0.033 * ar)], 'z', 14, M(top['cuff'], 0.8), parent=rg['farm_' + s], step=0.02))
            a.hand(s, sd, rg, sk, ak, M(sp['gloves'], 0.7) if sp.get('gloves') else None)
        # ---- jambes ----------------------------------------------------------------------------------------------------------------------------------------------
        boot = sp.get('boots')
        for s, sd in (('R', 1), ('L', -1)):
            tk = (0.97 if b.sex == 'f' else 1.0) * (0.78 + 0.22 * w) * (1.0 + 0.1 * b.belly)
            if sp.get('shorts'):
                zt = [(-b.thigh * 1.3, -b.thigh * 0.55, sk), (-b.thigh * 0.55, 0.12, pants)]; zs = [(-b.shin * 1.3, 0.1, sk)]
            else:
                zt = [(-b.thigh * 1.3, 0.12, pants)]; zs = [(-b.shin * 1.3, 0.1, pants)]
            if boot: zs = [(-b.shin * 1.3, -b.shin * 0.50, M(boot, 0.45, spec=0.5)), (-b.shin * 0.50, 0.1, pants if not sp.get('shorts') else sk)]
            th = [(0.01, 0.092 * tk, 0.094 * tk), (b.thigh * 0.2, 0.089 * tk, 0.090 * tk), (b.thigh * 0.65, 0.076 * tk, 0.076 * tk), (b.thigh * 1.0, 0.064 * tk, 0.066 * tk)]
            th = [(-p[0], p[1], p[2], 0, 0) for p in th]
            a.reg(loft('cuisse_' + s, th, 'z', 14, pants, parent=rg['thigh_' + s], cap0=0.04, cap1=0.045, zones=zt, folds=[(-b.thigh * 0.95, -b.thigh * 0.3, 0.06, 0.03, 1, sd)]))
            sh = [(0.0, 0.063 * tk, 0.067 * tk), (b.shin * 0.2, 0.066 * tk, 0.068 * tk), (b.shin * 0.6, 0.052 * tk, 0.053 * tk), (b.shin * 0.97, 0.044 * tk, 0.044 * tk)]
            bk = 1.04 if boot else 1.0
            sh = [(-p[0], p[1] * bk, p[2] * bk, 0, 0) for p in sh]
            a.reg(loft('jambe_' + s, sh, 'z', 14, pants, parent=rg['shin_' + s], cap0=0.04, zones=zs, folds=[(-b.shin * 0.1, -b.shin * 0.55, 0.05, 0.0 if sp.get('shorts') else 0.035, 1, sd * 3)]))
            fw = 0.047 * (0.85 + 0.15 * w) * (1.0 if b.sex == 'm' else 0.9); sm = M(boot, 0.45, spec=0.5) if boot else shoes
            shoe = [(-0.062, fw * 0.62, 0.040, 0, -0.030), (-0.040, fw * 0.86, 0.050, 0, -0.026), (0.010, fw * 0.92, 0.050, 0, -0.026), (0.100, fw * 1.04, 0.042, 0, -0.033), (0.170, fw * 0.96, 0.031, 0, -0.042), (0.205, fw * 0.66, 0.022, 0, -0.050)]
            a.reg(loft('chaussure_' + s, shoe, 'y', 12, sm, parent=rg['foot_' + s], cap0=0.012, cap1=0.012, step=0.02))
            a.reg(loft('semelle_' + s, [(-0.062, fw * 0.60, 0.011, 0, -0.064), (0.0, fw * 0.90, 0.011, 0, -0.064), (0.10, fw * 1.0, 0.011, 0, -0.064), (0.17, fw * 0.93, 0.011, 0, -0.064), (0.21, fw * 0.62, 0.011, 0, -0.064)], 'y', 10,
                       M('#ded9cf', 0.7) if not boot else M('#161616', 0.8), parent=rg['foot_' + s], cap0=0.006, cap1=0.006, step=0.03))
        a.clothes(sp, b, rg, shirt, sk, cw, cd)

    def hp(a, x, y, z):
        hk = a.hk; hc = a.head_c; return (hc[0] + x * hk, hc[1] + y * hk, hc[2] + z * hk)

    def hand(a, s, sd, rg, sk, ak, glove):
        hm = glove or sk
        a.reg(loft('paume_' + s, [(0.0, 0.020 * ak, 0.041 * ak, 0, 0), (-0.040, 0.019 * ak, 0.045 * ak, 0, 0), (-0.092, 0.017 * ak, 0.043 * ak, 0, 0)], 'z', 10, hm, parent=rg['hand_' + s], cap0=0.014, step=0.03))
        a.reg(loft('doigts1_' + s, [(0.0, 0.016 * ak, 0.043 * ak, 0, 0), (-0.045, 0.0145 * ak, 0.040 * ak, 0, 0)], 'z', 10, hm, parent=rg['fing1_' + s], step=0.045))
        a.reg(loft('doigts2_' + s, [(0.0, 0.0145 * ak, 0.039 * ak, 0, 0), (-0.040, 0.012 * ak, 0.034 * ak, 0, 0)], 'z', 10, hm, parent=rg['fing2_' + s], cap1=0.010, step=0.04))
        a.reg(loft('pouce_' + s, [(0.0, 0.0105 * ak, 0.012 * ak, 0, 0), (-0.032, 0.0095 * ak, 0.010 * ak, 0, 0), (-0.056, 0.008 * ak, 0.009 * ak, 0, 0)], 'z', 8, hm, parent=rg['thumb_' + s], cap1=0.008, step=0.03))

    # ---- cheveux ---------------------------------------------------------------------------------------------------------------------------------------------
    def hair(a, h, hp, hk):
        st = h.get('style', 'court'); col = h.get('col', '#3a2a1c'); hm = M(col, 0.62, spec=0.45); par = a.rig['head']
        if st == 'chauve':
            for sd in (1, -1): a.reg(ellipsoid('cheveu', hp(sd * 0.07, -0.03, -0.012), (0.012 * hk, 0.04 * hk, 0.03 * hk), hm, par, n=6, sides=8))
        else:
            gr = {'ras': 0.004, 'court': 0.011, 'long': 0.012, 'queue': 0.011, 'chignon': 0.012, 'boucles': 0.014, 'mi_long': 0.012}.get(st, 0.011)
            c = hp(0, -0.004, 0.012)
            a.reg(ellipsoid('cheveu', c, ((0.078 + gr) * hk, (0.099 + gr) * hk, (0.122 + gr) * hk), hm, par, n=10, sides=18, clip=((0, -0.5, 1.0), 0.020 * hk)))
            if st == 'boucles':
                for i in range(10):
                    an = i / 10 * 2 * math.pi
                    a.reg(ellipsoid('boucle', hp(math.cos(an) * 0.082, math.sin(an) * 0.092 - 0.008, 0.085 + 0.012 * math.sin(an * 2)), (0.026 * hk,) * 3, hm, par, n=5, sides=8))
                a.reg(ellipsoid('boucle', hp(0, -0.01, 0.125), (0.05 * hk, 0.055 * hk, 0.035 * hk), hm, par, n=5, sides=8))
            if st in ('long', 'mi_long'):
                ln = 0.27 if st == 'long' else 0.14
                a.reg(loft('cheveux_longs', [(0.0, 0.088 * hk, 0.05 * hk, 0, 0), (-ln * 0.5, 0.086 * hk, 0.046 * hk, 0, 0.0), (-ln, 0.070 * hk, 0.034 * hk, 0, 0.0)], 'z', 14, hm, parent=par, loc=hp(0, -0.068, 0.0), cap1=0.03 * hk,
                           step=0.03, folds=[(-ln, 0.0, 0.09, 0.05, 2, 0)]))
                for sd in (1, -1): a.reg(ellipsoid('meche', hp(sd * 0.078, -0.025, -0.04), (0.019 * hk, 0.046 * hk, 0.06 * hk), hm, par, n=6, sides=8))
            if st == 'queue':
                a.reg(loft('queue', [(0.0, 0.026 * hk, 0.026 * hk, 0, 0), (-0.12, 0.030 * hk, 0.030 * hk, 0, 0), (-0.24, 0.016 * hk, 0.016 * hk, 0, 0)], 'z', 10, hm, parent=par, loc=hp(0, -0.106, 0.035), rot=(24, 0, 0), cap0=0.02, cap1=0.015, step=0.03))
            if st == 'chignon':
                a.reg(ellipsoid('chignon', hp(0, -0.062, 0.125), (0.04 * hk, 0.04 * hk, 0.036 * hk), hm, par, n=7, sides=12))
        if h.get('barbe'):
            a.reg(ellipsoid('barbe', hp(0, 0.018, -0.080), (0.073 * hk, 0.088 * hk, 0.062 * hk), M(h.get('barbe_col', col), 0.7), par, n=8, sides=16, clip=((0, 0.35, -1.0), 0.018 * hk)))
        if h.get('moustache'):
            a.reg(ellipsoid('moustache', hp(0, 0.087, -0.037), (0.026 * hk, 0.012 * hk, 0.008 * hk), M(h.get('barbe_col', col), 0.7), par, n=5, sides=8))

    # ---- vêtements / chapeaux ------------------------------------------------------------------------------------------------------------------------------------
    def sub(a, part, t0, t1, d, doy=0.0):
        R = a.rp[part]; ts = [t0] + [r[0] for r in R if t0 < r[0] < t1] + [t1]

        def at(t):
            for i in range(len(R) - 1):
                if R[i][0] <= t <= R[i + 1][0]:
                    u = (t - R[i][0]) / ((R[i + 1][0] - R[i][0]) or 1); return tuple(R[i][q] + (R[i + 1][q] - R[i][q]) * u for q in range(5))
            return R[0] if t < R[0][0] else R[-1]
        out = []
        for t in ts:
            r = at(t); dd = d(t) if callable(d) else d; out.append((t, r[1] + dd, r[2] + dd, r[3], r[4] + doy + dd * 0.25))
        return out

    def shells(a, mat, d, dh=None, pelvis=True, thighs=False, name='h', folds=1.0, hem=-0.12, tmax=0.235, pan_col=None, abd_lo=-0.11):
        rg = a.rig; b = a.body; dh = d if dh is None else dh; hw = b.hipw; ph = a.ph; fo = folds
        a.reg(loft(name + '_th', a.sub('thorax', 0.0, tmax, d), 'z', 18, mat, parent=rg['chest'], step=0.03, folds=[(0.0, 0.2, 0.06, 0.012 * fo, 2, 0.4)]))
        a.reg(loft(name + '_ab', a.sub('abd', abd_lo, 0.21, d), 'z', 18, mat, parent=rg['waist'], step=0.03, folds=[(-0.1, 0.1, 0.07, 0.018 * fo, 2, 0.2)]))
        if pelvis:
            R = a.rp['pelvis']; bl = b.belly
            pr = [(hem, hw + dh, ph + dh, 0, 0), (-0.04, hw + dh, ph + dh, 0, 0), (0.05, hw * 0.99 + (dh + d) / 2, ph + (dh + d) / 2, 0, 0.0), (0.15, hw * 0.93 + d, ph * 0.98 + d, 0, 0.003 + 0.02 * bl + d * 0.25), (0.19, hw * 0.9 + d, ph * 0.98 + d, 0, 0.006 + 0.03 * bl + d * 0.25)]
            if thighs:   # manteau / blouse : jupe ample jusqu'à mi-cuisse (le devant s'ouvre quand la jambe avance)
                pr = [(-0.31, hw + dh + 0.070, ph + dh + 0.075, 0, 0.008), (-0.20, hw + dh + 0.052, ph + dh + 0.050, 0, 0.004), (-0.07, hw + dh + 0.036, ph + dh + 0.022, 0, 0), (-0.02, hw + dh + 0.028, ph + dh + 0.014, 0, 0)] + pr[2:]
            a.reg(loft(name + '_pe', pr, 'z', 20, mat, parent=rg['pelvis'], step=0.03, cap0=0.0, folds=[(pr[0][0], 0.1, 0.07, 0.03 * fo, 2, 0.6)]))

    def clothes(a, sp, b, rg, shirt, sk, cw, cd):
        ex = sp.get('extras', []); hk = a.hk; hp = a.hp; hw = b.hipw
        if 'vest_hv' in ex:
            vc = M(sp.get('vest_col', '#e8641a'), 0.8, sheen=0.2); st = M('#e6ecd0', 0.45, emit=0.3)
            a.shells(vc, 0.012, pelvis=False, name='gilet', folds=0.5, abd_lo=-0.10)
            for z0 in (0.045, 0.135):
                a.reg(loft('bande', a.sub('thorax', z0, z0 + 0.03, 0.0145), 'z', 18, st, parent=rg['chest'], step=0.03))
            a.reg(loft('bande_bas', a.sub('abd', -0.075, -0.045, 0.0145), 'z', 18, st, parent=rg['waist'], step=0.03))
            for sd in (1, -1): a.reg(box('bretelle', (0.03, 0.01, 0.12), (sd * 0.07, cd * 1.05 + 0.014, 0.205), vc, rg['chest'], rot=(8, 0, sd * 5), bevel=0.003))
        if 'blouse' in ex:
            lc = M(sp.get('coat_col', '#eceae3'), 0.9, sheen=0.35)
            a.shells(lc, 0.013, dh=0.016, thighs=True, name='blouse', hem=-0.12)
            for sd in (1, -1): a.reg(box('poche', (0.07, 0.012, 0.075), (sd * 0.075, cd * 1.12 + 0.002, 0.08), M('#dedbd2', 0.9), rg['chest'], bevel=0.003))
            a.reg(box('stylo', (0.008, 0.008, 0.045), (-0.075, cd * 1.12 + 0.012, 0.125), M('#2a5fb0', 0.5), rg['chest']))
            a.reg(loft('col_blouse', [(0.24, 0.07, 0.068, 0, 0.0), (0.275, 0.066, 0.064, 0, 0.0)], 'z', 14, lc, parent=rg['chest'], step=0.02))
        if 'blazer' in ex:
            jc = M(sp.get('jacket_col', '#2d3038'), 0.85, sheen=0.25); tc = M(sp.get('tie_col', '#8a1f2b'), 0.5, sheen=0.4)
            a.shells(jc, 0.013, dh=0.014, name='veste', hem=-0.14, folds=0.8)
            a.reg(box('chemise', (0.075, 0.012, 0.23), (0, cd * 1.125 + 0.002, 0.115), M('#eef0f2', 0.7), rg['chest'], bevel=0.003))
            a.reg(box('cravate', (0.034, 0.012, 0.20), (0, cd * 1.125 + 0.012, 0.105), tc, rg['chest'], rot=(1, 0, 0), bevel=0.004))
            a.reg(box('noeud', (0.036, 0.016, 0.03), (0, cd * 1.125 + 0.013, 0.225), tc, rg['chest'], bevel=0.005))
            for sd in (1, -1): a.reg(box('revers', (0.045, 0.014, 0.19), (sd * 0.062, cd * 1.13 + 0.005, 0.12), jc, rg['chest'], rot=(2, 0, sd * -13), bevel=0.005))
            a.reg(loft('col_chemise', [(0.25, 0.062, 0.060, 0, 0.0), (0.285, 0.057, 0.056, 0, 0.0)], 'z', 14, M('#eef0f2', 0.7), parent=rg['chest'], step=0.03))
        if 'manteau' in ex:
            a.shells(M(sp.get('coat_col', '#7c8590'), 0.9, sheen=0.4), 0.016, dh=0.022, thighs=True, name='manteau', hem=-0.12)
        if 'tablier' in ex:
            ac = M(sp.get('apron_col', '#f1efe8'), 0.9, sheen=0.3)
            a.reg(box('tablier', (cw * 1.5, 0.014, 0.52), (0, cd * 1.08 + 0.008, -0.26), ac, rg['waist'], rot=(-2, 0, 0), bevel=0.005))
            a.reg(box('bavette', (cw * 1.0, 0.014, 0.17), (0, cd * 1.08 + 0.004, 0.115), ac, rg['chest'], bevel=0.004))
            a.reg(box('lien', (cw * 2.1, cd * 2.2, 0.026), (0, 0.0, 0.0), ac, rg['waist'], bevel=0.003))
        if 'ceinture' in ex:
            a.reg(loft('ceinture', [(-0.09, hw * 0.99, 0.109 + 0.02 * b.belly, 0, 0.006 + 0.03 * b.belly), (-0.07, hw * 0.99, 0.109 + 0.02 * b.belly, 0, 0.006 + 0.03 * b.belly)], 'z', 16, M('#2a1f18', 0.5), parent=rg['pelvis'], step=0.02))
        if 'salopette' in ex:
            oc = M(sp.get('over_col', '#3d5a80'), 0.85, sheen=0.2)
            a.reg(loft('sal_ab', a.sub('abd', -0.11, 0.21, 0.010), 'z', 18, oc, parent=rg['waist'], step=0.03, folds=[(-0.1, 0.1, 0.07, 0.015, 2, 0.2)]))
            a.reg(loft('sal_th', a.sub('thorax', 0.0, 0.12, 0.010), 'z', 18, oc, parent=rg['chest'], step=0.03))
            a.reg(box('poche_pl', (0.08, 0.012, 0.06), (0, cd * 1.09 + 0.002, 0.07), M('#314a6b', 0.85), rg['chest'], bevel=0.003))
            for sd in (1, -1):
                a.reg(box('bretelle', (0.032, 0.013, 0.17), (sd * 0.07, cd * 1.04 + 0.012, 0.20), oc, rg['chest'], rot=(8, 0, sd * 5), bevel=0.003))
                a.reg(ellipsoid('bouton', (sd * 0.07, cd * 1.07 + 0.012, 0.115), (0.011, 0.007, 0.011), M('#c9b46a', 0.35, metal=0.8), rg['chest'], n=5, sides=8))
        for hs in ('casque', 'casquette', 'paille', 'toque', 'bob', 'bonnet'):
            if hs in ex: a.hat(hs, hp, hk, sp)
        if 'sac_dos' in ex:
            a.reg(box('sac_dos', (0.22, 0.12, 0.28), (0, -cd * 1.25 - 0.03, 0.15), M(sp.get('bag_col', '#d65a31'), 0.7), rg['chest'], bevel=0.02))
            for sd in (1, -1): a.reg(box('sangle', (0.03, cd * 2.1, 0.012), (sd * 0.07, 0.0, 0.215), M('#222222', 0.8), rg['chest'], bevel=0.003))
        if 'badge' in ex:
            a.reg(box('badge', (0.05, 0.008, 0.035), (0.075, cd * 1.12 + 0.003, 0.13), M('#f4f0e6', 0.6), rg['chest'], bevel=0.002))
            a.reg(box('badge2', (0.05, 0.004, 0.012), (0.075, cd * 1.12 + 0.007, 0.145), M(sp.get('badge_col', '#2a5fb0'), 0.5), rg['chest']))
        if 'echarpe' in ex:
            a.reg(loft('echarpe', [(0.24, 0.08, 0.078, 0, 0.0), (0.30, 0.073, 0.070, 0, 0.0)], 'z', 14, M(sp.get('scarf_col', '#a23a3a'), 0.9, sheen=0.5), parent=rg['chest'], step=0.02, folds=[(0.24, 0.30, 0.04, 0.05, 3, 0)]))
        if 'lunettes' in ex:
            for sd in (1, -1): a.reg(loft('verre', [(0, 0.017 * hk, 0.017 * hk, 0, 0), (0.004, 0.017 * hk, 0.017 * hk, 0, 0)], 'y', 12, M('#202428', 0.3, metal=0.5), parent=rg['head'], loc=hp(sd * 0.033, 0.092, 0.022), step=0.004))
            a.reg(box('pont', (0.078 * hk, 0.004, 0.004), hp(0, 0.094, 0.032), M('#202428', 0.3), rg['head']))

    def hat(a, kind, hp, hk, sp):
        par = a.rig['head']; hm = M(sp.get('hat_col', '#e8c21a'), 0.5, spec=0.5)
        if kind == 'casque':
            a.reg(ellipsoid('casque', hp(0, -0.006, 0.046), (0.092 * hk, 0.108 * hk, 0.100 * hk), hm, par, n=10, sides=18, clip=((0, -0.30, 1.0), -0.007 * hk)))
            a.reg(box('visiere', (0.12 * hk, 0.024 * hk, 0.008), hp(0, 0.108, 0.082), hm, par, rot=(10, 0, 0), bevel=0.003))
            a.reg(box('arete', (0.026 * hk, 0.15 * hk, 0.012), hp(0, 0.0, 0.137), hm, par, bevel=0.004))
        elif kind in ('casquette', 'bob'):
            a.reg(ellipsoid('casquette', hp(0, -0.004, 0.032), (0.088 * hk, 0.105 * hk, 0.092 * hk), hm, par, n=10, sides=18, clip=((0, -0.40, 1.0), -0.012 * hk)))
            a.reg(box('visiere', ((0.12 if kind == 'casquette' else 0.105) * hk, 0.036 * hk, 0.007), hp(0, 0.112, 0.074), hm, par, rot=(8, 0, 0), bevel=0.003))
            a.reg(ellipsoid('bouton_c', hp(0, 0, 0.122), (0.012 * hk,) * 3, hm, par, n=5, sides=8))
        elif kind == 'paille':
            pm = M('#d9c07a', 0.85)
            a.reg(loft('paille', [(0.0, 0.20 * hk, 0.20 * hk, 0, 0), (0.012, 0.19 * hk, 0.19 * hk, 0, 0), (0.03, 0.1 * hk, 0.1 * hk, 0, 0)], 'z', 24, pm, parent=par, loc=hp(0, -0.018, 0.078), rot=(-24, 0, 0), step=0.01, cap0=0.004, folds=[(0.0, 0.015, 0.2, 0.05, 2, 0.4)]))
            a.reg(loft('paille_h', [(0.0, 0.098 * hk, 0.108 * hk, 0, 0), (0.07 * hk, 0.094 * hk, 0.102 * hk, 0, 0), (0.085 * hk, 0.075 * hk, 0.08 * hk, 0, 0)], 'z', 20, pm, parent=par, loc=hp(0, -0.018, 0.078), rot=(-24, 0, 0), step=0.02, cap1=0.02))
            a.reg(loft('paille_ruban', [(0.012, 0.100 * hk, 0.110 * hk, 0, 0), (0.03, 0.0995 * hk, 0.1095 * hk, 0, 0)], 'z', 20, M(sp.get('hat_band', '#7a3b2a'), 0.8), parent=par, loc=hp(0, -0.018, 0.078), rot=(-24, 0, 0), step=0.02))
        elif kind == 'toque':
            tm = M('#f4f2ec', 0.9, sheen=0.3)
            a.reg(loft('toque', [(0.0, 0.082 * hk, 0.095 * hk, 0, 0), (0.07 * hk, 0.088 * hk, 0.1 * hk, 0, 0), (0.10 * hk, 0.105 * hk, 0.115 * hk, 0, 0), (0.14 * hk, 0.11 * hk, 0.118 * hk, 0, 0), (0.155 * hk, 0.09 * hk, 0.095 * hk, 0, 0)], 'z', 20, tm,
                       parent=par, loc=hp(0, -0.004, 0.06), step=0.02, cap1=0.03 * hk, folds=[(0.07 * hk, 0.19 * hk, 0.05, 0.035, 5, 0.5)]))
        elif kind == 'bonnet':
            a.reg(ellipsoid('bonnet', hp(0, -0.004, 0.025), (0.086 * hk, 0.103 * hk, 0.105 * hk), hm, par, n=10, sides=18, clip=((0, -0.30, 1.0), -0.005 * hk)))

    # ---- accessoires ------------------------------------------------------------------------------------------------------------------------------------------
    def clear_props(a):
        names = set()
        for p in a.props:
            try: names.add(p.name); names.update(c.name for c in p.children_recursive)
            except ReferenceError: pass
        for n in names:
            o = bpy.data.objects.get(n)
            if o is not None: bpy.data.objects.remove(o, do_unlink=True)
        a.props = []
        try: bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
        except Exception: pass

    def all_objects(a):
        return list(a.root.children_recursive)

    def destroy(a):
        a.clear_props()
        for o in list(a.root.children_recursive) + [a.root]:
            try: bpy.data.objects.remove(o, do_unlink=True)
            except Exception: pass
        a.parts = []


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Scène, caméra, rendu
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
class Studio:
    def __init__(st, ech=ECH, samples=24, threads=2):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _MATS.clear()
        sc = bpy.context.scene; st.sc = sc; st.ech = ech
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 3
        c.glossy_bounces = 2; c.transmission_bounces = 0; c.volume_bounces = 0; c.transparent_max_bounces = 2; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.film_exposure = 1.0
        c.sample_clamp_indirect = 8.0
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
        sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.compression = 15
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
        sc.render.filter_size = 1.1
        f = ech / 6.0; W, H = int(round(CELL[0] * f)), int(round(CELL[1] * f)); ax, ay = ANCRE[0] * f, ANCRE[1] * f
        st.W, st.H, st.ax, st.ay = W, H, ax, ay
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
        ppc = PPC_BASE * ech; cam = GAB.camera((1, 1), ppc, 5.0); st.ppm = cam['px_par_m']; st.ppm_v = GAB.PX_PAR_M_V_JEU * ppc / GAB.TW
        cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / st.ppm; cd.clip_start = 1; cd.clip_end = 400
        co = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(co); sc.camera = co; st.cam = co
        co.rotation_euler = tuple(math.radians(x) for x in cam['rotation_deg']); co.location = tuple(cam['location'])
        cd.shift_x = -(ax - W / 2) / max(W, H); cd.shift_y = (H / 2 - ay) / max(W, H)
        bpy.context.view_layer.update()
        px = st.project((0, 0, 0))
        if abs(px[1] - ay) > 1.0: cd.shift_y = -cd.shift_y; bpy.context.view_layer.update(); px = st.project((0, 0, 0))
        assert abs(px[0] - ax) < 1.0 and abs(px[1] - ay) < 1.0, ('ancre', px, (ax, ay))
        # soleil du jeu
        sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 4.4; sd.angle = math.radians(5.0); sd.color = (1.0, 0.96, 0.9)
        so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = Vector((0.80, 0.35, -0.70)).normalized().to_track_quat('-Z', 'Y').to_euler(); st.sun = so
        # ciel doux
        wd = bpy.data.worlds.new('ciel'); wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.60, 0.68, 0.82, 1); bg.inputs['Strength'].default_value = 0.62; sc.world = wd
        # sol : rebond chaud, invisible à la caméra (pass couleur) ; récepteur d'ombre (pass ombre)
        bpy.ops.mesh.primitive_plane_add(size=12); g = bpy.context.active_object; g.name = 'sol'; g.data.materials.append(M('#8d856f', 1.0, spec=0.0)); st.ground = g
        g.visible_camera = False
        st.actor = None

    def project(st, p):
        from bpy_extras.object_utils import world_to_camera_view
        v = world_to_camera_view(st.sc, st.cam, Vector(p)); return v.x * st.W, (1 - v.y) * st.H

    def set_dir(st, name):
        x, y = DIR_VEC[name]; phi = math.degrees(math.atan2(y, x)); st.actor.root.rotation_euler = (0, 0, math.radians(phi - 90))

    def render(st, path, shadow=False, samples=None):
        sc = st.sc; objs = st.actor.all_objects()
        if samples: sc.cycles.samples = samples
        for o in objs:
            if o.type != 'EMPTY': o.visible_camera = not shadow
        st.ground.visible_camera = shadow; st.ground.is_shadow_catcher = shadow
        sc.render.resolution_percentage = 50 if shadow else 100
        sc.render.filepath = path; bpy.ops.render.render(write_still=True); sc.render.resolution_percentage = 100


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Accessoires (dans le repère du personnage ; sous props_root)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def path_tube(name, pts, r, mat, parent, sides=8, r_end=None):
    """Tube lissé (Catmull-Rom) le long d'une polyligne de points (m), rayon r."""
    P = [V3(p) for p in pts]
    if len(P) < 2: return None
    dense = []
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(8):
            t = j / 8; t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(P[-1])
    bm = bmesh.new(); rows = []
    for i, p in enumerate(dense):
        tg = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized()
        ref = V3((0, 0, 1)) if abs(tg.z) < 0.9 else V3((1, 0, 0)); u = tg.cross(ref).normalized(); v = tg.cross(u).normalized()
        rr = r if r_end is None else r + (r_end - r) * i / (len(dense) - 1)
        rows.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * rr) for k in range(sides)])
    for i in range(len(rows) - 1):
        for k in range(sides): bm.faces.new((rows[i][k], rows[i][(k + 1) % sides], rows[i + 1][(k + 1) % sides], rows[i + 1][k]))
    for row in (rows[0], rows[-1]):
        c = bm.verts.new(sum((v.co for v in row), V3()) / sides); bm.faces.new([row[k] for k in range(sides)][::1] + []) if False else None
        for k in range(sides): bm.faces.new((row[k], row[(k + 1) % sides], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); link(ob, parent); return ob


def prop_group(a, name):
    g = empty('prop_' + name, a.props_root); a.props.append(g); return g


def look_at(a_from, a_to):
    d = (V3(a_to) - V3(a_from)).normalized(); return d


def oriented_box(name, size, p0, p1, mat, parent, up=(0, 0, 1), bevel=0.004):
    """Boîte dont l'axe Y local va de p0 à p1 (longueur = |p1 - p0| si size[1] is None)."""
    d = V3(p1) - V3(p0); L = d.length; d.normalize(); u = V3(up); x = d.cross(u)
    if x.length < 1e-4: x = V3((1, 0, 0))
    x.normalize(); z = x.cross(d).normalized()
    ob = box(name, (size[0], L if size[1] is None else size[1], size[2]), (0, 0, 0), mat, parent, bevel=bevel)
    ob.matrix_basis = mat_from_axes(x, d, z, (V3(p0) + V3(p1)) / 2); return ob


def build_prop(a, kind, J, P, **kw):
    """Crée l'accessoire `kind` ; J = articulations résolues ; kw : position, couleurs…"""
    if 'hang' in kw:
        side, off = kw['hang']; kw = dict(kw, c=tuple(J['joints']['wrist_' + side] + V3(off)))
    g = prop_group(a, kind)
    if kind == 'caisse':
        c = V3(kw['c']); sz = kw.get('size', (0.44, 0.30, 0.22)); col = kw.get('col', '#7d5a3a'); bm = M(col, 0.7)
        g.location = c; g.rotation_euler = (0, 0, math.radians(kw.get('yaw', 0)))
        box('caisse', sz, (0, 0, 0), bm, g, bevel=0.012)
        box('caisse_int', (sz[0] - 0.05, sz[1] - 0.05, 0.02), (0, 0, sz[2] / 2 - 0.004), M('#3d2a18', 0.9), g)
        for sd in (1, -1):
            box('poignee', (0.012, 0.11, 0.035), (sd * sz[0] / 2, 0, sz[2] * 0.2), M('#2a1c10', 0.9), g)
            box('planche', (sz[0] + 0.004, 0.012, 0.012), (0, sd * sz[1] / 2, sz[2] * 0.0), M('#5e4329', 0.8), g)
        content = kw.get('content')
        if content in ('raisin', 'tomate', 'pomme', 'orange'):
            cc = {'raisin': '#4a2a5a', 'tomate': '#c8341f', 'pomme': '#b8482c', 'orange': '#e08a1c'}[content]; rnd = random.Random(5)
            for i in range(14):
                x = (rnd.random() - 0.5) * (sz[0] - 0.08); y = (rnd.random() - 0.5) * (sz[1] - 0.08)
                ellipsoid('fruit', (x, y, sz[2] / 2 + 0.012 + rnd.random() * 0.02), (0.032, 0.032, 0.03), M(cc, 0.45, spec=0.5), g, n=5, sides=8)
        elif content == 'oeufs':
            for i in range(6):
                for j in range(3): ellipsoid('oeuf', (-0.15 + i * 0.06, -0.07 + j * 0.07, sz[2] / 2 + 0.02), (0.022, 0.022, 0.03), M('#efe3c8', 0.5), g, n=5, sides=8)
    elif kind == 'carton':
        c = V3(kw['c']); sz = kw.get('size', (0.42, 0.32, 0.28)); g.location = c; g.rotation_euler = (0, 0, math.radians(kw.get('yaw', 0)))
        box('carton', sz, (0, 0, 0), M('#b58a55', 0.85), g, bevel=0.008)
        box('ruban', (0.05, sz[1] + 0.004, sz[2] + 0.004), (0, 0, 0), M('#d8cfa8', 0.5), g)
        box('etiquette', (0.10, 0.004, 0.06), (0.12, sz[1] / 2 + 0.002, 0.03), M('#f1efe8', 0.7), g)
    elif kind == 'brouette':
        y0 = kw.get('y0', 0.34); z = kw.get('z', 0.0); g.location = (0, 0, z); col = kw.get('col', '#4a7a3a'); mt = M(col, 0.5, spec=0.5); steel = M('#3a3d42', 0.5, metal=0.7)
        # bac : tronc de pyramide ouvert (cuve), roue, jambes, mancherons
        yc = y0 + 0.85
        tb = loft('bac', [(-0.13, 0.215, 0.215, 0, 0), (0.0, 0.265, 0.265, 0, 0), (0.13, 0.31, 0.31, 0, 0)], 'z', 4, mt, step=0.13, parent=g, loc=(0, yc, 0.55), rot=(0, 0, 45), cap0=0.0)
        tb.scale = (0.95, 1.22, 1.0)
        box('fond_bac', (0.42, 0.56, 0.02), (0, yc, 0.41), mt, g, bevel=0.006)
        box('bord_bac', (0.60, 0.80, 0.014), (0, yc, 0.676), M('#3d6a30', 0.5, spec=0.5), g, bevel=0.005)
        box('contenu_bac', (0.52, 0.72, 0.02), (0, yc, 0.672), M('#5b4630' if kw.get('charge') else '#2c2c2c', 0.95), g)
        wheel = prop_group(a, 'roue'); wheel.parent = g; wheel.location = (0, y0 + 1.42, 0.22); wheel.rotation_euler = (math.radians(kw.get('roue', 0)), 0, 0)
        cyl('pneu', 0.22, 0.07, (0, 0, 0), M('#1b1b1b', 0.9), wheel, rot=(0, 90, 0), sides=20, cap=0.0).scale = (1, 1, 1)
        cyl('jante', 0.14, 0.075, (0, 0, 0), M('#9aa0a8', 0.4, metal=0.6), wheel, rot=(0, 90, 0), sides=16)
        for sd in (1, -1):
            oriented_box('mancheron', (0.035, None, 0.03), (sd * 0.26, y0, 0.78), (sd * 0.22, y0 + 1.05, 0.52), M('#b6824a', 0.7), g)
            oriented_box('fourche', (0.025, None, 0.03), (sd * 0.17, y0 + 1.42, 0.22), (sd * 0.22, y0 + 1.1, 0.50), steel, g)
            oriented_box('jambe', (0.03, None, 0.03), (sd * 0.23, y0 + 0.62, 0.45), (sd * 0.26, y0 + 0.50, 0.0), steel, g)
        if kw.get('charge'):
            rnd = random.Random(3)
            for i in range(16):
                ellipsoid('terre', ((rnd.random() - 0.5) * 0.44, yc + (rnd.random() - 0.5) * 0.6, 0.69 + rnd.random() * 0.03), (0.06, 0.06, 0.045), M('#5b4630', 0.95), g, n=4, sides=6)
    elif kind == 'tablette':
        c = V3(kw['c']); rot = kw.get('rot', (-60, 0, 0)); g.location = c; g.rotation_euler = tuple(math.radians(x) for x in rot)
        box('tab', (0.24, 0.012, 0.17), (0, 0, 0), M('#1d2026', 0.35, metal=0.4), g, bevel=0.006)
        box('ecran', (0.22, 0.003, 0.15), (0, 0.0065, 0), M('#bfe0ff', 0.2, emit=1.6), g)
        for i in range(3): box('ligne', (0.12 - i * 0.02, 0.0015, 0.008), (-0.03, 0.0082, 0.04 - i * 0.04), M('#2f6fb0', 0.3, emit=0.4), g)
    elif kind == 'presse_papiers':
        c = V3(kw['c']); g.location = c; g.rotation_euler = tuple(math.radians(x) for x in kw.get('rot', (-70, 0, 0)))
        box('planche', (0.23, 0.012, 0.32), (0, 0, 0), M('#8a6a44', 0.7), g, bevel=0.004); box('feuille', (0.2, 0.004, 0.28), (0, 0.007, -0.01), M('#f2f0e8', 0.8), g); box('pince', (0.08, 0.016, 0.03), (0, 0.01, 0.14), M('#9aa0a8', 0.4, metal=0.7), g)
    elif kind == 'binette':   # outil à long manche : lame en p1, manche vers p0
        p0 = V3(kw['p0']); p1 = V3(kw['p1'])
        oriented_box('manche', (0.042, None, 0.042), p0, p1, M('#c9a063', 0.7), g, bevel=0.012)
        d = (p0 - p1).normalized(); ang = math.atan2(d.x, -d.y) if False else 0
        bl = oriented_box('lame', (0.24, None, 0.022), p1 + V3((0, 0, 0.0)), p1 + (V3((0, 0, -0.04)) + d * -0.0) * 0 + V3((0, 0.0, -0.0)) + d * -0.14, M('#c3cad2', 0.35, metal=0.6), g, up=(1, 0, 0), bevel=0.004)
    elif kind == 'secateurs':
        c = V3(kw['c']); g.location = c; g.rotation_euler = tuple(math.radians(x) for x in kw.get('rot', (0, 0, 0)))
        box('lame', (0.012, 0.11, 0.012), (0, 0.06, 0), M('#9aa0a8', 0.3, metal=0.9), g); box('manche', (0.02, 0.09, 0.02), (0, -0.02, 0), M('#c0361f', 0.6), g)
    elif kind == 'grappe':
        c = V3(kw['c']); g.location = c; rnd = random.Random(kw.get('seed', 2))
        for i in range(16):
            ellipsoid('grain', ((rnd.random() - 0.5) * 0.05, (rnd.random() - 0.5) * 0.05, -rnd.random() * 0.12), (0.017, 0.017, 0.017), M(kw.get('col', '#4a2a5a'), 0.4, spec=0.6), g, n=4, sides=8)
    elif kind == 'panier':
        c = V3(kw['c']); g.location = c
        loft('panier', [(-0.17, 0.12, 0.12, 0, 0), (0.0, 0.17, 0.17, 0, 0), (0.0, 0.17, 0.17, 0, 0)], 'z', 14, M('#a87c48', 0.9), step=0.03, parent=g, loc=(0, 0, 0.17), cap0=0.01)
        path_tube('anse', [(-0.17, 0, 0.34), (-0.09, 0, 0.47), (0.0, 0, 0.5), (0.09, 0, 0.47), (0.17, 0, 0.34)], 0.011, M('#8a6234', 0.9), g)
        if kw.get('content'):
            rnd = random.Random(7)
            for i in range(14): ellipsoid('grain', ((rnd.random() - 0.5) * 0.24, (rnd.random() - 0.5) * 0.24, 0.33 + rnd.random() * 0.03), (0.032, 0.032, 0.032), M('#4a2a5a', 0.4, spec=0.6), g, n=4, sides=8)
    elif kind == 'seau':
        c = V3(kw['c']); g.location = c
        loft('seau', [(-0.22, 0.095, 0.095, 0, 0), (0.0, 0.125, 0.125, 0, 0)], 'z', 16, M(kw.get('col', '#4f7fb0'), 0.5), step=0.1, parent=g, loc=(0, 0, 0.0), cap0=0.01)
        path_tube('anse_seau', [(-0.12, 0, -0.01), (-0.06, 0, 0.08), (0.0, 0, 0.1), (0.06, 0, 0.08), (0.12, 0, -0.01)], 0.006, M('#2a2a2a', 0.6), g)
    elif kind == 'sac_courses':
        c = V3(kw['c']); g.location = c; g.rotation_euler = (0, 0, math.radians(kw.get('yaw', 0)))
        bm_ = M(kw.get('col', '#d9b46a'), 0.85)
        box('sac', (0.26, 0.15, 0.30), (0, 0, -0.16), bm_, g, bevel=0.012)
        path_tube('anse1', [(-0.07, 0, -0.01), (-0.04, 0, 0.06), (0.0, 0, 0.075), (0.04, 0, 0.06), (0.07, 0, -0.01)], 0.007, M('#bfa05a', 0.8), g)
        box('baguette', (0.05, 0.05, 0.28), (0.06, 0.0, -0.05), M('#c89a5a', 0.7), g, rot=(8, 0, 4), bevel=0.02)
    elif kind == 'sac_main':
        c = V3(kw['c']); g.location = c; g.rotation_euler = (0, 0, math.radians(kw.get('yaw', 0)))
        box('sacm', (0.26, 0.09, 0.19), (0, 0, -0.14), M(kw.get('col', '#7a3b2a'), 0.55, spec=0.5), g, bevel=0.02)
        path_tube('ansem', [(-0.07, 0, -0.04), (-0.05, 0, 0.03), (0.0, 0, 0.05), (0.05, 0, 0.03), (0.07, 0, -0.04)], 0.007, M('#4a2418', 0.5), g)
    elif kind == 'poele':   # poêle dont le manche part de la main (c) vers l'avant (yaw)
        c = V3(kw['c']); g.location = c; g.rotation_euler = tuple(math.radians(x) for x in kw.get('rot', (0, 0, 0)))
        box('manche', (0.028, 0.28, 0.02), (0, 0.14, 0), M('#26231f', 0.5), g, bevel=0.006)
        cyl('poele', 0.14, 0.04, (0, 0.40, 0.0), M('#2f3134', 0.35, metal=0.7), g, sides=20, cap=0.0)
        ellipsoid('contenu', (0, 0.40, 0.022), (0.105, 0.105, 0.02), M('#d8b04a', 0.6), g, n=4, sides=14)
    elif kind == 'plateau':
        c = V3(kw['c']); g.location = c; g.rotation_euler = (0, 0, math.radians(kw.get('yaw', 0)))
        cyl('plat', 0.20, 0.014, (0, 0, 0), M('#cfd3d8', 0.3, metal=0.8), g, sides=22)
        ellipsoid('cloche', (0, 0, 0.05), (0.11, 0.11, 0.07), M('#e8eaec', 0.25, metal=0.8), g, n=6, sides=14, clip=((0, 0, 1), -0.005))
        ellipsoid('pain', (0.1, 0.09, 0.02), (0.07, 0.035, 0.03), M('#c58a3d', 0.7), g, n=5, sides=10)
    elif kind == 'tuyau':
        # lance dans la main droite (c), tuyau qui traîne derrière, jet d'eau
        c = V3(kw['c']); d = V3(kw.get('dir', (0, 0.8, -0.6))).normalized(); nz = c + d * 0.28
        oriented_box('lance', (0.03, None, 0.03), c - d * 0.06, nz, M('#d4a21c', 0.45, metal=0.3), g, bevel=0.008)
        oriented_box('embout', (0.036, None, 0.036), nz - d * 0.01, nz + d * 0.05, M('#b52a1e', 0.5), g, bevel=0.008)
        pts = kw.get('route', [])
        if pts: path_tube('flexible', [c - d * 0.05] + [V3(p) for p in pts], 0.019, M('#2f6f8f', 0.55), g)
        if kw.get('jet', True):
            tip = nz + d * 0.05; end = tip + d * kw.get('jet_len', 0.9)
            m = bpy.data.materials.new('jet'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value = (0.75, 0.9, 1.0, 1); em.inputs['Strength'].default_value = 0.9; mix.inputs['Fac'].default_value = 0.38
            nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
            path_tube('jet', [tip, tip + d * 0.35 + V3((0, 0, 0.02)), tip + d * 0.7 + V3((0, 0, -0.08)), end], 0.006, m, g, sides=6, r_end=0.03)
            for q in g.children:
                if q.name.startswith('jet'): q.visible_shadow = False
    elif kind == 'volant':   # volant torique incliné vers le conducteur ; `roll` fait tourner les branches
        c = V3(kw['c']); g.location = c; g.rotation_euler = tuple(math.radians(x) for x in kw.get('rot', (35, 0, 0))); R = 0.19; mt = M('#1c1d20', 0.55, spec=0.35); roll = math.radians(kw.get('roll', 0))
        path_tube('jante', [(R * math.cos(t), R * math.sin(t), 0) for t in [2 * math.pi * k / 26 for k in range(27)]], 0.017, mt, g, sides=8)
        cyl('moyeu', 0.05, 0.05, (0, 0, 0), M('#2a2b2f', 0.5), g, sides=14, cap=0.01)
        for k in range(3):
            an = roll + math.radians(90 + 120 * k)
            oriented_box('branche', (0.026, None, 0.016), (0, 0, 0), (R * 0.97 * math.cos(an), R * 0.97 * math.sin(an), 0), mt, g, up=(0, 0, 1), bevel=0.004)
    elif kind == 'colonne':
        oriented_box('colonne', (0.07, None, 0.07), kw['p0'], kw['p1'], M('#2a2c30', 0.5, metal=0.5), g, bevel=0.012)
    elif kind == 'chaise':   # c = (x, y, 0) : sol sous le bassin ; seat = hauteur d'assise
        c = V3(kw['c']); seat = kw.get('seat', 0.46); g.location = c; mt = M(kw.get('col', '#3a4352'), 0.85, sheen=0.3); steel = M('#2a2c30', 0.45, metal=0.7)
        if kw.get('cabine'):
            box('assise', (0.52, 0.52, 0.10), (0, 0.03, seat - 0.05), mt, g, bevel=0.03)
            box('dossier', (0.50, 0.11, 0.66), (0, -0.25, seat + 0.28), mt, g, rot=(-9, 0, 0), bevel=0.035)
            box('appuie_tete', (0.27, 0.10, 0.16), (0, -0.29, seat + 0.66), mt, g, rot=(-9, 0, 0), bevel=0.035)
            for sd in (1, -1): box('joue', (0.07, 0.42, 0.15), (sd * 0.285, 0.02, seat + 0.05), mt, g, bevel=0.02)
            box('socle', (0.36, 0.36, seat - 0.10), (0, -0.01, (seat - 0.10) / 2), steel, g, bevel=0.01)
        else:
            box('assise', (0.48, 0.48, 0.07), (0, 0.02, seat - 0.035), mt, g, bevel=0.025)
            box('dossier', (0.44, 0.07, 0.46), (0, -0.245, seat + 0.27), mt, g, rot=(-7, 0, 0), bevel=0.03)
            for sd in (1, -1):
                box('accoudoir', (0.04, 0.30, 0.03), (sd * 0.265, -0.02, seat + 0.21), steel, g, bevel=0.008); box('montant', (0.03, 0.04, 0.17), (sd * 0.265, -0.14, seat + 0.12), steel, g, bevel=0.006)
            cyl('piston', 0.024, seat - 0.12, (0, 0, 0.09 + (seat - 0.12) / 2), steel, g, sides=10)
            for k in range(5):
                an = math.radians(90 + 72 * k); ex, ey = 0.27 * math.cos(an), 0.27 * math.sin(an)
                oriented_box('branche', (0.045, None, 0.028), (0, 0, 0.095), (ex, ey, 0.06), steel, g, bevel=0.006); cyl('roulette', 0.03, 0.04, (ex, ey, 0.03), M('#17181a', 0.7), g, sides=8)
    return g


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Poses d'action : chaque pose renvoie (P, accessoires) pour la frame i / n ; mains aux accessoires, pieds au sol (IK)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def sm(u): return u * u * (3 - 2 * u)
def clamp(x, a, b): return max(a, min(b, x))
def nrm(v): return V3(v).normalized()


def foot_state(u, s, lift):
    """u in [0,1) : appui 0..0.5 (talon posé, avance +s -> -s), envol 0.5..1. Renvoie (y, z, pitch)."""
    if u < 0.5:
        k = u / 0.5; y = s - 2 * s * k; pitch = 14 - 46 * sm(clamp((k - 0.35) / 0.65, 0, 1)) - 14 * sm(clamp(k / 0.35, 0, 1)); z = 0.0
        if pitch > 0: z = 0.012 * pitch / 14
        else: z = 0.13 * math.sin(math.radians(-pitch))
        return y, z, pitch
    k = (u - 0.5) / 0.5; y = -s + 2 * s * sm(k); pitch = -32 + 46 * sm(k); z = lift * math.sin(math.pi * k) ** 0.9 + 0.13 * math.sin(math.radians(max(0, -pitch)))
    return y, z, pitch


def walk_P(b, phi, s=None, lift=0.10, lean=3.0, arms=1.0, sway=1.0, hands=True):
    L = b.thigh + b.shin
    s = s if s is not None else 0.364 * L
    P = {}
    zh = b.ank + L * (0.957 - 0.0275 * math.cos(4 * math.pi * phi)); P['pelvis_pos'] = (0.012 * math.sin(2 * math.pi * phi) * sway, 0.0, zh)
    c = math.cos(2 * math.pi * phi)
    P['pelvis_rot'] = (lean, -2.5 * math.sin(2 * math.pi * phi) * sway * 0, 5.0 * c * sway)
    P['waist'] = (lean * 0.6, 0, -4.0 * c * sway); P['chest'] = (0, 0, -4.0 * c * sway); P['head'] = (-lean * 1.6, 0, 1.0 * c)
    for nm, side, ph in (('R', 1, phi), ('L', -1, (phi + 0.5) % 1)):
        y, z, pitch = foot_state(ph, s, lift)
        P['foot_' + nm] = dict(pos=(side * b.hipX * 1.1, y, z), pitch=pitch, yaw=-side * 5)
    if hands:
        for nm, side, ph in (('R', 1, phi), ('L', -1, (phi + 0.5) % 1)):
            f = -math.cos(2 * math.pi * ph) * (1 if nm == 'R' else 1)   # bras opposé à la jambe : jambe avancée (ph=0) -> bras en arrière
            f = -math.cos(2 * math.pi * phi) if nm == 'R' else math.cos(2 * math.pi * phi)
            y = (0.23 * f if f > 0 else 0.17 * f) * arms + 0.02; z = b.shZ - 0.54 * b.armk + 0.075 * max(f, 0) * arms
            P['hand_' + nm] = dict(pos=(side * (b.shX + 0.05), y, z), grip=0.3 + 0.1 * max(f, 0), n=(-side, 0.3, 0.1))
    return P


def stand_feet(b, y=0.0, dy=0.0, spread=1.15, yaw=7):
    return {'foot_R': dict(pos=(b.hipX * spread, y + dy, 0), yaw=-yaw), 'foot_L': dict(pos=(-b.hipX * spread, y - dy, 0), yaw=yaw)}


def pose_debout(b, i, n, ctx):
    ph = i / n; sw = math.sin(2 * math.pi * ph); P = stand_feet(b, spread=1.35)
    P['pelvis_pos'] = (0.012 * sw, 0.0, b.hipZ * 0.985 - 0.004 * math.cos(2 * math.pi * ph)); P['pelvis_rot'] = (0, 2.0 * sw, 0); P['waist'] = (1, -1.5 * sw, 0); P['chest'] = (0, 0, 0)
    P['head'] = (-3, 0, 5 * sw)
    side_r = dict(pos=(b.shX + 0.065, 0.045, b.shZ - 0.505 * b.armk + 0.004 * sw), grip=0.3, n=(-1, 0.2, 0.0)); side_l = dict(pos=(-(b.shX + 0.065), 0.035, b.shZ - 0.505 * b.armk - 0.004 * sw), grip=0.3, n=(1, 0.2, 0.0))
    P['hand_R'] = ctx.get('main_R', side_r); P['hand_L'] = ctx.get('main_L', side_l)
    return P, carry_bag(b, P, ctx)


def carry_bag(b, P, ctx, bob=0.0):
    """Sac porté à la main droite (bras presque immobile) : renvoie les accessoires."""
    if not ctx.get('sac'): return []
    z = b.shZ - 0.55 * b.armk - 0.02 + bob
    P['hand_R'] = dict(pos=(b.shX + 0.065, 0.015, z), f=(0, 0.05, -1), n=(-1, 0.1, 0), grip=0.95, pole=(0.9, -0.5, -0.2))
    kind = 'sac_main' if ctx['sac'] == 'main' else 'sac_courses'
    return [(kind, dict(hang=('R', (0.0, 0.0, -0.02)), col=ctx.get('sac_col'), yaw=90))]


def pose_marche(b, i, n, ctx):
    P = walk_P(b, i / n, arms=ctx.get('arms', 1.0), lean=ctx.get('lean', 3.0))
    return P, carry_bag(b, P, ctx, bob=0.01 * math.cos(4 * math.pi * i / n))


def pose_course(b, i, n, ctx):
    P = walk_P(b, i / n, s=0.5 * (b.thigh + b.shin), lift=0.22, lean=9, arms=1.6)
    return P, []


def pose_porte_caisse(b, i, n, ctx):
    phi = i / n; P = walk_P(b, phi, lean=-2.0, arms=0.0, hands=False, sway=0.6)
    zb = P['pelvis_pos'][2]; bobz = zb - (b.ank + (b.thigh + b.shin) * 0.9295)
    cz = b.shZ - 0.40 + bobz; cy = 0.34; size = ctx.get('caisse', (0.44, 0.30, 0.22)); hw_ = size[0] / 2 + 0.008
    P['chest'] = (-3, 0, P['chest'][2] * 0.3); P['waist'] = (0, 0, 0)
    P['hand_R'] = dict(pos=(hw_, cy, cz), f=(-0.1, 0.55, -0.82), n=(-1, 0, 0.1), grip=0.75, pole=(0.9, -0.2, -0.5))
    P['hand_L'] = dict(pos=(-hw_, cy, cz), f=(0.1, 0.55, -0.82), n=(1, 0, 0.1), grip=0.75, pole=(-0.9, -0.2, -0.5))
    return P, [('caisse', dict(c=(0, cy, cz + 0.02), size=size, col=ctx.get('caisse_col', '#7d5a3a'), content=ctx.get('contenu')))] if not ctx.get('carton') else [('carton', dict(c=(0, cy, cz + 0.02)))]


def pose_brouette(b, i, n, ctx):
    phi = i / n; P = walk_P(b, phi, s=0.27 * (b.thigh + b.shin) * 0.9, lean=9.0, arms=0.0, hands=False, sway=0.5)
    zb = P['pelvis_pos'][2]; bobz = zb - (b.ank + (b.thigh + b.shin) * 0.9295)
    hy = 0.50; hz = 0.80 + bobz * 0.2
    P['chest'] = (6, 0, 0); P['waist'] = (8, 0, 0)
    P['hand_R'] = dict(pos=(0.255, hy, hz), f=(0, 1, -0.15), n=(-1, 0, -0.4), grip=0.85, pole=(0.9, -0.3, -0.4))
    P['hand_L'] = dict(pos=(-0.255, hy, hz), f=(0, 1, -0.15), n=(1, 0, -0.4), grip=0.85, pole=(-0.9, -0.3, -0.4))
    # la brouette avance avec le marcheur : la roue tourne ; les mancherons (z 0.78) sont tenus aux mains
    return P, [('brouette', dict(y0=0.30, z=bobz * 0.2, charge=ctx.get('charge', True), roue=-i * 90 * 0.5, col=ctx.get('brouette_col', '#4a7a3a')))]


def pose_travail_penche(b, i, n, ctx):
    k = i / n; c = math.cos(2 * math.pi * k); s_ = math.sin(2 * math.pi * k); tool = ctx.get('outil', 'main')
    P = stand_feet(b, spread=1.6, dy=0.16, yaw=6)
    bend = 62 + 9 * c
    P['pelvis_pos'] = (0, -0.11, b.hipZ - 0.15 - 0.012 * c); P['pelvis_rot'] = (bend * 0.30, 0, 0); P['waist'] = (bend * 0.42, 0, 0); P['chest'] = (bend * 0.28 - 8, 0, 0); P['head'] = (-bend * 0.55, 0, 4 * s_)
    props = []
    sh = V3((0, 0, 0))
    if tool == 'binette':
        # houe : lame au sol devant, manche tenu à deux mains ; mouvement de va-et-vient
        reach = 0.58 + 0.17 * s_; bl = V3((0.24, reach + 0.10, 0.0)); top = V3((0.10, reach - 0.62 + 0.08 * c, 1.02 - 0.08 * max(c, 0)))
        dirv = (top - bl).normalized()
        P['hand_R'] = dict(pos=tuple(bl + dirv * 0.88 + V3((0.0, 0, 0))), f=(0, 0.5, -0.85), n=(-1, 0, 0), grip=0.9, pole=(0.9, -0.2, -0.3))
        P['hand_L'] = dict(pos=tuple(bl + dirv * 0.52 + V3((0.0, 0, 0))), f=(0, 0.6, -0.8), n=(1, 0, 0), grip=0.9, pole=(-0.9, -0.2, -0.3))
        props.append(('binette', dict(p0=tuple(bl + dirv * 1.08), p1=tuple(bl))))
    elif tool == 'cueillette':
        # grappes à hauteur de taille : main droite avec sécateur sur la grappe, main gauche tient la grappe ; panier posé à gauche
        up = 0.5 + 0.5 * c
        gz = 0.35 + 0.05 * up; P['hand_R'] = dict(pos=(0.08, 0.50, gz + 0.03), f=(0, 0.5, -0.8), n=(-1, 0, 0), grip=0.6, pole=(0.9, -0.2, -0.3))
        P['hand_L'] = dict(pos=(-0.06, 0.46, gz + 0.1), f=(0, 0.4, -0.9), n=(1, 0, 0), grip=0.5, pole=(-0.9, -0.2, -0.3))
        props += [('grappe', dict(c=(-0.06, 0.46, gz + 0.06), seed=2 + (i % 2))), ('secateurs', dict(c=(0.08, 0.53, gz + 0.02), rot=(-30, 0, 0))), ('caisse', dict(c=(-0.44, 0.34, 0.11), size=(0.44, 0.30, 0.22), col='#5a6a3a', content='raisin'))]
        P['pelvis_pos'] = (0, -0.10, b.hipZ - 0.12); P['waist'] = (bend * 0.35, 0, 0)
    else:
        z = 0.10 + 0.32 * (0.5 + 0.5 * c); y = 0.52 - 0.05 * c
        P['hand_R'] = dict(pos=(0.10, y, z), f=(0, 0.6, -0.8), n=(-1, 0, 0), grip=0.6 + 0.2 * (1 - c) / 2, pole=(0.9, -0.2, -0.3))
        P['hand_L'] = dict(pos=(-0.10, y + 0.05, z + 0.03), f=(0, 0.6, -0.8), n=(1, 0, 0), grip=0.5, pole=(-0.9, -0.2, -0.3))
        if ctx.get('contenu'): props.append(('caisse', dict(c=(0.5, 0.34, 0.11), size=(0.44, 0.30, 0.22), col='#7d5a3a', content=ctx['contenu'], yaw=90)))
    return P, props


def pose_tuyau(b, i, n, ctx):
    k = i / n; sw = math.sin(2 * math.pi * k); P = stand_feet(b, spread=1.9, dy=0.10, yaw=8)
    P['pelvis_pos'] = (0.01 * sw, -0.02, b.hipZ * 0.97); P['pelvis_rot'] = (4, 0, -5 * sw); P['waist'] = (6, 0, -8 * sw); P['chest'] = (0, 0, -6 * sw); P['head'] = (-8, 0, 0)
    hx = 0.20 + 0.08 * sw; hz = b.shZ - 0.40
    d = nrm((0.35 * sw - 0.1, 0.8, -0.55))
    P['hand_R'] = dict(pos=(hx, 0.38, hz), f=tuple(d), n=(-1, 0, 0.3), grip=0.9, pole=(0.9, -0.2, -0.5))
    P['hand_L'] = dict(pos=(0.02, 0.30, hz - 0.12), f=(0, 0.7, -0.7), n=(1, 0, 0.2), grip=0.7, pole=(-0.9, -0.3, -0.3))
    route = [(0.02, 0.28, hz - 0.14), (-0.10, 0.10, 0.20), (-0.30, -0.25, 0.02), (-0.20, -0.65, 0.02), (0.15, -1.0, 0.02), (0.1, -1.4, 0.02), (-0.2, -1.6, 0.02)]
    return P, [('tuyau', dict(c=(hx, 0.38, hz - 0.02), dir=tuple(d), route=route, jet=ctx.get('jet', True)))]


def pose_tablette(b, i, n, ctx):
    k = i / n; sw = math.sin(2 * math.pi * k); P = stand_feet(b, spread=1.4, yaw=8)
    P['pelvis_pos'] = (0.008 * sw, 0.0, b.hipZ * 0.985); P['pelvis_rot'] = (0, 1.5 * sw, 0); P['chest'] = (-3, 0, 0); P['head'] = (30, 0, 3 * sw)
    tz = b.shZ - 0.25; ty = 0.27
    P['hand_L'] = dict(pos=(-0.11, ty - 0.03, tz - 0.075), f=(0.1, 0.5, 0.8), n=(0.0, -0.3, 1), grip=0.5, pole=(-0.8, -0.5, -0.5))
    P['hand_R'] = dict(pos=(0.10 + 0.01 * max(sw, 0), ty + 0.02, tz + 0.02 - 0.03 * max(-sw, 0)), f=(-0.2, 0.9, 0.2), n=(0.2, -0.2, 1), grip=0.15 + 0.3 * max(-sw, 0), pole=(0.9, -0.4, -0.2))
    return P, [('tablette', dict(c=(-0.01, ty, tz), rot=(-55, 0, 0)))] if ctx.get('support', 'tablette') == 'tablette' else [('presse_papiers', dict(c=(-0.01, ty, tz), rot=(-60, 0, 0)))]


def pose_machine(b, i, n, ctx):
    k = i / n; sw = math.sin(2 * math.pi * k); cw_ = math.cos(2 * math.pi * k); P = stand_feet(b, spread=2.0, dy=0.04, yaw=10)
    P['pelvis_pos'] = (0.0, 0.0, b.hipZ * 0.975); P['pelvis_rot'] = (3, 0, 4 * sw); P['waist'] = (5, 0, -4 * sw); P['chest'] = (3, 0, 0); P['head'] = (14, 0, -6 + 4 * sw)
    z0 = 1.02
    if ctx.get('machine') == 'poele':
        P['hand_R'] = dict(pos=(0.16, 0.40, 0.98 + 0.03 * cw_), f=(0, 0.9, -0.3), n=(-1, 0.1, 0.4), grip=0.95, pole=(0.9, -0.3, -0.4))
        P['hand_L'] = dict(pos=(-0.20, 0.32 + 0.05 * sw, 1.02), f=(0, 0.8, -0.5), n=(1, 0, 0.1), grip=0.8, pole=(-0.9, -0.3, -0.3))
        return P, [('poele', dict(c=(0.16, 0.42, 0.98 + 0.03 * cw_), rot=(-4 + 6 * cw_, 0, 0)))]
    P['hand_R'] = dict(pos=(0.15, 0.37, z0 + 0.06 * sw), f=(0, 0.8, -0.55), n=(-1, 0, 0.3), grip=0.35 + 0.35 * max(0, -sw), pole=(0.9, -0.3, -0.4))
    P['hand_L'] = dict(pos=(-0.19, 0.34 + 0.03 * cw_, z0 - 0.05 + 0.02 * sw), f=(0, 0.8, -0.55), n=(1, 0, 0.3), grip=0.5, pole=(-0.9, -0.3, -0.4))
    return P, []


def pose_assis(b, i, n, ctx):
    """Assis SUR UNE CHAISE INTEGREE au sprite (siège de cabine + volant torique pour le conducteur). Frame 0 : repos ; frame 1 : respiration, tête tournée, un geste (main levée / volant tourné)."""
    g1 = 1 if i % 2 else 0; seat = ctx.get('siege', 0.46); drive = ctx.get('volant', False); hz = seat + 0.09 + 0.004 * g1
    py = -0.10 if drive else -0.05; P = {}
    P['pelvis_pos'] = (0.0, py, hz); P['pelvis_rot'] = (-3 if drive else 4, 0, 0); P['waist'] = (-2 if drive else 3, 0, 2 * g1); P['chest'] = (-1 if drive else 3, 0, 3 * g1); P['head'] = (8 - 3 * g1, 0, -12 * g1 if not drive else 7 * g1)
    P['foot_R'] = dict(pos=(b.hipX * 1.25, 0.42 if not drive else 0.52, 0.0), yaw=-6, pitch=0 if not drive else -18); P['foot_L'] = dict(pos=(-b.hipX * 1.25, 0.36 if not drive else 0.34, 0.0), yaw=6)
    P['pole_leg'] = (0.0, 1.0, 0.25)
    chaise = ('chaise', dict(c=(0, py, 0), seat=seat, col=ctx.get('chaise_col', '#3a4352'), cabine=drive))
    if drive:
        wc = V3((0, 0.44, 1.02)); ex = V3((1, 0, 0)); ey = V3((0, math.cos(math.radians(35)), math.sin(math.radians(35)))); Rw = 0.19; dl = math.radians(9 * g1)
        def on_wheel(th): return tuple(wc + ex * (Rw * math.cos(th)) + ey * (Rw * math.sin(th)))
        P['hand_R'] = dict(pos=on_wheel(math.radians(-18) + dl), f=(-0.2, 0.9, -0.2), n=(-1, 0, 0.2), grip=0.95, pole=(0.9, -0.2, -0.5))
        P['hand_L'] = dict(pos=on_wheel(math.radians(198) + dl), f=(0.2, 0.9, -0.2), n=(1, 0, 0.2), grip=0.95, pole=(-0.9, -0.2, -0.5))
        return P, [chaise, ('volant', dict(c=tuple(wc), rot=(35, 0, 0), roll=9 * g1)), ('colonne', dict(p0=tuple(wc + V3((0, 0.02, -0.03))), p1=(0, 0.66, 0.62)))]
    if ctx.get('mains') == 'poste':     # caissier : mains à hauteur de caisse, devant lui
        P['hand_R'] = dict(pos=(0.12 + 0.03 * g1, 0.38, seat + 0.30 + 0.02 * g1), f=(0, 0.95, -0.3), n=(-0.1, 0.0, -1), grip=0.2, pole=(0.9, -0.2, -0.4))
        P['hand_L'] = dict(pos=(-0.12, 0.36, seat + 0.29), f=(0, 0.95, -0.3), n=(0.1, 0.0, -1), grip=0.2, pole=(-0.9, -0.2, -0.4))
    else:
        P['hand_R'] = dict(pos=(0.17, 0.19, seat + 0.215), f=(0, 0.95, -0.15), n=(-0.2, 0.0, -1), grip=0.3, pole=(0.9, -0.2, -0.4))
        P['hand_L'] = dict(pos=(-0.17, 0.19, seat + 0.215), f=(0, 0.95, -0.15), n=(0.2, 0.0, -1), grip=0.3, pole=(-0.9, -0.2, -0.4))
    if g1:   # geste : main droite levée, paume ouverte
        P['hand_R'] = dict(pos=(0.22, 0.33, seat + 0.52), f=(0.1, 0.85, 0.35), n=(0.0, 0.0, 1), grip=0.1, pole=(0.9, -0.3, -0.2))
    return P, [chaise]


POSES = {   # nom : (frames, fonction)
    'debout': (2, pose_debout), 'marche': (4, pose_marche), 'course': (4, pose_course), 'porte_caisse': (4, pose_porte_caisse), 'brouette': (4, pose_brouette), 'travail_penche': (4, pose_travail_penche),
    'tuyau': (4, pose_tuyau), 'tablette': (2, pose_tablette), 'machine': (4, pose_machine), 'assis': (2, pose_assis),
}


def show_pose(actor, pose, i, ctx=None):
    ctx = dict(actor.spec.get('ctx', {}).get(pose, {}), **(ctx or {})); nfr, fn = POSES[pose]
    P, props = fn(actor.body, i, nfr, ctx)
    actor.clear_props(); J = apply_pose(actor.rig, actor.body, P)
    for kind, kw in props: build_prop(actor, kind, J, P, **kw)
    return J


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Distribution : 15 personnages
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
PERSOS = {
    'ouvrier_agricole': dict(label='Ouvrier agricole', body=dict(sex='m', k=1.01, w=1.08, belly=0.12, head=1.08), skin='#c58c62', top=dict(col='#d8cfba', sleeve='long', cuff='#cfc5ae'), pants='#3d5a80', boots='#4a3626', gloves=None,
                             hair=dict(style='court', col='#5a3a1e'), extras=['salopette', 'paille'], over_col='#3f5f8a', hat_band='#7a3b2a',
                             poses=['debout', 'marche', 'travail_penche', 'brouette', 'porte_caisse'], ctx={'travail_penche': dict(outil='binette'), 'porte_caisse': dict(contenu='pomme')}),
    'eleveur': dict(label='Éleveur en combinaison', body=dict(sex='m', k=1.02, w=1.12, belly=0.28, head=1.08), skin='#e0b08c', top=dict(col='#2f5885', sleeve='long', cuff='#2f5885'), pants='#2f5885', boots='#3f6b3a',
                    hair=dict(style='court', col='#6a5a48', barbe=True, barbe_col='#6a5a48'), extras=['casquette', 'ceinture'], hat_col='#b8352a',
                    poses=['debout', 'marche', 'tuyau', 'porte_caisse', 'tablette'], ctx={'porte_caisse': dict(contenu='oeufs', caisse_col='#d8d2bd'), 'tablette': dict(support='presse_papiers')}),
    'vendangeuse': dict(label='Vendangeuse', body=dict(sex='f', k=0.955, w=0.95, bust=0.35, head=1.08), skin='#e2b690', top=dict(col='#c9c2a6', sleeve='short'), pants='#51627a', boots='#3a4a2a',
                        hair=dict(style='queue', col='#7a4a2a'), extras=['paille'], hat_band='#a23a3a',
                        poses=['debout', 'marche', 'travail_penche', 'porte_caisse'], ctx={'travail_penche': dict(outil='cueillette'), 'porte_caisse': dict(contenu='raisin', caisse_col='#5a6a3a')}),
    'conducteur_camion': dict(label='Conducteur de camion', body=dict(sex='m', k=1.03, w=1.22, belly=0.5, head=1.08), skin='#c99a78', top=dict(col='#2d4a6b', sleeve='short'), pants='#3a3b40', shoes='#2a2420',
                              hair=dict(style='court', col='#2a2420', moustache=True), extras=['bob', 'ceinture'], hat_col='#cf7a1f',
                              poses=['debout', 'marche', 'assis', 'tablette', 'porte_caisse'], ctx={'assis': dict(volant=True), 'tablette': dict(support='presse_papiers'), 'porte_caisse': dict(carton=True)}),
    'ouvrier_usine': dict(label='Ouvrier d\'usine (casque, gilet)', body=dict(sex='m', k=1.0, w=1.12, belly=0.10, head=1.08), skin='#8a5a3c', top=dict(col='#6a727c', sleeve='long', cuff='#5a626c'), pants='#324a6e', shoes='#3a3a3a', gloves='#d8c8a0',
                          hair=dict(style='ras', col='#1a1410'), extras=['vest_hv', 'casque'], hat_col='#e8c21a', vest_col='#e8641a',
                          poses=['debout', 'marche', 'machine', 'porte_caisse', 'tablette'], ctx={'porte_caisse': dict(carton=True), 'tablette': dict(support='tablette')}),
    'ouvriere_usine': dict(label='Ouvrière d\'usine (casque, gilet)', body=dict(sex='f', k=0.945, w=0.92, bust=0.3, head=1.08), skin='#e8bd98', top=dict(col='#7e8b99', sleeve='long', cuff='#6c7a88'), pants='#3f4a5e', shoes='#3a3a3a', gloves='#c9d4de',
                           hair=dict(style='queue', col='#4a2e1a'), extras=['vest_hv', 'casque'], hat_col='#2f7fd0', vest_col='#e8641a',
                           poses=['debout', 'marche', 'machine', 'porte_caisse'], ctx={'porte_caisse': dict(carton=True)}),
    'technicienne': dict(label='Technicienne en blouse', body=dict(sex='f', k=0.96, w=0.9, bust=0.3, head=1.08), skin='#f0cfb0', top=dict(col='#d8e2ec', sleeve='long', cuff='#eceae3', scol='#b9c4d1'), pants='#4a5260', shoes='#e8e8e8',
                         hair=dict(style='chignon', col='#2a1a10'), extras=['blouse'], coat_col='#eceae3',
                         poses=['debout', 'marche', 'tablette', 'machine'], ctx={'tablette': dict(support='tablette')}),
    'caissier': dict(label='Caissier', body=dict(sex='m', k=0.965, w=1.04, belly=0.08, head=1.08), skin='#7a4a30', top=dict(col='#b8342f', sleeve='short'), pants='#2d3038', shoes='#1d1d1d',
                     hair=dict(style='ras', col='#14100c'), extras=['badge', 'casquette'], badge_col='#2a5fb0', hat_col='#b8342f',
                     poses=['assis', 'debout', 'marche'], ctx={'assis': dict(mains='poste', chaise_col='#8a2f2a')}),
    'cadre_costume': dict(label='Cadre en costume', body=dict(sex='m', k=1.075, w=0.95, head=1.04), skin='#f0cfb0', top=dict(col='#eef0f2', sleeve='long', cuff='#eef0f2', scol='#2a3446'), pants='#2a3446', shoes='#1a1a1a',
                          hair=dict(style='court', col='#7a5a30'), extras=['blazer'], jacket_col='#1f3a5f', tie_col='#8a1f2b',
                          poses=['debout', 'marche', 'tablette', 'assis'], ctx={'tablette': dict(support='tablette'), 'debout': dict(sac='main', sac_col='#2a2018'), 'marche': dict(sac='main', sac_col='#2a2018')}),
    'cadre_femme': dict(label='Cadre en tailleur', body=dict(sex='f', k=0.97, w=0.9, bust=0.3, head=1.08), skin='#d8a276', top=dict(col='#f2f0ea', sleeve='long', cuff='#f2f0ea', scol='#4a4f5a'), pants='#4a4f5a', shoes='#1a1a1a',
                        hair=dict(style='long', col='#5a2a18'), extras=['blazer'], jacket_col='#b8a58a', tie_col='#f2efe6',
                        poses=['debout', 'marche', 'tablette', 'assis'], ctx={'tablette': dict(support='tablette')}),
    'cuisinier': dict(label='Cuisinier', body=dict(sex='m', k=0.975, w=1.16, belly=0.38, head=1.08), skin='#e4b48a', top=dict(col='#f2f0ea', sleeve='long', cuff='#f2f0ea'), pants='#3a3f4a', shoes='#1d1d1d',
                      hair=dict(style='court', col='#3a2a1c', moustache=True), extras=['tablier', 'toque'],
                      poses=['debout', 'marche', 'machine', 'porte_caisse'], ctx={'machine': dict(machine='poele'), 'porte_caisse': dict(contenu='tomate', caisse_col='#d8d2bd')}),
    'vendeuse': dict(label='Vendeuse', body=dict(sex='f', k=0.97, w=1.0, bust=0.4, head=1.08), skin='#d8a276', top=dict(col='#2f7a55', sleeve='short'), pants='#3b4252', shoes='#2a2420',
                     hair=dict(style='long', col='#1c1410'), extras=['badge'], badge_col='#f0f0ec',
                     poses=['debout', 'marche', 'porte_caisse', 'tablette'], ctx={'porte_caisse': dict(carton=True), 'tablette': dict(support='tablette')}),
    'client': dict(label='Client', body=dict(sex='m', k=1.02, w=1.12, belly=0.18, head=1.08), skin='#f1c9a5', top=dict(col='#8a8f98', sleeve='long', cuff='#7a7f88'), pants='#46608a', shoes='#d8d8d8',
                   hair=dict(style='court', col='#8a3b2b', barbe=True, barbe_col='#8a3b2b'), extras=[],
                   poses=['debout', 'marche'], ctx={'marche': dict(sac='courses', sac_col='#d9b46a'), 'debout': dict(sac='courses', sac_col='#d9b46a')}),
    'cliente': dict(label='Cliente en manteau', body=dict(sex='f', k=0.95, w=0.95, bust=0.35, head=1.08), skin='#c48660', top=dict(col='#b0b4bb', sleeve='long', cuff='#b0b4bb', scol='#9b6a54'), pants='#2d3038', shoes='#3a2a20',
                    hair=dict(style='boucles', col='#1a1410'), extras=['manteau', 'echarpe'], coat_col='#9b6a54', scarf_col='#c9a14a',
                    poses=['debout', 'marche'], ctx={'marche': dict(sac='main', sac_col='#7a3b2a'), 'debout': dict(sac='main', sac_col='#7a3b2a')}),
    'enfant': dict(label='Enfant', body=dict(sex='m', k=0.69, w=0.85, head=1.34, leg=0.92, torso=0.95, arm=0.95, hip=0.9, shoulder=0.9), skin='#f1c9a5', top=dict(col='#e0a82e', sleeve='long', cuff='#e0a82e'), pants='#3a5a8a', shoes='#c0392b', shorts=True,
                   hair=dict(style='court', col='#7a4a24'), extras=['sac_dos'], bag_col='#2f7a55',
                   poses=['debout', 'marche', 'course'], ctx={}),
}
for _k, _v in PERSOS.items(): _v['id'] = _k


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
#  Rendu : aperçus, atlas, index
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def render_set(st, actor, pose, dirs, frames, tmp, shadow=True, samples=24, ssamples=12):
    """Rend toutes les frames x directions ; renvoie {(frame, dir): (chemin_couleur, chemin_ombre)}."""
    out = {}
    os.makedirs(tmp, exist_ok=True)
    for fi in frames:
        show_pose(actor, pose, fi)
        for d in dirs:
            st.set_dir(d); pc = os.path.join(tmp, '%s_%s_%d_%s.png' % (actor.spec['id'], pose, fi, d)); ps = pc.replace('.png', '_o.png')
            st.render(pc, False, samples)
            if shadow: st.render(ps, True, ssamples)
            out[(fi, d)] = (pc, ps if shadow else None)
    return out


def ombre_douce(path, size, force=0.62):
    """Ombre rendue à demi-résolution -> taille de la cellule, adoucie, noire à alpha = force x ombre."""
    from PIL import Image, ImageFilter
    im = Image.open(path).convert('RGBA'); a_ = im.getchannel('A').resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    a_ = a_.point(lambda v: int(v * force)); out = Image.new('RGBA', size, (14, 16, 24, 0)); out.putalpha(a_); return out


def pil_over(bg, fg, pos=(0, 0)):
    from PIL import Image
    im = Image.open(fg).convert('RGBA') if isinstance(fg, str) else fg; bg.alpha_composite(im, pos)


def apercu(perso, pose, frames=None, dirs=DIRS, samples=14, ech=6, out=None, fond=(196, 200, 190), shadow=True):
    from PIL import Image
    st = Studio(ech=ech, samples=samples); a = Actor(PERSOS[perso]); st.actor = a
    nfr = POSES[pose][0]; frames = list(range(nfr)) if frames is None else frames
    tmp = '/tmp/claude-0/s/008671911035/scratchpad/h/prev3'
    res = render_set(st, a, pose, dirs, frames, tmp, shadow=shadow, samples=samples, ssamples=8)
    W, H = st.W, st.H; sheet = Image.new('RGBA', (W * len(frames), H * len(dirs)), fond + (255,))
    for fi_, fi in enumerate(frames):
        for di, d in enumerate(dirs):
            pc, ps = res[(fi, d)]
            if ps: pil_over(sheet, ombre_douce(ps, (W, H)), (fi_ * W, di * H))
            pil_over(sheet, pc, (fi_ * W, di * H))
    out = out or os.path.join(tmp, '%s_%s.png' % (perso, pose)); sheet.convert('RGB').save(out); return out


def reduire_demi(im):
    return im.convert('RGBa').resize((im.width // 2, im.height // 2), __import__('PIL.Image', fromlist=['Image']).LANCZOS).convert('RGBA')


def livrer(perso_ids, poses_sel=None, sortie=SORTIE, samples=24, ssamples=8, reprendre=True, tmp='/tmp/claude-0/s/008671911035/scratchpad/h/liv3'):
    from PIL import Image
    os.makedirs(sortie, exist_ok=True); st = Studio(ech=ECH, samples=samples); W, Hh = st.W, st.H
    idx_path = os.path.join(sortie, 'index.json')
    index = json.load(open(idx_path)) if (reprendre and os.path.exists(idx_path)) else None
    if not index:
        index = dict(version=3, genere_par='tools/factory_ai/blender_humains_v3.py', camera=dict(type='orthographique', rotation_deg=[60, 0, 45], elevation_deg=30, pente_dalle=0.5, source='tools/factory_ai/blender_iso_gabarit.py'),
                     echelle=dict(ppc_2x=PPC_BASE * ECH, px_par_m_sol_2x=round(st.ppm, 3), px_par_m_vertical_2x=round(st.ppm_v, 3), px_par_m_sol_1x=round(st.ppm / 2, 3), px_par_m_vertical_1x=round(st.ppm_v / 2, 3),
                                  humain_175_px_2x=round(1.75 * st.ppm_v, 1), humain_175_px_1x=round(1.75 * st.ppm_v / 2, 1), note='@2x = 6 x 132 px par case ; @1x = 3 x 132 ; en jeu a la carte : 1 px jeu = 6 px @2x, 1,75 m = 14,2 px jeu'),
                     cellule_2x=[W, Hh], cellule_1x=[W // 2, Hh // 2], ancrage_pieds_2x=[st.ax, st.ay], ancrage_pieds_1x=[st.ax / 2, st.ay / 2], directions=DIRS,
                     disposition='une image par (personnage, pose) : colonnes = frames, lignes = directions dans l ordre de `directions` ; fichier _ombre = calque d ombre separe (noir, alpha)', personnages={}, entrees=[])
    for pid in perso_ids:
        spec = PERSOS[pid]; a = Actor(spec); st.actor = a; b = a.body
        index['personnages'][pid] = dict(label=spec['label'], sexe=b.sex, taille_m=round(b.top * b.k, 3), corpulence=round(b.w, 2), poses=spec['poses'])
        for pose in spec['poses']:
            if poses_sel and pose not in poses_sel: continue
            nfr = POSES[pose][0]; base = '%s_%s' % (pid, pose); f2 = os.path.join(sortie, base + '@2x.png')
            if reprendre and os.path.exists(f2) and any(e['perso'] == pid and e['pose'] == pose for e in index['entrees']): print('deja fait', base); continue
            t0 = time.time(); res = render_set(st, a, pose, DIRS, list(range(nfr)), tmp, shadow=True, samples=samples, ssamples=ssamples)
            col = Image.new('RGBA', (W * nfr, Hh * 8), (0, 0, 0, 0)); omb = Image.new('RGBA', (W * nfr, Hh * 8), (0, 0, 0, 0)); bbs = {}
            for fi in range(nfr):
                for di, d in enumerate(DIRS):
                    pc, ps = res[(fi, d)]; im = Image.open(pc).convert('RGBA'); col.paste(im, (fi * W, di * Hh)); omb.paste(ombre_douce(ps, (W, Hh)), (fi * W, di * Hh))
                    bb = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); bbs['%d_%s' % (fi, d)] = list(bb) if bb else None
                    os.remove(pc); os.remove(ps)
            col.save(f2); omb.save(os.path.join(sortie, base + '_ombre@2x.png'))
            reduire_demi(col).save(os.path.join(sortie, base + '@1x.png')); reduire_demi(omb).save(os.path.join(sortie, base + '_ombre@1x.png'))
            index['entrees'] = [e for e in index['entrees'] if not (e['perso'] == pid and e['pose'] == pose)]
            index['entrees'].append(dict(perso=pid, pose=pose, frames=nfr, fps={'marche': 8, 'course': 10, 'porte_caisse': 7, 'brouette': 6, 'travail_penche': 4, 'tuyau': 4, 'tablette': 2, 'machine': 5, 'assis': 3, 'debout': 2}.get(pose, 4),
                                         boucle=True, fichier_2x=base + '@2x.png', fichier_1x=base + '@1x.png', ombre_2x=base + '_ombre@2x.png', ombre_1x=base + '_ombre@1x.png', cellule_2x=[W, Hh], ancrage_pieds_2x=[st.ax, st.ay],
                                         ancrage_note='origine du personnage = point du sol sous le bassin (assis : sous le siege), identique dans les 8 directions', taille_m=round(b.top * b.k, 3), bbox_alpha_2x=bbs))
            json.dump(index, open(idx_path, 'w'), ensure_ascii=False, indent=1)
            print('livre', base, '%.0fs' % (time.time() - t0), flush=True)
        a.destroy()
    json.dump(index, open(idx_path, 'w'), ensure_ascii=False, indent=1)


def verifier(sortie=SORTIE):
    """Contrôles chiffrés sur les atlas livrés : caméra, échelle, pieds au sol, découpes, cohérence entre directions. Code de sortie 1 si un contrôle échoue."""
    from PIL import Image
    ko = 0; idx = json.load(open(os.path.join(sortie, 'index.json'))); E = idx['echelle']
    ok, m = GAB.verifier_sans_blender((1, 1), PPC_BASE * ECH)
    print('caméra (gabarit, 1x1 case, ppc %d) :' % (PPC_BASE * ECH), 'OK' if ok else 'ECHEC', 'pente %.4f' % m['pente_gauche_bas'], 'm vertical %.3f px (attendu %.3f)' % (m['px_par_m_vertical'], m['attendu_px_par_m_vertical'])); ko += (not ok)
    print('humain 1,75 m = %.1f px @2x / %.1f px @1x (vertical) ; au sol %.2f px/m @2x' % (E['humain_175_px_2x'], E['humain_175_px_1x'], E['px_par_m_sol_2x']))
    W, Hh = idx['cellule_2x']; ay = idx['ancrage_pieds_2x'][1]; ax = idx['ancrage_pieds_2x'][0]; ppm_v = E['px_par_m_vertical_2x']
    n = 0; coupes = []; pieds_ko = []; haut_ko = []; sauts = []
    for e in idx['entrees']:
        bb = e['bbox_alpha_2x']
        for k, v in bb.items():
            n += 1
            if v is None: pieds_ko.append((e['perso'], e['pose'], k, 'vide')); continue
            x0, y0, x1, y1 = v; fi, d = k.split('_', 1)
            if x0 <= 0 or y0 <= 0 or x1 >= W or y1 >= Hh: coupes.append((e['perso'], e['pose'], k, v))
            if e['pose'] not in ('brouette', 'travail_penche', 'tuyau', 'assis') and not (ay - 6 <= y1 <= ay + 26): pieds_ko.append((e['perso'], e['pose'], k, y1 - ay))
            if e['pose'] in ('debout', 'marche') and d in ('N', 'S'):
                ratio = (y1 - y0) / (e['taille_m'] * ppm_v)
                if not (0.93 <= ratio <= 1.26): haut_ko.append((e['perso'], e['pose'], k, round(ratio, 3)))
        for fi in range(e['frames']):                       # cohérence entre directions voisines : hauteur de silhouette
            hs = [(bb['%d_%s' % (fi, d)][3] - bb['%d_%s' % (fi, d)][1]) for d in DIRS if bb.get('%d_%s' % (fi, d))]
            if hs and e['pose'] not in ('brouette', 'travail_penche', 'tuyau', 'assis') and (max(hs) - min(hs)) > 0.22 * max(hs): sauts.append((e['perso'], e['pose'], fi, max(hs) - min(hs)))
    print('cellules contrôlées : %d ; découpées au bord : %d ; pieds hors de [ancre-6, ancre+26] : %d ; stature hors [0,93 ; 1,26] x taille (la boîte englobante contient chapeau et pieds en perspective ; les poses avec accessoire au sol, brouette, houe, tuyau, assis (pieds cachés par le corps vu de dos), sont exclues des contrôles pieds et sauts) : %d ; écarts de hauteur entre directions > 22 %% : %d' % (n, len(coupes), len(pieds_ko), len(haut_ko), len(sauts)))
    for lst, nom in ((coupes, 'découpées'), (pieds_ko, 'pieds'), (haut_ko, 'stature'), (sauts, 'sauts')):
        for q in lst[:8]: print('  ', nom, q)
    ko += bool(coupes) + bool(pieds_ko) + bool(haut_ko)
    return 1 if ko else 0


def planches(sortie=SORTIE, apercus=APERCUS):
    """Planches de contrôle à 100 % (@2x pixel pour pixel) : une par personnage (poses x 8 directions, frame 0), une globale @1x sur sol de jeu, et la marche en 4 frames."""
    from PIL import Image, ImageDraw
    os.makedirs(apercus, exist_ok=True); idx = json.load(open(os.path.join(sortie, 'index.json'))); W, Hh = idx['cellule_2x']; fond = (201, 207, 190)
    par = {}
    for e in idx['entrees']: par.setdefault(e['perso'], []).append(e)
    for pid, es in par.items():
        es = sorted(es, key=lambda e: list(PERSOS[pid]['poses']).index(e['pose']) if e['pose'] in PERSOS[pid]['poses'] else 99)
        sheet = Image.new('RGBA', (W * 8, Hh * len(es)), fond + (255,)); dr = ImageDraw.Draw(sheet)
        for ri, e in enumerate(es):
            col = Image.open(os.path.join(sortie, e['fichier_2x'])).convert('RGBA'); om = Image.open(os.path.join(sortie, e['ombre_2x'])).convert('RGBA')
            for di in range(8):
                cell = Image.new('RGBA', (W, Hh), fond + (255,)); cell.alpha_composite(om.crop((0, di * Hh, W, (di + 1) * Hh))); cell.alpha_composite(col.crop((0, di * Hh, W, (di + 1) * Hh))); sheet.paste(cell, (di * W, ri * Hh))
                dr.text((di * W + 4, ri * Hh + 3), '%s %s %s' % (pid, e['pose'], DIRS[di]), fill=(30, 30, 30, 255))
        sheet.convert('RGB').save(os.path.join(apercus, 'planche_%s.png' % pid))
    # planche globale : tous les personnages debout (ou marche), 8 directions, @1x sur le sol du jeu
    e1 = []
    for pid, es in par.items():
        e = [q for q in es if q['pose'] == 'debout'] or es[:1]; e1.append(e[0])
    w1, h1 = W // 2, Hh // 2; sheet = Image.new('RGBA', (w1 * 8, h1 * len(e1)), fond + (255,))
    for ri, e in enumerate(e1):
        col = Image.open(os.path.join(sortie, e['fichier_1x'])).convert('RGBA'); om = Image.open(os.path.join(sortie, e['ombre_1x'])).convert('RGBA')
        for di in range(8):
            sheet.alpha_composite(om.crop((0, di * h1, w1, (di + 1) * h1)), (di * w1, ri * h1)); sheet.alpha_composite(col.crop((0, di * h1, w1, (di + 1) * h1)), (di * w1, ri * h1))
    sheet.convert('RGB').save(os.path.join(apercus, 'planche_globale_1x.png'))
    # cycles de marche : 4 frames x 4 directions (S, SE, E, NE ; les autres sont des symétries d'angle, rendues aussi) par personnage, @1x
    wk = [q for pid, es in par.items() for q in es if q['pose'] == 'marche']
    sheet = Image.new('RGBA', (w1 * 16, h1 * len(wk)), fond + (255,))
    for ri, e in enumerate(wk):
        col = Image.open(os.path.join(sortie, e['fichier_1x'])).convert('RGBA'); om = Image.open(os.path.join(sortie, e['ombre_1x'])).convert('RGBA')
        for q, d in enumerate(('S', 'SE', 'E', 'NE')):
            di = DIRS.index(d)
            for fi in range(4):
                box_ = (fi * w1, di * h1, (fi + 1) * w1, (di + 1) * h1); pos = ((q * 4 + fi) * w1, ri * h1); sheet.alpha_composite(om.crop(box_), pos); sheet.alpha_composite(col.crop(box_), pos)
    sheet.convert('RGB').save(os.path.join(apercus, 'planche_marche_1x.png'))
    print('planches ->', apercus)


def optimiser(sortie=SORTIE):
    """Recompression sans perte visible : ombres en niveaux de gris + alpha quantifié (pas de 4), couleurs PNG optimisées."""
    from PIL import Image
    tot0 = tot1 = 0
    for f in sorted(os.listdir(sortie)):
        if not f.endswith('.png'): continue
        pth = os.path.join(sortie, f); tot0 += os.path.getsize(pth); im = Image.open(pth)
        if '_ombre' in f:
            a_ = im.convert('RGBA').getchannel('A').point(lambda v: min(255, (v + 2) // 4 * 4)); Image.merge('LA', (Image.new('L', im.size, 16), a_)).save(pth, optimize=True)
        else:
            im.convert('RGBA').save(pth, optimize=True)
        tot1 += os.path.getsize(pth)
    print('PNG : %.1f Mo -> %.1f Mo' % (tot0 / 1e6, tot1 / 1e6))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--apercu', nargs=2, metavar=('PERSO', 'POSE')); ap.add_argument('--livrer', action='store_true'); ap.add_argument('--verifier', action='store_true')
    ap.add_argument('--perso'); ap.add_argument('--pose'); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--ssamples', type=int, default=8); ap.add_argument('--dirs'); ap.add_argument('--ech', type=int, default=6)
    ap.add_argument('--sortie', default=SORTIE); ap.add_argument('--frames'); ap.add_argument('--refaire', action='store_true'); ap.add_argument('--planches', action='store_true'); ap.add_argument('--optimiser', action='store_true')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    a = ap.parse_args(argv)
    if a.verifier:
        sys.exit(verifier(a.sortie))
    if a.planches:
        planches(a.sortie); return
    if a.optimiser:
        optimiser(a.sortie); return
    if a.livrer:
        livrer([a.perso] if a.perso else list(PERSOS), [a.pose] if a.pose else None, a.sortie, samples=a.samples, ssamples=a.ssamples, reprendre=not a.refaire)
        return
    if a.apercu:
        dirs = a.dirs.split(',') if a.dirs else DIRS
        print(apercu(a.apercu[0], a.apercu[1], frames=[int(x) for x in a.frames.split(',')] if a.frames else None, dirs=dirs, samples=a.samples, ech=a.ech))


if __name__ == '__main__':
    main()
