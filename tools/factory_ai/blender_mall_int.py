#!/usr/bin/env python3
"""Intérieur du « Mall central » (Wall Street Empire) : vue en coupe isométrique rendue avec Blender (bpy), à la projection EXACTE du panneau du jeu.

Usage (Blender 5.x, module bpy, aucun fichier externe) :
    nice -n 10 python3 tools/factory_ai/blender_mall_int.py --sortie <dossier> [--rs 2] [--spp 48] [--variante pleine|fermee|vide|toutes] [--rapide]

Contrat avec le panneau (game.template.html, bloc « Intérieur du Mall » : MH, MH_SC, mhP, MH_SLOTS, MH_ZW) :
  - image de 1240 × 800 (× --rs : 2 = 2480 × 1600, le jeu dessine déjà son fond à l'échelle rs) ;
  - projection du jeu : x_écran = 444 + (x − y)·36, y_écran = 376 + (x + y)·18 − z   (x, y en cases du hall 22 × 12, z en pixels) ;
    c'est une caméra ORTHOGRAPHIQUE à 30° d'élévation, 45° d'azimut (pente de dalle 0,500) ; 1 case du hall = E = 1,3 m (le hall fait 28,6 × 15,6 m,
    un étage 5,19 m : l'escalator monte de 5,2 m sur 8,2 m, pente 32°, c'est un vrai escalator), 1 m vertical = 33,92 px, un humain de 1,75 m = 59 px ;
  - les 16 cellules (MH_SLOTS) gardent exactement leur position : bande d'enseigne z ∈ [z1−30, z1−6], vitrine z ∈ [z0, z1−34] (code de mhCellDraw) ;
  - enseignes SANS texte (neutres, allumées) : le jeu y écrit le nom du rival / LIBRE / ta boutique et les teinte ;
  - variante « fermee » : mêmes rendus mais toutes les vitrines sous rideau métallique baissé (le jeu l'utilise pour les cellules LIBRES) ;
  - variante « vide » : décor sans foule (fond propre pour d'éventuels sprites animés).
Sorties : mall_int_v2.png (pleine), mall_int_v2_fermee.png, mall_int_v2_vide.png, mall_int_v2_ancres.json (quadrilatères des cellules/enseignes en pixels de l'image 1240 × 800).
Aucune marque réelle, aucun texte lisible : formes, pictogrammes, couleurs.
"""
import bpy, bmesh, math, random, os, sys, json, argparse, time
from mathutils import Vector, Matrix

# ------------------------------------------------------------------ constantes du panneau (game.template.html)
E = 1.3                                   # mètres par case du hall
GW, GH = 22, 12                           # hall en cases
OX, OY, TW = 444, 376, 72                 # MH_SC
W0, H0 = 1240, 800                        # MH.W0, MH.H0
PPM = (TW / 2) / (math.sqrt(0.5) * E)     # pixels par mètre au sol (horizontal projeté) = 39,16
V = math.sqrt(3) / 2 * PPM                # pixels par mètre vertical = 33,92
D = 1.3                                   # profondeur de la galerie (MH.D)
Z1P, Z2P, ZTP = 176, 292, 352             # MH.Z1, Z2, ZT en pixels


def zm(px):
    return px / V


Z1, Z2, ZT = zm(Z1P), zm(Z2P), zm(ZTP)
# bandes de façade (mêmes nombres que MH_ZW / mhCellDraw)
Z_L0 = dict(z0=0.0, z1=zm(116), sg0=zm(86), sg1=zm(110), wz=zm(82))
Z_L1 = dict(z0=zm(186), z1=zm(292), sg0=zm(262), sg1=zm(286), wz=zm(258))
ESX, ESY = 7.6, [(9.25, 10.05), (10.35, 11.15)]


def slots():
    o = []
    def add(wall, lvl, a0, ws):
        a = a0
        for w in ws:
            o.append(dict(wall=wall, lvl=lvl, a0=a, a1=a + w)); a += w + 0.22
    add('R', 0, 2.9, [2.8, 2.2, 3.0, 2.4, 2.6, 2.2, 2.4]); add('L', 0, 2.9, [3.0])
    add('R', 1, 2.9, [2.6, 3.4, 2.4, 3.0, 2.8, 3.2]); add('L', 1, 2.9, [2.8, 2.9])
    return o


SLOTS = slots()
# deux vitrines de décor supplémentaires (hors cellules du jeu : ni « + » ni info-bulle) : pressing au pied du mur de gauche, opticien à la galerie du mur de droite
EXTRAS = [dict(wall='L', lvl=0, a0=0.35, a1=2.65, picto='cintre'), dict(wall='R', lvl=1, a0=0.35, a1=2.6, picto='lunettes')]
TOUS = SLOTS + EXTRAS


def hw(x, y, z=0.0):
    """case du hall (x, y) + hauteur en mètres -> monde Blender (X, Y, Z) ; (u, v) du jeu = (X, -Y)."""
    return Vector((x * E, -y * E, z))


def proj(x, y, z_px=0.0):
    """projection du jeu (isoP de MH_SC), pixels de l'image 1240 × 800."""
    return (OX + (x - y) * TW / 2, OY + (x + y) * TW / 4 - z_px)


def lin(c):
    """#rrggbb ou (r,g,b) sRGB 0-1 -> linéaire."""
    if isinstance(c, str):
        c = c.lstrip('#'); c = tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ------------------------------------------------------------------ constructeur de maillage (couleurs/matière par face, repères locaux)
class MB:
    """Maillage assemblé en Python : sommets + faces ; chaque face porte une couleur (linéaire) et (rugosité, métal, émission/10)."""
    def __init__(self, name):
        self.name = name; self.v = []; self.f = []; self.c = []; self.m = []; self.T = Matrix.Identity(4); self.st = []; self.flip = False

    def push(self, T):
        self.st.append((self.T, self.flip)); self.T = self.T @ T; self.flip = self.T.determinant() < 0

    def pop(self):
        self.T, self.flip = self.st.pop()

    def poly(self, pts, col, mre=(0.6, 0.0, 0.0)):
        if self.flip: pts = pts[::-1]
        i0 = len(self.v)
        for p in pts: self.v.append(tuple(self.T @ Vector(p)))
        self.f.append(tuple(range(i0, i0 + len(pts)))); self.c.append(col); self.m.append(mre)

    def box(self, x0, y0, z0, x1, y1, z1, col, mre=(0.6, 0.0, 0.0), skip=(), cols=None):
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        fs = {'-z': (a, d, c, b), '+z': (e, f, g, h), '-y': (a, b, f, e), '+y': (d, h, g, c), '-x': (a, e, h, d), '+x': (b, c, g, f)}
        for k, q in fs.items():
            if k in skip: continue
            cc = cols[k] if cols and k in cols else col
            self.poly(list(q), cc, mre)

    def cyl(self, cx, cy, z0, z1, r, col, mre=(0.6, 0.0, 0.0), n=20, r1=None, caps=True, rot=0.0):
        r1 = r if r1 is None else r1
        ring0 = [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n), z0) for i in range(n)]
        ring1 = [(cx + r1 * math.cos(rot + 2 * math.pi * i / n), cy + r1 * math.sin(rot + 2 * math.pi * i / n), z1) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            self.poly([ring0[i], ring0[j], ring1[j], ring1[i]], col, mre)
        if caps:
            if r > 0: self.poly(ring0[::-1], col, mre)
            if r1 > 0: self.poly(ring1, col, mre)

    def loft(self, rings, col, mre=(0.6, 0.0, 0.0), closed_ends=True, cols=None):
        n = len(rings[0])
        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                cc = cols[k] if cols else col
                self.poly([rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]], cc, mre)
        if closed_ends:
            self.poly(rings[0][::-1], cols[0] if cols else col, mre); self.poly(rings[-1], cols[-1] if cols else col, mre)

    def ellipsoid(self, c, rx, ry, rz, col, mre=(0.6, 0.0, 0.0), n=12, m=7, rotz=0.0, jit=0.0, rnd=None, cols=None):
        """ellipsoïde ; jit = bruit radial (feuillage), cols = couleurs par bande (dégradé haut/bas)."""
        rings = []
        for k in range(1, m):
            th = math.pi * k / m; z = math.cos(th) * rz; rr = math.sin(th)
            ring = []
            for i in range(n):
                ph = 2 * math.pi * i / n + rotz; f = 1.0 + (jit * (rnd.random() - 0.5) if jit and rnd else 0.0)
                ring.append((c[0] + rx * rr * f * math.cos(ph), c[1] + ry * rr * f * math.sin(ph), c[2] + z * (f if jit else 1.0)))
            rings.append(ring)
        self.loft(rings, col, mre, closed_ends=True, cols=cols)

    def capsule(self, p0, p1, r0, r1, col, mre=(0.7, 0.0, 0.0), n=8):
        """membre effilé (cylindre à bouts arrondis) entre p0 et p1."""
        a = Vector(p0); b = Vector(p1); ax = b - a; L = ax.length
        if L < 1e-6: return
        ax /= L
        t = Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 1, 0))
        u = ax.cross(t).normalized(); w = ax.cross(u).normalized()
        stations = [(a - ax * r0 * 0.95, r0 * 0.30), (a - ax * r0 * 0.55, r0 * 0.85), (a, r0), (b, r1), (b + ax * r1 * 0.55, r1 * 0.85), (b + ax * r1 * 0.95, r1 * 0.30)]
        rings = [[tuple(ctr + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r) for i in range(n)] for ctr, r in stations]
        self.loft(rings, col, mre, closed_ends=True)

    def build(self, mat, smooth=False, collection=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ma = me.color_attributes.new('MRE', 'FLOAT_COLOR', 'CORNER')
        cf, mf = [], []
        for poly, c, m in zip(self.f, self.c, self.m):
            for _ in poly:
                cf.extend((c[0], c[1], c[2], 1.0)); mf.extend((m[0], m[1], m[2], 1.0))
        ca.data.foreach_set('color', cf); ma.data.foreach_set('color', mf)
        if smooth:
            for p in me.polygons: p.use_smooth = True
        me.materials.append(mat)
        ob = bpy.data.objects.new(self.name, me)
        (collection or bpy.context.scene.collection).objects.link(ob)
        return ob


# ------------------------------------------------------------------ matériaux
_mats = {}


def mat_principale():
    if 'main' in _mats: return _mats['main']
    m = bpy.data.materials.new('mall_main'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    a1 = nt.nodes.new('ShaderNodeAttribute'); a1.attribute_name = 'Col'; a1.attribute_type = 'GEOMETRY'
    a2 = nt.nodes.new('ShaderNodeAttribute'); a2.attribute_name = 'MRE'; a2.attribute_type = 'GEOMETRY'
    sp = nt.nodes.new('ShaderNodeSeparateColor')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 10.0
    nt.links.new(a1.outputs['Color'], bs.inputs['Base Color']); nt.links.new(a1.outputs['Color'], bs.inputs['Emission Color'])
    nt.links.new(a2.outputs['Color'], sp.inputs['Color'])
    nt.links.new(sp.outputs['Red'], bs.inputs['Roughness']); nt.links.new(sp.outputs['Green'], bs.inputs['Metallic'])
    nt.links.new(sp.outputs['Blue'], mul.inputs[0]); nt.links.new(mul.outputs['Value'], bs.inputs['Emission Strength'])
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    _mats['main'] = m
    return m


def mat_verre(nom='verre', tint=(0.86, 0.95, 1.0), ior=1.5, rough=0.03, opacity=0.0):
    """verre mince : mélange transparent / reflet par Fresnel (les rayons d'ombre le traversent, pas de caustiques)."""
    if nom in _mats: return _mats[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough; gl.inputs['Color'].default_value = (1, 1, 1, 1)
    fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = ior
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs['Fac'], mx.inputs['Fac']); nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(gl.outputs['BSDF'], mx.inputs[2])
    if opacity > 0:
        df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (*tint, 1); m2 = nt.nodes.new('ShaderNodeMixShader'); m2.inputs['Fac'].default_value = opacity
        nt.links.new(mx.outputs['Shader'], m2.inputs[1]); nt.links.new(df.outputs['BSDF'], m2.inputs[2]); nt.links.new(m2.outputs['Shader'], out.inputs['Surface'])
    else:
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    _mats[nom] = m
    return m


def mat_sol():
    """grand carrelage poli (dalles de 1,04 m, joints fins, légères variations de ton, vernis très brillant)."""
    if 'sol' in _mats: return _mats['sol']
    m = bpy.data.materials.new('sol_poli'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 1.04, 1 / 1.04, 1)
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0
    br.inputs['Color1'].default_value = (*lin('#efe8d9'), 1); br.inputs['Color2'].default_value = (*lin('#e1d7c3'), 1); br.inputs['Mortar'].default_value = (*lin('#b3a68c'), 1)
    br.inputs['Mortar Size'].default_value = 0.008; br.inputs['Mortar Smooth'].default_value = 0.15; br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 5.0
    cr = nt.nodes.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.blend_type = 'MULTIPLY'; cr.inputs['Factor'].default_value = 0.12
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], br.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(br.outputs['Color'], cr.inputs[6]); nt.links.new(nz.outputs['Color'], cr.inputs[7])
    nt.links.new(cr.outputs[2], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.09
    if 'Coat Weight' in bs.inputs: bs.inputs['Coat Weight'].default_value = 0.4
    if 'Coat Roughness' in bs.inputs: bs.inputs['Coat Roughness'].default_value = 0.02
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    _mats['sol'] = m
    return m


def mat_mur():
    """parement de pierre calcaire : panneaux de 1,3 × 0,65 m à joints fins, ton légèrement variable, grain ; (X − Y, Z) projette les deux murs."""
    if 'mur' in _mats: return _mats['mur']
    m = bpy.data.materials.new('mur_pierre'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    a1 = nt.nodes.new('ShaderNodeAttribute'); a1.attribute_name = 'Col'; a1.attribute_type = 'GEOMETRY'
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cb = nt.nodes.new('ShaderNodeCombineXYZ')
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(tc.outputs['Object'], sp.inputs['Vector']); nt.links.new(sp.outputs['X'], sub.inputs[0]); nt.links.new(sp.outputs['Y'], sub.inputs[1])
    nt.links.new(sub.outputs['Value'], cb.inputs['X']); nt.links.new(sp.outputs['Z'], cb.inputs['Y'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.5; br.offset_frequency = 2; br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.3; br.inputs['Row Height'].default_value = 0.65; br.inputs['Mortar Size'].default_value = 0.006; br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Color1'].default_value = (1.0, 1.0, 1.0, 1); br.inputs['Color2'].default_value = (0.93, 0.93, 0.92, 1); br.inputs['Mortar'].default_value = (0.55, 0.52, 0.48, 1); br.inputs['Bias'].default_value = 0.0
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 8.0
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs['Factor'].default_value = 1.0
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1); cr.color_ramp.elements[1].color = (1.04, 1.04, 1.04, 1)
    nt.links.new(cb.outputs['Vector'], br.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(a1.outputs['Color'], mx.inputs[6]); nt.links.new(br.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], mx2.inputs[6]); nt.links.new(cr.outputs['Color'], mx2.inputs[7])
    nt.links.new(mx2.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.55
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    _mats['mur'] = m
    return m


def mat_eau():
    if 'eau' in _mats: return _mats['eau']
    m = mat_verre('eau', tint=(0.55, 0.82, 0.88), ior=1.33, rough=0.02, opacity=0.35)
    nt = m.node_tree
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.0; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    for n in nt.nodes:
        if n.type in ('BSDF_GLOSSY', 'BSDF_DIFFUSE'): nt.links.new(bp.outputs['Normal'], n.inputs['Normal'])
    _mats['eau'] = m
    return m


# ------------------------------------------------------------------ cadre, lumières, monde
def regler_rendu(a):
    bpy.ops.preferences.addon_enable(module='cycles')
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03; cy.adaptive_min_samples = 6
    cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 8.0
    cy.caustics_reflective = False; cy.caustics_refractive = False
    sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads
    sc.render.resolution_x = int(W0 * a.rs); sc.render.resolution_y = int(H0 * a.rs); sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = a.expo; sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.compression = 15
    sc.render.filter_size = 1.0
    return sc


def camera(sc, rs):
    W, H = W0 * rs, H0 * rs
    cd = bpy.data.cameras.new('cam_hall'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / (PPM * rs); cd.clip_start = 1.0; cd.clip_end = 600.0
    co = bpy.data.objects.new('cam_hall', cd); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = (math.radians(60), 0, math.radians(45)); bpy.context.view_layer.update()
    fwd = co.matrix_world.to_quaternion() @ Vector((0, 0, -1)); co.location = -150 * fwd
    cd.shift_x = (W / 2 - OX * rs) / max(W, H); cd.shift_y = -(H / 2 - OY * rs) / max(W, H)
    bpy.context.view_layer.update()
    return co


def verifier_projection(sc, co):
    """la caméra doit reproduire isoP à moins de 0,6 px (échelle 1) en 6 points : on s'arrête sinon."""
    from bpy_extras.object_utils import world_to_camera_view
    W, H = sc.render.resolution_x, sc.render.resolution_y; rs = W / W0; pire = 0.0
    for (x, y, zp) in ((0, 0, 0), (22, 0, 0), (0, 12, 0), (11, 6, 0), (3, 2, 176), (20, 1, 352)):
        v = world_to_camera_view(sc, co, hw(x, y, zm(zp))); p = proj(x, y, zp)
        pire = max(pire, abs(v.x * W - p[0] * rs) / rs, abs((1 - v.y) * H - p[1] * rs) / rs)
    assert pire < 0.6, 'projection non conforme à isoP : %.2f px' % pire
    return pire


def lumiere_et_monde(sc, a):
    # soleil : même sens que le gabarit du jeu (ombres vers le bas-droite ; mur de droite éclairé, mur de gauche à l'ombre)
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = a.soleil; sd.color = (1.0, 0.93, 0.80); sd.angle = math.radians(1.2)
    so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so)
    d = Vector((0.80, 0.35, -0.70)).normalized(); so.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    # monde : rayons caméra = dégradé de ciel (au-dessus des murs) ; éclairage = voûte claire
    w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg1 = nt.nodes.new('ShaderNodeBackground'); bg2 = nt.nodes.new('ShaderNodeBackground')
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Window'], sp.inputs['Vector']); nt.links.new(sp.outputs['Y'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.38; ramp.color_ramp.elements[0].color = (*lin('#f3eee4'), 1)
    ramp.color_ramp.elements[1].position = 0.80; ramp.color_ramp.elements[1].color = (*lin('#bcd9ee'), 1)
    nt.links.new(ramp.outputs['Color'], bg1.inputs['Color']); bg1.inputs['Strength'].default_value = 1.0
    bg2.inputs['Color'].default_value = (*lin('#f4efe6'), 1); bg2.inputs['Strength'].default_value = a.ciel
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); nt.links.new(bg2.outputs['Background'], mx.inputs[1]); nt.links.new(bg1.outputs['Background'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])


# ------------------------------------------------------------------ palette (charte : neutres chauds, une seule teinte vive par famille)
class P:
    travertin = lin('#e6dcc6'); travertin_f = lin('#d3c6aa'); pierre = lin('#cbbfa6'); blanc = lin('#f1ede4'); creme = lin('#ebe3d2')
    bronze = lin('#a8773a'); laiton = lin('#c79a4c'); acier = lin('#8d939c'); anthracite = lin('#2b2f36'); noir = lin('#16181d')
    bois = lin('#a8733f'); bois_f = lin('#6e4a2b'); chene = lin('#c59a64')
    vert1 = lin('#3f7d45'); vert2 = lin('#5a9552'); vert3 = lin('#2f6a3b'); vert4 = lin('#7cae5a')
    chaud = lin('#ffd9a0'); chaud2 = lin('#ffe9c4'); cyan = lin('#9fe3ff'); neutre_enseigne = lin('#e6e6e0')
    beton = lin('#9a9890'); marbre_b = lin('#f4f1ea'); marbre_n = lin('#3a3c42')


R_MAT = (0.55, 0.0, 0.0); R_POLI = (0.12, 0.0, 0.0); R_METAL = (0.28, 1.0, 0.0); R_MAT2 = (0.85, 0.0, 0.0)


def EM(s):
    return (0.5, 0.0, s / 10.0)


# repères locaux d'un mur : (u le long du mur en mètres, d = profondeur DERRIÈRE le mur, z hauteur) -> monde
T_R = Matrix.Identity(4)                                   # mur de droite (y = 0) : u = X, d = +Y
T_L = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))   # mur de gauche (x = 0) : u = −Y, d = −X


def T_mur(w):
    return T_R if w == 'R' else T_L


def murs_en_pieces(mb, ouvertures, L, zt, col, d0=0.0, d1=0.6, mre=R_MAT):
    """mur plein de longueur L (m) et hauteur zt percé d'ouvertures [(u0, u1, z0, z1)] : boîtes autour des ouvertures."""
    cuts = sorted({0.0, L} | {o[0] for o in ouvertures} | {o[1] for o in ouvertures})
    for ua, ub in zip(cuts[:-1], cuts[1:]):
        if ub - ua < 1e-6: continue
        cov = [o for o in ouvertures if o[0] <= ua + 1e-6 and o[1] >= ub - 1e-6]
        coupe = {'+z': lin('#a89c86')}
        if not cov:
            mb.box(ua, d0, 0, ub, d1, zt, col, mre, cols=coupe)
        else:
            lo = min(o[2] for o in cov); hi = max(o[3] for o in cov)
            if lo > 0: mb.box(ua, d0, 0, ub, d1, lo, col, mre)
            if hi < zt: mb.box(ua, d0, hi, ub, d1, zt, col, mre, cols=coupe)


# ------------------------------------------------------------------ contexte de construction (maillages par matière)
class Env:
    def __init__(self, a):
        self.a = a
        self.main = mat_principale(); self.verre = mat_verre('verre'); self.verre_v = mat_verre('verre_vert', tint=(0.78, 0.92, 0.9), opacity=0.08)
        self.S = MB('structure'); self.Wl = MB('murs'); self.Gt = MB('verre_toit'); self.G = MB('verre'); self.Gv = MB('verre_balustrade'); self.W = MB('eau'); self.F = MB('feuillage'); self.H = MB('humains'); self.M = MB('mobilier')
        self.L = MB('lumieres'); self.rnd = random.Random(20260109); self.ancres = {}

    def mbs(self):
        return (self.S, self.Wl, self.Gt, self.G, self.Gv, self.W, self.F, self.H, self.M, self.L)

    def sortir(self):
        objs = []
        for mb, mat, smooth in ((self.S, self.main, False), (self.Wl, mat_mur(), False), (self.M, self.main, False), (self.L, self.main, False), (self.F, self.main, True), (self.H, self.main, True),
                                (self.G, self.verre, False), (self.Gv, self.verre_v, False), (self.Gt, mat_verre('verre_toit', tint=(0.96, 0.99, 1.0), ior=1.06, rough=0.08), False), (self.W, mat_eau(), False)):
            if mb.f:
                ob = mb.build(mat, smooth=smooth); objs.append(ob)
                if smooth: souder_lisser(ob)
                if mat in (self.verre, self.verre_v, _mats.get('verre_toit')): ob.visible_shadow = False
        return objs


def souder_lisser(ob, angle=66):
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle): e.smooth = False
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()


# ------------------------------------------------------------------ architecture : sol, murs, galerie, garde-corps, verrière
def construire_sol(env):
    S = env.S
    W_, H_ = GW * E, GH * E
    # dalle (tranche coupée visible au bord avant) et dessus en carrelage poli
    S.box(0, -H_, -0.55, W_, 0, 0, P.beton, R_MAT, skip=('+z',))
    sol = MB('sol'); sol.poly([(0, 0, 0), (W_, 0, 0), (W_, -H_, 0), (0, -H_, 0)], (1, 1, 1), R_POLI)
    ob = sol.build(mat_sol()); ob.name = 'sol_poli'
    # plinthe de pierre et bandes de circulation en pierre plus sombre
    for (x0, y0, x1, y1) in ((0, 0, GW, 0.5), (0, 0, 0.5, GH)):
        S.box(x0 * E, -y1 * E, 0.0005, x1 * E, -y0 * E, 0.004, P.pierre, R_POLI)
    # rosace de marbre autour de la fontaine
    cx, cy = 11.6 * E, -6.4 * E
    for r, col, z in ((3.4, lin('#d9c9a6'), 0.003), (3.05, lin('#f1ebde'), 0.005), (2.55, lin('#b8a37a'), 0.007), (2.45, lin('#efe7d6'), 0.009), (1.95, lin('#cdb88e'), 0.011)):
        S.cyl(cx, cy, 0.0, z, r * E, col, (0.10, 0.0, 0.0), n=72, caps=True)
    for k in range(16):   # rayons de la rosace
        a = k * math.pi / 8
        S.poly([(cx + 2.0 * E * math.cos(a - 0.03), cy + 2.0 * E * math.sin(a - 0.03), 0.0125), (cx + 3.0 * E * math.cos(a - 0.03), cy + 3.0 * E * math.sin(a - 0.03), 0.0125),
                (cx + 3.0 * E * math.cos(a + 0.03), cy + 3.0 * E * math.sin(a + 0.03), 0.0125), (cx + 2.0 * E * math.cos(a + 0.03), cy + 2.0 * E * math.sin(a + 0.03), 0.0125)], lin('#a58e63'), (0.15, 0, 0))
    # sous la galerie : sol plus sombre (ombre portée réelle de la dalle, ici juste une bande de pierre foncée)
    S.box(0, -D * E, 0.002, GW * E, 0, 0.003, lin('#b9ab8f'), (0.2, 0, 0))
    S.box(0, -GH * E, 0.002, D * E, 0, 0.003, lin('#b9ab8f'), (0.2, 0, 0))


def construire_murs(env):
    S, G = env.S, env.G
    Lr, Ll = GW * E, GH * E
    for w, L in (('R', Lr), ('L', Ll)):
        S.push(T_mur(w)); G.push(T_mur(w)); env.L.push(T_mur(w)); env.Wl.push(T_mur(w))
        ouv = []
        for s in TOUS:
            if s['wall'] != w: continue
            zc = Z_L0 if s['lvl'] == 0 else Z_L1
            ouv.append((s['a0'] * E, s['a1'] * E, zc['z0'], zc['wz']))
        # fenêtres hautes (clerestory) : ciel visible à travers
        u = 0.9; k = 0
        while u + 1.9 < L - 0.3:
            ouv.append((u, u + 1.9, ZT - 1.45, ZT - 0.45)); u += 2.6; k += 1
        # coin et mur de gauche : l'escalier, le mur végétal et l'écran occupent déjà leur place (pas d'ouverture)
        murs_en_pieces(env.Wl, ouv, L + (0.6 if w == 'R' else 0), ZT, P.travertin if w == 'R' else mix(P.travertin, (0.55, 0.5, 0.45), 0.10), d0=0.0, d1=0.4)
        # corniche en laiton et bandeau lumineux
        S.box(-0.1 if w == 'R' else 0, -0.16, ZT - 0.40, L + (0.6 if w == 'R' else 0), 0.0, ZT, P.laiton, R_METAL)
        S.box(0, -0.05, ZT - 0.52, L, 0.0, ZT - 0.40, P.chaud2, EM(1.6))
        S.box(0, -0.05, Z2 + zm(8), L, 0.0, Z2 + zm(13), P.chaud, EM(1.4))
        # fenêtres : verre + meneaux
        for o in ouv:
            if o[3] - o[2] > 1.2 or o[2] < ZT - 2: continue
            G.poly([(o[0], 0.25, o[2]), (o[1], 0.25, o[2]), (o[1], 0.25, o[3]), (o[0], 0.25, o[3])], (1, 1, 1))
            S.box(o[0] - 0.05, -0.06, o[2] - 0.06, o[1] + 0.05, 0.3, o[2], P.anthracite, R_METAL); S.box(o[0] - 0.05, -0.06, o[3], o[1] + 0.05, 0.3, o[3] + 0.06, P.anthracite, R_METAL)
            S.box(o[0] - 0.06, -0.06, o[2], o[0], 0.3, o[3], P.anthracite, R_METAL); S.box(o[1], -0.06, o[2], o[1] + 0.06, 0.3, o[3], P.anthracite, R_METAL)
            S.box((o[0] + o[1]) / 2 - 0.025, -0.04, o[2], (o[0] + o[1]) / 2 + 0.025, 0.28, o[3], P.anthracite, R_METAL)
        # pilastres entre les vitrines (rez-de-chaussée et galerie) : cadre de pierre et chapiteau de laiton
        for s in TOUS:
            if s['wall'] != w: continue
            zc = Z_L0 if s['lvl'] == 0 else Z_L1
            zb = zc['z0']
            for ux in (s['a0'] * E - 0.17, s['a1'] * E + 0.0):
                S.box(ux, -0.08, zb, ux + 0.17, 0.0, zc['z1'] + 0.05, P.pierre, R_MAT)
            S.box(s['a0'] * E - 0.17, -0.08, zc['z1'], s['a1'] * E + 0.17, 0.0, zc['z1'] + 0.05, P.laiton, R_METAL)
        S.pop(); G.pop(); env.L.pop(); env.Wl.pop()
    # angle des deux murs
    env.Wl.box(-0.4, -0.4, 0, 0.0, 0.4, ZT, P.travertin_f, R_MAT)


def construire_galerie(env):
    S, G, Gv, L = env.S, env.G, env.Gv, env.L
    # dalle de la galerie (L) : dessus en carrelage poli, tranche blanche, ligne lumineuse
    Dm = D * E; W_, H_ = GW * E, GH * E; ep = 0.46
    S.box(0, -Dm, Z1 - ep, W_, 0, Z1 - 0.01, P.blanc, R_MAT, skip=('+z',)); S.box(0, -H_, Z1 - ep, Dm, -Dm, Z1 - 0.01, P.blanc, R_MAT, skip=('+z',))
    pl = MB('galerie_sol'); z = Z1
    pl.poly([(0, 0, z), (W_, 0, z), (W_, -Dm, z), (Dm, -Dm, z), (Dm, -H_, z), (0, -H_, z)], (1, 1, 1), R_POLI)
    pl.build(mat_sol()).name = 'galerie_sol'
    # ligne lumineuse sous le rebord (cyan chaud, comme le jeu)
    L.box(Dm, -Dm - 0.012, Z1 - 0.34, W_, -Dm, Z1 - 0.28, P.cyan, EM(2.4)); L.box(Dm - 0.012, -H_, Z1 - 0.34, Dm, -Dm, Z1 - 0.28, P.cyan, EM(2.4))
    # garde-corps vitrés de 1,0 m : poteaux d'acier, main courante, verre ; interrompus devant l'escalier
    ey0, ey1 = ESY[0][0] - 0.1, ESY[1][1] + 0.1
    def pan(p0, p1):
        (x0, y0), (x1, y1) = p0, p1
        a, b = hw(x0, y0, Z1), hw(x1, y1, Z1); Hh = 1.0
        Gv.poly([tuple(a), tuple(b), tuple(b + Vector((0, 0, Hh))), tuple(a + Vector((0, 0, Hh)))], (1, 1, 1))
        # main courante (tube carré) + lisse basse
        for (z0_, z1_, c) in ((Hh - 0.05, Hh + 0.03, P.acier), (0.0, 0.06, P.acier)):
            n = (b - a); n.normalize(); t = Vector((-n.y, n.x, 0)) * 0.03
            S.poly([tuple(a - t + Vector((0, 0, z0_))), tuple(b - t + Vector((0, 0, z0_))), tuple(b + t + Vector((0, 0, z1_))), tuple(a + t + Vector((0, 0, z1_)))], c, R_METAL)
            S.poly([tuple(a - t + Vector((0, 0, z1_))), tuple(b - t + Vector((0, 0, z1_))), tuple(b + t + Vector((0, 0, z1_))), tuple(a + t + Vector((0, 0, z1_)))], c, R_METAL)
        L_ = (b - a).length; n_ = max(2, int(L_ / 1.9))
        for i in range(n_ + 1):
            p = a + (b - a) * (i / n_); S.cyl(p.x, p.y, Z1, Z1 + Hh + 0.03, 0.028, P.acier, R_METAL, n=8)
    pan((D, ey0), (D, D)); pan((GW, D), (D, D)); pan((D, GH), (D, ey1))


def construire_verriere(env):
    """verrière en coupe : ossature d'acier en arcs + verre, sur deux bandes (en biais à l'angle des murs), vue depuis le dessus du mur."""
    S, G = env.S, env.Gt
    dm = 5.0; Zr = 3.2; pas = 0.5
    def f(d):   # hauteur au-dessus de la corniche pour une distance d (cases) au mur le plus proche
        return Zr * math.sin(math.pi / 2 * min(d, dm) / dm) ** 1.0
    z0 = ZT
    # verre : grille 0,5 case ; seules les cases dont la distance au mur le plus proche est < dm
    nx, ny = int(GW / pas), int(GH / pas)
    def zz(x, y): return z0 + f(min(x, y))
    for i in range(nx):
        for j in range(ny):
            x0, x1, y0, y1 = i * pas, (i + 1) * pas, j * pas, (j + 1) * pas
            if min(x0, y0) >= dm: continue
            P_ = [hw(x0, y0, zz(x0, y0)), hw(x1, y0, zz(x1, y0)), hw(x1, y1, zz(x1, y1)), hw(x0, y1, zz(x0, y1))]
            if i == j: G.poly([tuple(P_[0]), tuple(P_[1]), tuple(P_[2])], (1, 1, 1)); G.poly([tuple(P_[0]), tuple(P_[2]), tuple(P_[3])], (1, 1, 1))
            else: G.poly([tuple(p) for p in P_], (1, 1, 1))
    # arcs : x = const (arc le long de y) pour y <= x ; y = const (arc le long de x) pour x < y
    def rib(pts, w=0.09, h=0.16):
        for a_, b_ in zip(pts[:-1], pts[1:]):
            S.capsule(tuple(a_ + Vector((0, 0, 0.0))), tuple(b_), w, w, P.anthracite, R_METAL, n=6)
    for k in range(1, int(GW / 2) + 1):
        x = k * 2.0
        pts = [hw(x, d, zz(x, d)) for d in [i * 0.25 for i in range(0, int(min(x, dm) / 0.25) + 1)]]
        if len(pts) > 1: rib(pts)
    for k in range(1, int(GH / 2) + 1):
        y = k * 2.0
        pts = [hw(d, y, zz(d, y)) for d in [i * 0.25 for i in range(0, int(min(y, dm) / 0.25) + 1)]]
        if len(pts) > 1: rib(pts)
    rib([hw(d, d, zz(d, d)) for d in [i * 0.25 for i in range(0, int(dm / 0.25) + 1)]], 0.11)
    # pannes (poutres longitudinales) à d = dm/3, 2dm/3 et rive d'about à d = dm
    for frac in (1 / 3, 2 / 3, 1.0):
        d = dm * frac
        pts = [hw(x, d, zz(x, d)) for x in [i * 0.5 for i in range(int(d / 0.5), int(GW / 0.5) + 1)]]; rib(pts, 0.075 if frac < 1 else 0.11)
        pts = [hw(d, y, zz(d, y)) for y in [i * 0.5 for i in range(int(d / 0.5), int(GH / 0.5) + 1)]]; rib(pts, 0.075 if frac < 1 else 0.11)


# ------------------------------------------------------------------ vitrines : façade (cadre, vitres, enseigne vierge allumée) et intérieur par thème
PALS = dict(
    mode=['#d9d2c4', '#3b4a5e', '#a4452f', '#e8e4d8', '#5d6b52', '#c9a24a', '#222831'], tech=['#1c2230', '#cfd5de', '#5b7cff', '#2d3342'], marche=['#c9462f', '#e0a52c', '#6a9a3c', '#e8e0cf', '#4d6fb0', '#8a5a3a'],
    pharma=['#ecf1f0', '#58a68a', '#cfe3e0', '#f2f4f4', '#8fb8c8'], maison=['#b9a58a', '#6f8a78', '#d6c7ae', '#8c5e3c', '#e9e2d3'], sport=['#2d7d9a', '#e0572f', '#1e2630', '#e8e4d8', '#7ab648'],
    luxe=['#16171b', '#c79a4c', '#f1ebde', '#3a2a1a'], boulang=['#b7773b', '#d9a35a', '#8a5528', '#e8c98a', '#f1e6cf'], livres=['#8c3d2e', '#2f4f6f', '#d9b24a', '#4a6b43', '#e5dccb', '#6d3b6e'],
    chauss=['#2a2018', '#8a5a34', '#e8e0d0', '#a02f2f', '#1f3a5a'], beaute=['#f0d9d0', '#e7b7b0', '#cfa07a', '#f5efe6', '#b88aa8'], cafe=['#5b3a24', '#e9dfcb', '#a8734a', '#2e2a26'],
    jeux=['#2b2f3f', '#7a4bd6', '#27b3a5', '#e04a82', '#f2b84b'], fleurs=['#d9486a', '#f2b84b', '#9a62c9', '#f4efe6', '#e7743c', '#4fa76a'], resto=['#6b4428', '#e7dcc6', '#9e3b2f', '#3b2d22'],
    enfants=['#e86f4a', '#4a90d9', '#f2c14b', '#6bbf6a', '#d46ab0', '#f4efe6'])
THEMES = ['mode', 'tech', 'marche', 'pharma', 'maison', 'sport', 'luxe', 'boulang', 'livres', 'chauss', 'beaute', 'cafe', 'jeux', 'fleurs', 'resto', 'enfants']
# rangées de cellules : R niveau 0 = 0..6, L niveau 0 = 7, R niveau 1 = 8..13, L niveau 1 = 14, 15 (ordre de MH_SLOTS)
THEME_DE = ['mode', 'tech', 'marche', 'pharma', 'maison', 'sport', 'luxe', 'boulang', 'livres', 'chauss', 'beaute', 'cafe', 'jeux', 'fleurs', 'resto', 'enfants', 'mode', 'beaute']
D_SHOP = 4.2


def pal(name):
    return [lin(c) for c in PALS[name]]


def facade(env, i, s, ferme):
    w, lvl = s['wall'], s['lvl']; zc = Z_L0 if lvl == 0 else Z_L1
    ua, ub = s['a0'] * E, s['a1'] * E; wd = ub - ua; zlo = zc['z0']; zhi = zc['wz']
    S, G, L, M = env.S, env.G, env.L, env.M
    for mb in (S, G, L, M): mb.push(T_mur(w))
    zb = zlo + (0.12 if lvl == 0 else 0.0)
    # chambranle de laiton et linteau
    S.box(ua - 0.04, -0.14, zlo, ua + 0.04, 0.03, zhi + 0.10, P.bronze, R_METAL); S.box(ub - 0.04, -0.14, zlo, ub + 0.04, 0.03, zhi + 0.10, P.bronze, R_METAL)
    S.box(ua - 0.04, -0.14, zhi, ub + 0.04, 0.03, zhi + 0.10, P.anthracite, R_METAL)
    if lvl == 0: S.box(ua, -0.12, 0, ub, 0.02, 0.12, P.marbre_n, R_POLI)
    # enseigne : caisson de laiton, plaque neutre allumée (le jeu y écrit le nom et la teinte)
    sg0, sg1 = zc['sg0'], zc['sg1']
    plate = lin('#26303f') if ferme else P.neutre_enseigne
    S.box(ua - 0.06, -0.26, sg0 - 0.03, ub + 0.06, -0.03, sg1 + 0.03, P.bronze, R_METAL)
    L.box(ua + 0.02, -0.285, sg0 + 0.025, ub - 0.02, -0.255, sg1 - 0.025, plate, EM(0.0 if ferme else 1.15))
    for (b0, b1, b2, b3) in ((ua + 0.02, sg0 + 0.025, ub - 0.02, sg0 + 0.04), (ua + 0.02, sg1 - 0.04, ub - 0.02, sg1 - 0.025), (ua + 0.02, sg0 + 0.025, ua + 0.035, sg1 - 0.025), (ub - 0.035, sg0 + 0.025, ub - 0.02, sg1 - 0.025)):
        S.box(b0, -0.292, b1, b2, -0.283, b3, P.anthracite, R_METAL)
    if not ferme:
        L.box(ua + 0.02, -0.29, sg1 - 0.03, ub - 0.02, -0.285, sg1 - 0.012, P.chaud2, EM(2.5))   # liseré haut lumineux
    pic = s.get('picto')
    if pic:   # plaque de décor : pictogramme (jamais de texte)
        cm = (ua + ub) / 2; zm_ = (sg0 + sg1) / 2; enc = lin('#3b2a1a'); yy = -0.292
        if pic == 'cintre':
            L.poly([(cm - 0.30, yy, zm_ - 0.11), (cm + 0.30, yy, zm_ - 0.11), (cm, yy, zm_ + 0.05)], enc, EM(0.3)); L.box(cm - 0.012, yy - 0.001, zm_ + 0.05, cm + 0.012, yy, zm_ + 0.13, enc, EM(0.3)); L.box(cm - 0.012, yy - 0.001, zm_ + 0.115, cm + 0.07, yy, zm_ + 0.135, enc, EM(0.3))
        elif pic == 'lunettes':
            for sx in (-1, 1):
                pts = [(cm + sx * 0.19 + 0.13 * math.cos(a), yy, zm_ + 0.0 + 0.13 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]]
                L.poly(pts, enc, EM(0.3))
            L.box(cm - 0.07, yy - 0.001, zm_ + 0.0, cm + 0.07, yy, zm_ + 0.025, enc, EM(0.3))
    for uu in (ua + 0.25, ub - 0.25):   # spots de linteau
        S.cyl(uu, -0.18, sg1 + 0.03, sg1 + 0.20, 0.035, P.anthracite, R_METAL, n=10)
        L.box(uu - 0.03, -0.215, sg1 + 0.17, uu + 0.03, -0.185, sg1 + 0.215, P.chaud, EM(3.0))
    if ferme:
        # rideau métallique baissé : lames horizontales
        S.box(ua, -0.07, zlo, ub, -0.03, zhi, lin('#a8adb5'), (0.38, 1.0, 0.0))
        z = zlo + 0.05
        while z < zhi - 0.03:
            S.box(ua + 0.01, -0.085, z, ub - 0.01, -0.07, z + 0.022, lin('#8f959e'), (0.4, 1.0, 0.0)); z += 0.075
        S.box(ua, -0.12, zlo, ub, -0.03, zlo + 0.09, lin('#6a6f78'), R_METAL)
    else:
        dw = 1.5 if wd > 3.3 else 1.25; dp = [0.32, 0.5, 0.66, 0.5][i % 4]
        d0 = ua + (wd - dw) * dp; d1 = d0 + dw
        for (p0, p1) in ((ua, d0), (d1, ub)):
            if p1 - p0 < 0.2: continue
            G.poly([(p0, -0.03, zb), (p1, -0.03, zb), (p1, -0.03, zhi), (p0, -0.03, zhi)], (1, 1, 1))
            n = max(1, int((p1 - p0) / 1.15))
            for k in range(1, n):
                uu = p0 + (p1 - p0) * k / n; S.box(uu - 0.02, -0.06, zb, uu + 0.02, -0.01, zhi, P.anthracite, R_METAL)
            S.box(p0, -0.06, zhi - 0.04, p1, -0.01, zhi, P.anthracite, R_METAL); S.box(p0, -0.06, zb, p1, -0.01, zb + 0.04, P.anthracite, R_METAL)
        S.box(d0 - 0.03, -0.09, zb, d0 + 0.03, 0.0, zhi, P.anthracite, R_METAL); S.box(d1 - 0.03, -0.09, zb, d1 + 0.03, 0.0, zhi, P.anthracite, R_METAL)
        ancre = dict(d0=d0, d1=d1)
        env.ancres.setdefault(i, {}).update(ancre)
    for mb in (S, G, L, M): mb.pop()


# ---- briques de vitrines (repère local : u, d = profondeur derrière le mur, z) ----
def rng_col(env, p):
    return p[env.rnd.randrange(len(p))]


class place:
    """contexte : repère local déplacé en (u, d, z) et tourné de rot degrés autour de la verticale (appliqué à tous les maillages)."""
    def __init__(self, env, u, d, rot=0.0, z=0.0):
        self.env = env; self.T = Matrix.Translation((u, d, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')

    def __enter__(self):
        for mb in self.env.mbs(): mb.push(self.T)
        return self

    def __exit__(self, *a):
        for mb in self.env.mbs(): mb.pop()


def rayon(env, x0, x1, z0, h, prof, rangs, p, kind='boites'):
    """étagère adossée à y = 0, faces vers −y (repère local) : fond, planches, produits."""
    M = env.M
    M.box(x0, 0.0, z0, x1, 0.035, z0 + h, lin('#d3cabb'), R_MAT)
    M.box(x0 - 0.03, -prof, z0, x0, 0.035, z0 + h, lin('#cfc6b6'), R_MAT); M.box(x1, -prof, z0, x1 + 0.03, 0.035, z0 + h, lin('#cfc6b6'), R_MAT)
    for k in range(rangs + 1):
        z = z0 + h * k / rangs
        M.box(x0, -prof, z, x1, 0.0, z + 0.03, lin('#f0ebe0'), R_MAT)
    for k in range(rangs):
        z = z0 + h * k / rangs + 0.03; hh = h / rangs - 0.06; u = x0 + 0.03
        while u < x1 - 0.08:
            wI = 0.07 + env.rnd.random() * 0.13; hI = hh * (0.5 + 0.45 * env.rnd.random())
            if u + wI > x1 - 0.03: break
            col = rng_col(env, p)
            if kind == 'livres':
                hI = hh * (0.72 + 0.26 * env.rnd.random()); wI = 0.03 + env.rnd.random() * 0.035
                M.box(u, -prof * 0.85, z, u + wI, -0.02, z + hI, col, R_MAT2)
            elif kind == 'flacons':
                r = 0.022 + 0.02 * env.rnd.random()
                M.cyl(u + r, -prof * 0.5, z, z + hI * 0.9, r, col, (0.22, 0.0, 0.0), n=8); wI = 2 * r + 0.012
            elif kind == 'plis':
                M.box(u, -prof * 0.9, z, u + 0.30, -0.02, z + 0.04 * env.rnd.randint(2, 6), col, R_MAT2); wI = 0.31
            else:
                M.box(u, -prof * 0.82, z, u + wI, -0.02, z + hI, col, R_MAT2)
            u += wI + 0.012


def tablette(env, u, d, w, l, h, col=None, top=None):
    M = env.M; col = col or P.bois; top = top or col
    M.box(u, d, h - 0.04, u + w, d + l, h, top, (0.5, 0, 0))
    for (a, b) in ((u + 0.04, d + 0.04), (u + w - 0.08, d + 0.04), (u + 0.04, d + l - 0.08), (u + w - 0.08, d + l - 0.08)):
        M.box(a, b, 0, a + 0.04, b + 0.04, h - 0.04, P.anthracite, R_METAL)


def pile(env, u, d, z, n, w, l, h, p):
    for k in range(n):
        env.M.box(u + 0.005 * (k % 2), d, z + h * k, u + w, d + l, z + h * (k + 1) - 0.004, rng_col(env, p), R_MAT2)


def portant(env, u, d, long_, p, h=1.55, vers='u'):
    """portant de vêtements : barre sur pieds + cintres chargés de vêtements de couleurs."""
    M = env.M
    M.box(u, d - 0.01, h, u + long_, d + 0.01, h + 0.02, P.acier, R_METAL)
    for uu in (u + 0.02, u + long_ - 0.04): M.box(uu, d - 0.18, 0, uu + 0.02, d + 0.18, 0.03, P.acier, R_METAL); M.box(uu, d - 0.01, 0, uu + 0.02, d + 0.01, h, P.acier, R_METAL)
    uu = u + 0.06
    while uu < u + long_ - 0.06:
        c = rng_col(env, p); hh = 0.55 + 0.25 * env.rnd.random()
        M.box(uu, d - 0.14, h - hh, uu + 0.045, d + 0.14, h - 0.03, c, R_MAT2); uu += 0.06


def mannequin(env, u, d, z, col, col2=None, h=1.75, yaw=0.0):
    """mannequin de vitrine : silhouette sans visage (buste, jambes, bras)."""
    H = env.H; col2 = col2 or col
    s_ = h / 1.75; cx, cy = u, d
    H.capsule((cx, cy, z + 0.05 * s_), (cx, cy, z + 0.92 * s_), 0.055 * s_, 0.075 * s_, lin('#d7d2c9'), (0.4, 0, 0), n=8)   # jambes (colonne)
    H.capsule((cx, cy, z + 0.80 * s_), (cx, cy, z + 1.0 * s_), 0.15 * s_, 0.15 * s_, col2, R_MAT2, n=10)   # bassin
    H.capsule((cx, cy, z + 0.98 * s_), (cx, cy, z + 1.42 * s_), 0.16 * s_, 0.19 * s_, col, R_MAT2, n=10)    # torse
    H.capsule((cx - 0.22 * s_, cy, z + 1.38 * s_), (cx - 0.28 * s_, cy, z + 0.98 * s_), 0.05 * s_, 0.04 * s_, col, R_MAT2, n=6)
    H.capsule((cx + 0.22 * s_, cy, z + 1.38 * s_), (cx + 0.28 * s_, cy, z + 0.98 * s_), 0.05 * s_, 0.04 * s_, col, R_MAT2, n=6)
    H.capsule((cx, cy, z + 1.46 * s_), (cx, cy, z + 1.52 * s_), 0.05 * s_, 0.05 * s_, lin('#d7d2c9'), (0.4, 0, 0), n=8)
    H.ellipsoid((cx, cy, z + 1.64 * s_), 0.085 * s_, 0.10 * s_, 0.115 * s_, lin('#d7d2c9'), (0.4, 0, 0), n=10, m=6)
    env.M.cyl(cx, cy, z, z + 0.02, 0.22 * s_, P.anthracite, R_METAL, n=14)


def pv(env, ua, ub, vis, d_from, d_to):
    """repère canonique le long de la cloison visible : x court de d_from à d_to, la face regarde la salle."""
    return place(env, ua, d_from, 90) if vis == 'a' else place(env, ub, d_to, -90)


def fleur(env, u, d, z, r, col):
    env.F.ellipsoid((u, d, z), r, r, r * 0.85, col, (0.55, 0, 0), n=6, m=4)


def table_ronde(env, u, d, r, h, col, top):
    M = env.M
    M.cyl(u, d, h - 0.035, h, r, top, (0.3, 0, 0), n=20); M.cyl(u, d, 0.0, h - 0.035, 0.035, P.anthracite, R_METAL, n=8); M.cyl(u, d, 0.0, 0.03, 0.18, P.anthracite, R_METAL, n=14)


def chaise_bistro(env, u, d, rot, col=None, h=0.46):
    col = col or P.bois_f
    with place(env, u, d, rot):
        M = env.M; M.box(-0.20, -0.20, h - 0.03, 0.20, 0.20, h, col, R_MAT)
        for (a, b) in ((-0.18, -0.18), (0.16, -0.18), (-0.18, 0.16), (0.16, 0.16)): M.box(a, b, 0, a + 0.025, b + 0.025, h - 0.03, P.anthracite, R_METAL)
        M.box(-0.20, 0.18, h, 0.20, 0.205, h + 0.42, col, R_MAT)


def interieur(env, i, s, theme):
    w, lvl = s['wall'], s['lvl']; zc = Z_L0 if lvl == 0 else Z_L1
    ua, ub = s['a0'] * E, s['a1'] * E; wd = ub - ua; zf = 0.0 if lvl == 0 else Z1
    vis = 'a' if w == 'R' else 'b'
    zt = zf + (3.6 if lvl == 0 else 3.4)
    p = pal(theme); M, S, L = env.M, env.S, env.L
    for mb in env.mbs(): mb.push(T_mur(w)); mb.push(Matrix.Translation((0, 0, zf)))
    wall_c = {'luxe': lin('#2a2a30'), 'jeux': lin('#1e2130'), 'tech': lin('#262b36'), 'resto': lin('#d9c7a8'), 'cafe': lin('#cdb592')}.get(theme, lin('#efe8da'))
    floor_c = {'luxe': lin('#1d1d21'), 'jeux': lin('#20232e'), 'tech': lin('#2a2e38'), 'cafe': lin('#8c6540'), 'resto': lin('#8c6540'), 'maison': lin('#b99a6e'), 'fleurs': lin('#a98a63'), 'mode': lin('#cfc4ae')}.get(theme, lin('#d9d0be'))
    S.box(ua, 0.4, -0.4 if lvl else -0.01, ub, D_SHOP + 0.1, 0.0, floor_c, (0.18, 0, 0))
    if lvl: S.box(ua, 0.4, -0.46, ub, D_SHOP + 0.1, -0.4, P.blanc, R_MAT)
    S.box(ua - 0.08, 0.4, 0, ua, D_SHOP + 0.1, zt - zf, wall_c, R_MAT); S.box(ub, 0.4, 0, ub + 0.08, D_SHOP + 0.1, zt - zf, wall_c, R_MAT)
    S.box(ua, D_SHOP, 0, ub, D_SHOP + 0.1, zt - zf, wall_c, R_MAT)
    S.box(ua - 0.08, 0.4, zt - zf, ub + 0.08, D_SHOP + 0.1, zt - zf + 0.1, P.blanc, R_MAT)
    k = 0
    while 1.0 + 1.1 * k < D_SHOP - 0.4:   # lumière de plafond (panneaux et rampes) : éclaire l'intérieur sans fuite sur le hall
        dd = 1.0 + 1.1 * k; L.box(ua + 0.15, dd, zt - zf - 0.02, ub - 0.15, dd + 0.28, zt - zf, P.chaud2, EM(5.0)); k += 1
    d0 = env.ancres.get(i, {}).get('d0', ua + wd * 0.35); d1 = env.ancres.get(i, {}).get('d1', ua + wd * 0.65)
    ctx = dict(ua=ua, ub=ub, wd=wd, vis=vis, d0=d0, d1=d1, p=p, zt=zt - zf)
    globals()['theme_' + theme](env, ctx)
    for mb in env.mbs(): mb.pop(); mb.pop()


def _vitrine(env, c, objs):
    """objets de vitrine à 0,8-1,0 m derrière la glace, de part et d'autre de la porte."""
    for (u, kind, col) in objs:
        if kind == 'mannequin': mannequin(env, u, 1.0, 0.0, col)


def theme_mode(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    for u, col in ((ua + (c['d0'] - ua) * 0.5, p[2]), (c['d1'] + (ub - c['d1']) * 0.5, p[1])):
        if u > ua + 0.2: mannequin(env, u, 1.0, 0.0, col, p[6])
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.3, 0.25, 2.0, 0.5, 4, p, 'plis')
    portant(env, ua + wd * 0.25, 2.2, 1.0, p); portant(env, ua + wd * 0.25, 2.9, 1.0, p)
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.3, 2.0, 0.45, 4, p, 'plis')
    tablette(env, ua + wd * 0.55, 1.9, 0.9, 0.7, 0.8, P.chene); pile(env, ua + wd * 0.55 + 0.1, 2.0, 0.8, 5, 0.3, 0.4, 0.05, p)


def theme_tech(env, c):
    ua, ub, wd, p, vis, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.L
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        for k in range(3):
            x0 = 0.1 + k * 0.95
            L.box(x0, -0.04, 0.9, x0 + 0.85, 0.0, 1.6 + 0.2 * (k % 2), lin(['#3d6bff', '#a23bd1', '#1fb7a6'][k]), EM(2.2)); env.M.box(x0 - 0.02, -0.06, 0.88, x0 + 0.87, 0.0, 1.62 + 0.2 * (k % 2), P.noir, R_METAL, skip=('-y',))
        rayon(env, 0.1, D_SHOP - 1.3, 0.2, 0.62, 0.35, 2, p)
    for k, u in enumerate((ua + wd * 0.2, ua + wd * 0.6)):
        tablette(env, u, 1.8 + 0.5 * k, 1.0, 0.6, 0.85, P.chene, lin('#d8d4cb'))
        for q in range(3): env.M.box(u + 0.1 + 0.3 * q, 2.0 + 0.5 * k, 0.85, u + 0.35 + 0.3 * q, 2.25 + 0.5 * k, 0.87, P.acier, R_METAL); env.L.box(u + 0.1 + 0.3 * q, 2.25 + 0.5 * k, 0.87, u + 0.35 + 0.3 * q, 2.265 + 0.5 * k, 1.07, lin('#6aa0ff'), EM(2.0))
    for u in (c['d0'] - 0.45, c['d1'] + 0.45):
        if ua + 0.2 < u < ub - 0.2: env.M.box(u - 0.25, 0.7, 0, u + 0.25, 1.1, 0.8, P.noir, R_MAT); env.L.box(u - 0.2, 0.7, 0.8, u + 0.2, 0.72, 1.25, lin('#8fb8ff'), EM(2.4))
    with place(env, ua, D_SHOP, 0): L.box(0.3, -0.05, 1.0, wd - 0.3, 0.0, 2.0, lin('#5d4bd1'), EM(1.6))


def theme_marche(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    with pv(env, ua, ub, vis, 0.9, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.1, 0.0, 2.0, 0.55, 5, p)
    for k in range(2):   # gondoles centrales
        with place(env, ua + wd * (0.3 + 0.28 * k), 1.5, 0): rayon(env, 0.0, 2.3, 0.0, 1.5, 0.35, 4, p)
    for k, u in enumerate((ua + wd * 0.18, ua + wd * 0.75)):   # cagettes de fruits et légumes
        env.M.box(u, 0.8, 0, u + 0.55, 1.3, 0.28, P.bois, R_MAT)
        for a in range(4):
            for b in range(3): fleur(env, u + 0.1 + a * 0.11, 0.88 + b * 0.14, 0.34, 0.055, p[(a + b + k) % 4 if (a + b + k) % 4 < len(p) else 0])


def theme_pharma(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.3, 0.2, 2.2, 0.35, 5, p, 'flacons')
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.2, 1.9, 0.35, 4, p, 'flacons')
    cx = ua + wd / 2; env.L.box(cx - 0.05, D_SHOP - 0.02, 2.1, cx + 0.05, D_SHOP, 2.9, lin('#3fcf8a'), EM(3.0)); env.L.box(cx - 0.4, D_SHOP - 0.02, 2.45, cx + 0.4, D_SHOP, 2.55, lin('#3fcf8a'), EM(3.0))
    env.M.box(ua + wd * 0.2, 1.6, 0, ua + wd * 0.8, 2.2, 1.0, lin('#e4e8e8'), R_MAT); env.M.box(ua + wd * 0.2 - 0.02, 1.6, 1.0, ua + wd * 0.8 + 0.02, 2.22, 1.04, P.chene, R_MAT)


def theme_maison(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    M, L = env.M, env.L
    def canape(u, d, rot, col):
        with place(env, u, d, rot):
            M.box(-0.95, -0.4, 0.12, 0.95, 0.45, 0.42, col, R_MAT2); M.box(-0.95, 0.30, 0.42, 0.95, 0.46, 0.88, col, R_MAT2)
            M.box(-1.05, -0.4, 0.12, -0.92, 0.46, 0.62, col, R_MAT2); M.box(0.92, -0.4, 0.12, 1.05, 0.46, 0.62, col, R_MAT2)
            for k in (-0.5, 0.5): M.box(k - 0.4, -0.38, 0.42, k + 0.4, 0.3, 0.55, mix(col, (1, 1, 1), 0.12), R_MAT2)
    canape(ua + wd * 0.45, 1.6, 0, p[1]); canape(ua + wd * 0.5, 3.0, 0, p[0])
    M.box(ua + wd * 0.45 - 0.6, 2.2, 0, ua + wd * 0.45 + 0.6, 2.7, 0.35, P.chene, R_MAT)
    for u in (c['d0'] - 0.35, c['d1'] + 0.35):
        if ua + 0.25 < u < ub - 0.25: M.cyl(u, 0.9, 0, 1.5, 0.015, P.laiton, R_METAL, n=6); L.cyl(u, 0.9, 1.35, 1.65, 0.16, P.chaud2, EM(3.0), n=14, r1=0.12)
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        for k in range(3): M.box(0.3 + k * 1.0, -0.04, 1.2 + 0.15 * (k % 2), 0.9 + k * 1.0, 0.0, 2.0 + 0.1 * k, [P.bois_f, p[3], p[1]][k], R_MAT)
    M.cyl(ua + 0.5, 3.4, 0, 0.35, 0.18, lin('#cdbfa6'), R_MAT, n=14); fleur(env, ua + 0.5, 3.4, 0.7, 0.28, P.vert2); M.cyl(ua + 0.5, 3.4, 0.35, 0.55, 0.014, P.bois_f, R_MAT, n=5)


def theme_sport(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.3, 0.2, 2.1, 0.4, 5, p)
    for u, col in ((ua + (c['d0'] - ua) * 0.5, p[1]), (c['d1'] + (ub - c['d1']) * 0.5, p[0])):
        if u > ua + 0.2: mannequin(env, u, 1.0, 0.0, col, p[2])
    for k in range(10):   # ballons dans un bac
        a = env.rnd.random() * 6.28; r = 0.25 * env.rnd.random()
        fleur(env, ua + wd * 0.65 + r * math.cos(a), 2.4 + r * math.sin(a), 0.5 + 0.1 * env.rnd.random(), 0.11, rng_col(env, p))
    env.M.box(ua + wd * 0.65 - 0.4, 2.0, 0, ua + wd * 0.65 + 0.4, 2.8, 0.4, lin('#c9c4ba'), R_MAT)
    for k in range(5): env.M.cyl(ua + 0.4 + k * 0.14, 3.5, 0, 0.5, 0.06, rng_col(env, p), R_MAT2, n=10)
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.2, 2.0, 0.4, 5, p)


def theme_luxe(env, c):
    ua, ub, wd, p, vis = c['ua'], c['ub'], c['wd'], c['p'], c['vis']
    M, L, G = env.M, env.L, env.G
    for k, u in enumerate((ua + (c['d0'] - ua) * 0.5, c['d1'] + (ub - c['d1']) * 0.5)):
        if u < ua + 0.25: continue
        M.box(u - 0.28, 0.8, 0, u + 0.28, 1.28, 0.9, P.marbre_n, R_POLI); M.box(u - 0.3, 0.78, 0.9, u + 0.3, 1.3, 0.92, P.laiton, R_METAL)
        M.box(u - 0.14, 0.95, 0.92, u + 0.14, 1.15, 1.12, p[1], R_METAL); M.box(u - 0.04, 0.93, 1.02, u + 0.04, 0.95, 1.07, P.laiton, R_METAL)
        L.cyl(u, 1.04, 2.0, 2.04, 0.06, P.chaud2, EM(6), n=10)
    for k in range(3):   # vitrines d'exposition vitrées
        u = ua + wd * (0.25 + 0.25 * k)
        M.box(u - 0.4, 2.0, 0, u + 0.4, 2.5, 0.85, P.marbre_n, R_POLI); G.box(u - 0.4, 2.0, 0.85, u + 0.4, 2.5, 1.4, (1, 1, 1))
        M.box(u - 0.3, 2.1, 0.85, u + 0.3, 2.4, 0.9, lin('#7a1f2a'), R_MAT2); M.cyl(u, 2.25, 0.9, 1.0, 0.05, p[1], R_METAL, n=12)
        L.box(u - 0.38, 2.02, 1.38, u + 0.38, 2.48, 1.4, P.chaud2, EM(4))
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        for k in range(3): M.box(0.3 + k * 1.0, -0.05, 0.9, 1.2 + k * 1.0, 0.0, 2.3, lin('#16171b'), R_POLI); L.box(0.3 + k * 1.0, -0.06, 2.3, 1.2 + k * 1.0, -0.05, 2.34, P.chaud, EM(4))


def theme_boulang(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        rayon(env, 0.1, D_SHOP - 1.3, 0.3, 1.9, 0.4, 4, p, 'plis')
        for k in range(14): env.F.ellipsoid((0.4 + 0.22 * k, -0.2, 0.5 + 0.47 * (k % 4) * 0 + 0.0), 0.04, 0.04, 0.04, p[0], R_MAT2, n=4, m=3)
    for r_ in range(4):   # miches sur les étagères du fond
        for k in range(int(wd / 0.34)):
            M.cyl(ua + 0.25 + 0.34 * k, D_SHOP - 0.3, 0.45 + 0.45 * r_, 0.45 + 0.45 * r_ + 0.002, 0.001, p[0], R_MAT2, n=3)
            env.F.ellipsoid((ua + 0.25 + 0.34 * k, D_SHOP - 0.3, 0.55 + 0.45 * r_), 0.14, 0.07, 0.07, rng_col(env, p[:4]), R_MAT2, n=8, m=5)
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.3, 2.0, 0.4, 4, p, 'plis')
    M.box(ua + wd * 0.2, 2.0, 0, ua + wd * 0.9, 2.7, 1.0, P.bois, R_MAT); env.G.box(ua + wd * 0.2, 2.0, 1.0, ua + wd * 0.9, 2.1, 1.35, (1, 1, 1)); M.box(ua + wd * 0.2, 2.0, 1.0, ua + wd * 0.9, 2.7, 1.04, p[4], R_MAT)
    for k in range(6): env.F.ellipsoid((ua + wd * 0.25 + 0.12 * k, 2.3, 1.1), 0.05, 0.04, 0.03, rng_col(env, p[:4]), R_MAT2, n=6, m=4)
    for u in (c['d0'] - 0.3, c['d1'] + 0.3):
        if ua + 0.3 < u < ub - 0.3: M.cyl(u, 0.9, 0, 0.75, 0.22, P.bois_f, R_MAT, n=12); [env.F.ellipsoid((u + 0.1 * math.cos(a), 0.9 + 0.1 * math.sin(a), 0.82), 0.12, 0.05, 0.05, p[1], R_MAT2, n=6, m=4) for a in (0, 2, 4)]


def theme_livres(env, c):
    ua, ub, wd, p, vis, M = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M
    with pv(env, ua, ub, vis, 0.9, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.0, 0.0, 2.4, 0.3, 6, p, 'livres')
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.0, 2.4, 0.3, 6, p, 'livres')
    for k, u in enumerate((ua + wd * 0.25, ua + wd * 0.6)):
        tablette(env, u, 1.5 + 0.8 * k, 1.1, 0.7, 0.75, P.chene)
        pile(env, u + 0.1, 1.6 + 0.8 * k, 0.75, 4, 0.3, 0.4, 0.04, p); pile(env, u + 0.6, 1.65 + 0.8 * k, 0.75, 3, 0.3, 0.38, 0.05, p)
    M.cyl(ua + wd * 0.85, 3.3, 0, 0.42, 0.2, p[3], R_MAT2, n=12)


def theme_chauss(env, c):
    ua, ub, wd, p, vis, M = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M
    def chaussure(u, d, z, rot, col):
        with place(env, u, d, rot, z):
            M.box(-0.13, -0.045, 0.0, 0.13, 0.045, 0.025, P.noir, R_MAT); M.box(-0.13, -0.04, 0.025, 0.04, 0.04, 0.09, col, R_MAT2); M.box(0.04, -0.035, 0.025, 0.13, 0.035, 0.06, col, R_MAT2)
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        for r_ in range(6):
            M.box(0.1, -0.35, 0.3 + r_ * 0.35, D_SHOP - 1.3, 0.0, 0.32 + r_ * 0.35, lin('#f0ebe0'), R_MAT)
            for k in range(int((D_SHOP - 1.5) / 0.32)): chaussure(0.25 + k * 0.32, -0.15, 0.32 + r_ * 0.35, 0 + 90 * 0, rng_col(env, p))
    for k, u in enumerate((ua + (c['d0'] - ua) * 0.5, c['d1'] + (ub - c['d1']) * 0.5)):
        if u > ua + 0.2:
            M.box(u - 0.3, 0.7, 0, u + 0.3, 1.1, 0.25, P.noir, R_MAT); M.box(u - 0.25, 0.75, 0.25, u + 0.25, 1.05, 0.55, P.noir, R_MAT)
            for q in range(3): chaussure(u - 0.15 + q * 0.15, 0.9, 0.56 + (0.0), 90, rng_col(env, p))
    M.box(ua + wd * 0.35, 2.2, 0, ua + wd * 0.35 + 1.4, 2.6, 0.45, P.bois, R_MAT); M.box(ua + wd * 0.35, 2.2, 0.45, ua + wd * 0.35 + 1.4, 2.6, 0.5, p[2], R_MAT2)


def theme_beaute(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.3, 0.2, 2.2, 0.3, 5, p, 'flacons')
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.2, 2.0, 0.3, 4, p, 'flacons')
    M.box(ua + wd * 0.15, 1.8, 0, ua + wd * 0.85, 2.5, 0.95, lin('#f6e9e4'), R_POLI); M.box(ua + wd * 0.15 - 0.02, 1.8, 0.95, ua + wd * 0.85 + 0.02, 2.52, 0.99, P.laiton, R_METAL)
    for k in range(7): M.cyl(ua + wd * 0.2 + k * 0.09, 2.15, 0.99, 1.07, 0.025, rng_col(env, p), (0.2, 0, 0), n=8)
    L.box(ua + wd * 0.2, D_SHOP - 0.03, 0.9, ua + wd * 0.8, D_SHOP, 2.1, lin('#ffe3d0'), EM(1.8))   # miroir lumineux
    for u in (c['d0'] - 0.3, c['d1'] + 0.3):
        if ua + 0.3 < u < ub - 0.3: M.cyl(u, 0.9, 0, 0.9, 0.2, lin('#f2d4d0'), R_POLI, n=14); M.cyl(u, 0.9, 0.9, 0.94, 0.22, P.laiton, R_METAL, n=14); [M.cyl(u - 0.09 + 0.09 * q, 0.9, 0.94, 1.08 + 0.04 * q, 0.03, rng_col(env, p), (0.2, 0, 0), n=8) for q in range(3)]


def theme_cafe(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    M.box(ua + 0.2, D_SHOP - 1.0, 0, ub - 0.2, D_SHOP - 0.4, 1.05, p[2], R_MAT); M.box(ua + 0.15, D_SHOP - 1.05, 1.05, ub - 0.15, D_SHOP - 0.35, 1.1, lin('#d9d4c8'), R_POLI)
    M.box(ua + wd * 0.5, D_SHOP - 0.8, 1.1, ua + wd * 0.5 + 0.55, D_SHOP - 0.5, 1.5, P.acier, R_METAL); M.box(ua + wd * 0.5 + 0.05, D_SHOP - 0.78, 1.5, ua + wd * 0.5 + 0.5, D_SHOP - 0.52, 1.55, P.noir, R_METAL)
    for k in range(int(wd / 0.55) - 1): M.cyl(ua + 0.4 + 0.55 * k, D_SHOP - 1.55, 0, 0.7, 0.18, p[3], R_MAT, n=12, r1=0.0 + 0.18); M.cyl(ua + 0.4 + 0.55 * k, D_SHOP - 1.55, 0.68, 0.74, 0.19, p[2], R_MAT2, n=12)
    for k in range(3):
        u = ua + wd * (0.2 + 0.3 * k); M.cyl(u, 2.0, 1.5, 3.2, 0.008, P.noir, R_MAT, n=5); L.cyl(u, 2.0, 2.2, 2.4, 0.13, P.chaud2, EM(3.5), n=12, r1=0.05)
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 1.2): rayon(env, 0.1, D_SHOP - 1.6, 0.2, 2.0, 0.3, 4, p)
    table_ronde(env, ua + wd * 0.3, 1.5, 0.35, 0.75, p[1], p[1]); chaise_bistro(env, ua + wd * 0.3 - 0.5, 1.5, 90); chaise_bistro(env, ua + wd * 0.3 + 0.5, 1.5, -90)


def theme_jeux(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        L.box(0.2, -0.05, 0.6, 2.0, 0.0, 2.2, lin('#7a4bd6'), EM(2.6)); L.box(2.1, -0.05, 0.6, 3.6, 0.0, 2.2, lin('#27b3a5'), EM(2.6))
        L.box(0.1, -0.03, 0.2, D_SHOP - 1.3, 0.0, 0.26, lin('#e04a82'), EM(3.0)); L.box(0.1, -0.03, 2.4, D_SHOP - 1.3, 0.0, 2.46, lin('#27b3a5'), EM(3.0))
    with place(env, ua, D_SHOP, 0):
        L.box(0.3, -0.05, 0.7, wd - 0.3, 0.0, 2.2, lin('#3d6bff'), EM(2.0)); L.box(0.2, -0.05, 0.1, wd - 0.2, 0.0, 0.15, lin('#e04a82'), EM(3.2))
    for k, u in enumerate((ua + wd * 0.3, ua + wd * 0.65)):
        with place(env, u, 2.0 + 0.3 * k, 180):
            M.box(-0.3, -0.3, 0.0, 0.3, 0.3, 0.42, P.noir, R_MAT); M.box(-0.3, -0.3, 0.42, 0.3, -0.2, 1.25, P.noir, R_MAT); M.box(-0.3, -0.31, 0.7, 0.3, -0.29, 0.76, p[1], EM(3.0))
    for k in range(3): M.box(ua + wd * 0.2 + k * 0.7, 3.0, 0, ua + wd * 0.2 + k * 0.7 + 0.55, 3.45, 0.7, p[0], R_MAT); L.box(ua + wd * 0.2 + k * 0.7 + 0.04, 3.0 - 0.0, 0.7, ua + wd * 0.2 + k * 0.7 + 0.5, 3.02, 1.1, [p[1], p[2], p[3]][k], EM(2.4))


def theme_fleurs(env, c):
    ua, ub, wd, p, vis, M = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M
    def seau(u, d, z, r, n=8):
        M.cyl(u, d, z, z + 0.32, r, lin('#aeb6ba'), R_METAL, n=12, r1=r * 1.15)
        for q in range(n):
            a = env.rnd.random() * 6.28; rr = r * 0.8 * env.rnd.random(); M.cyl(u + rr * math.cos(a), d + rr * math.sin(a), z + 0.3, z + 0.55, 0.006, P.vert3, R_MAT, n=4)
            fleur(env, u + rr * math.cos(a), d + rr * math.sin(a), z + 0.6 + 0.05 * env.rnd.random(), 0.05 + 0.02 * env.rnd.random(), rng_col(env, p))
    for k in range(3):   # gradins de seaux
        for q in range(4 - k): seau(ua + 0.5 + q * 0.55 + k * 0.28, 1.0 + k * 0.7, 0.0 + 0.0 + k * 0.0, 0.17)
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1):
        for k in range(10): fleur(env, 0.25 + 0.38 * k, -0.2, 0.7 + 0.02 * (k % 3), 0.09, rng_col(env, p)); M.box(0.15 + 0.38 * k, -0.28, 0.3, 0.4 + 0.38 * k, -0.02, 0.38, P.bois, R_MAT)
    for k in range(4):
        u = ua + wd * 0.22 + k * 0.5; M.cyl(u, 3.0, 0, 0.28, 0.16, lin('#c4743c'), R_MAT, n=10, r1=0.2); env.F.ellipsoid((u, 3.0, 0.7), 0.28, 0.28, 0.4, [P.vert1, P.vert2, P.vert3, P.vert4][k], R_MAT2, n=8, m=5)


def theme_resto(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    for k in range(3):
        u = ua + wd * (0.25 + 0.3 * k); d = 1.5 + 0.9 * (k % 2)
        table_ronde(env, u, d, 0.4, 0.75, p[1], p[1]); M.cyl(u, d, 0.75, 0.76, 0.42, lin('#f4efe4'), R_MAT2, n=20)
        for q in range(2): chaise_bistro(env, u + (0.58 if q else -0.58), d, -90 if q else 90, p[0])
        M.cyl(u, d, 0.76, 0.86, 0.03, lin('#9bbf8a'), R_MAT, n=6)
        L.cyl(u, d, 2.2, 2.4, 0.12, P.chaud2, EM(3.5), n=12, r1=0.05); M.cyl(u, d, 2.4, 3.3, 0.006, P.noir, R_MAT, n=4)
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): M.box(0.1, -0.5, 0.0, D_SHOP - 1.3, 0.0, 0.45, p[2], R_MAT2); M.box(0.1, -0.05, 0.45, D_SHOP - 1.3, 0.0, 1.2, P.bois_f, R_MAT)
    M.box(ua + 0.3, D_SHOP - 0.8, 0, ub - 0.3, D_SHOP - 0.3, 1.05, P.bois_f, R_MAT); M.box(ua + 0.25, D_SHOP - 0.85, 1.05, ub - 0.25, D_SHOP - 0.25, 1.09, lin('#cfc7b8'), R_POLI)


def theme_enfants(env, c):
    ua, ub, wd, p, vis, M, L = c['ua'], c['ub'], c['wd'], c['p'], c['vis'], env.M, env.L
    with pv(env, ua, ub, vis, 1.0, D_SHOP - 0.1): rayon(env, 0.1, D_SHOP - 1.3, 0.2, 2.1, 0.4, 5, p)
    with place(env, ua, D_SHOP, 0): rayon(env, 0.2, wd - 0.2, 0.2, 2.0, 0.4, 4, p)
    for k in range(14):   # cubes empilés et ballons
        u = ua + 0.4 + env.rnd.random() * (wd - 0.8); d = 0.9 + env.rnd.random() * 2.0; s_ = 0.12 + 0.1 * env.rnd.random()
        M.box(u, d, 0, u + s_, d + s_, s_, rng_col(env, p), R_MAT2)
    for k in range(5):
        u = ua + wd * (0.15 + 0.17 * k); M.cyl(u, 1.0, 0.0, 1.35, 0.004, P.noir, R_MAT, n=4); fleur(env, u, 1.0, 1.5, 0.15, rng_col(env, p))
    M.cyl(ua + wd * 0.6, 2.6, 0, 0.7, 0.3, p[2], R_MAT2, n=14, r1=0.18); env.F.ellipsoid((ua + wd * 0.6, 2.6, 0.95), 0.22, 0.22, 0.22, lin('#b88a5c'), R_MAT2, n=10, m=6)
    env.F.ellipsoid((ua + wd * 0.6 - 0.14, 2.6, 1.14), 0.08, 0.06, 0.08, lin('#b88a5c'), R_MAT2, n=6, m=4); env.F.ellipsoid((ua + wd * 0.6 + 0.14, 2.6, 1.14), 0.08, 0.06, 0.08, lin('#b88a5c'), R_MAT2, n=6, m=4)


# ------------------------------------------------------------------ escalators, ascenseur, fontaine, arbres, mobilier
def construire_escalators(env):
    S, G, M, L = env.S, env.G, env.M, env.L
    xb, xt = ESX * E, D * E; n = 26; dx = (xb - xt) / n; dz = Z1 / n
    zline = lambda x: Z1 * (x - xb) / (xt - xb)
    for k, (y0, y1) in enumerate(ESY):
        ya, yb = -y1 * E, -y0 * E
        for i in range(n):   # marches : de l'étage (x = xt) vers le bas
            x0 = xt + i * dx; zt_ = Z1 - i * dz
            S.box(x0, ya + 0.04, zt_ - 0.20, x0 + dx, yb - 0.04, zt_ - 0.02, lin('#2c3036'), (0.5, 0.6, 0))
            for q in range(5):   # nervures de la contremarche et du palier
                yy = ya + 0.08 + q * (yb - ya - 0.16) / 5
                S.box(x0 + 0.01, yy, zt_ - 0.02, x0 + dx - 0.01, yy + 0.012, zt_, lin('#b7bcc4'), (0.35, 1.0, 0))
            S.box(x0, ya + 0.04, zt_ - 0.02, x0 + dx, ya + 0.075, zt_ + 0.001, lin('#e8c33a'), (0.5, 0, 0)); S.box(x0, yb - 0.075, zt_ - 0.02, x0 + dx, yb - 0.04, zt_ + 0.001, lin('#e8c33a'), (0.5, 0, 0))
        xc = xb + (xt - xb) * 0.65 / Z1 * 1.0
        for yy_, side in ((ya, -1), (yb, 1)):
            ysk = yy_ + (0.0 if side == -1 else -0.0)
            pts = [(xt, ysk, Z1 + 0.04), (xb, ysk, 0.04), (xb, ysk, 0.0), (xc, ysk, 0.0), (xt, ysk, Z1 - 0.65)]
            S.poly([p for p in pts] if side == 1 else pts[::-1], lin('#9aa0a8'), (0.35, 1.0, 0))
            # verre du garde-corps + main courante
            a = (xb, ysk, zline(xb) + 0.1); b = (xt, ysk, zline(xt) + 0.1)
            env.Gv.poly([a, b, (b[0], b[1], b[2] + 0.88), (a[0], a[1], a[2] + 0.88)], (1, 1, 1))
            S.capsule((a[0], ysk, a[2] + 0.95), (b[0], ysk, b[2] + 0.95), 0.04, 0.04, lin('#15171b'), (0.55, 0, 0), n=8)
            S.capsule((a[0], ysk, a[2] + 0.06), (b[0], ysk, b[2] + 0.06), 0.03, 0.03, P.acier, R_METAL, n=6)
        for q in range(0, 7):   # poteaux de verre
            t = q / 6; x = xb + (xt - xb) * t
            for yy_ in (ya, yb): S.box(x - 0.02, yy_ - 0.02, zline(x) + 0.05, x + 0.02, yy_ + 0.02, zline(x) + 0.98, P.acier, R_METAL)
    S.box(xb - 0.35, -ESY[1][1] * E - 0.05, 0, xb, -ESY[0][0] * E + 0.05, 0.04, lin('#a8adb5'), (0.3, 1, 0))   # plaque de peigne du bas
    S.box(xt - 0.02, -ESY[1][1] * E - 0.05, Z1, xt + 0.3, -ESY[0][0] * E + 0.05, Z1 + 0.03, lin('#a8adb5'), (0.3, 1, 0))
    for yy_ in (-ESY[0][0] * E - 0.05, -ESY[1][1] * E + 0.05, -(ESY[0][1] + ESY[1][0]) / 2 * E):   # montants de tête
        for x in (xb, xt): S.box(x - 0.04, yy_ - 0.04, zline(x), x + 0.04, yy_ + 0.04, zline(x) + 1.05, lin('#15171b'), (0.5, 0, 0))


def construire_ascenseur(env):
    S, G, M, L = env.S, env.G, env.M, env.L
    cx, cy = 2.6 * E, -2.6 * E; r = 0.68; top = ZT - 0.3
    G.cyl(cx, cy, 0.0, top, r, (1, 1, 1), n=24, caps=False)
    for k in range(8):
        a = k * math.pi / 4; S.box(cx + r * math.cos(a) - 0.03, cy + r * math.sin(a) - 0.03, 0, cx + r * math.cos(a) + 0.03, cy + r * math.sin(a) + 0.03, top, P.acier, R_METAL)
    for z in (0.0, Z1 - 0.08, top - 0.1): S.cyl(cx, cy, z, z + 0.1, r + 0.05, P.acier, R_METAL, n=24)
    S.box(cx - r - 0.1, cy - r - 0.1, top, cx + r + 0.1, cy + r + 0.1, top + 0.35, P.laiton, R_METAL)
    z = 2.3   # cabine
    M.cyl(cx, cy, z, z + 0.07, r - 0.12, lin('#cfc9bb'), R_MAT, n=20); M.cyl(cx, cy, z + 2.35, z + 2.42, r - 0.1, lin('#d8d3c6'), R_MAT, n=20); L.cyl(cx, cy, z + 2.30, z + 2.35, r - 0.2, P.chaud2, EM(4), n=20)
    for k in range(6): a = k * math.pi / 3 + 0.3; M.box(cx + (r - 0.13) * math.cos(a) - 0.02, cy + (r - 0.13) * math.sin(a) - 0.02, z, cx + (r - 0.13) * math.cos(a) + 0.02, cy + (r - 0.13) * math.sin(a) + 0.02, z + 2.4, P.laiton, R_METAL)


def fontaine(env):
    S, M, W, L = env.S, env.M, env.W, env.L
    cx, cy = 11.6 * E, -6.4 * E
    ro = 1.75 * E   # rayon extérieur
    S.cyl(cx, cy, 0.0, 0.62, ro, P.marbre_b, (0.1, 0, 0), n=48); S.cyl(cx, cy, 0.62, 0.68, ro + 0.06, P.laiton, R_METAL, n=48)
    W.poly([(cx + (ro - 0.28) * math.cos(a), cy + (ro - 0.28) * math.sin(a), 0.5) for a in [i * 2 * math.pi / 48 for i in range(48)]], (1, 1, 1))
    S.cyl(cx, cy, 0.5, 0.505, ro - 0.28, lin('#6fa7b6'), (0.2, 0, 0), n=48, caps=False)
    S.cyl(cx, cy, 0.0, 1.05, 0.22, P.marbre_b, (0.15, 0, 0), n=16)
    S.cyl(cx, cy, 1.05, 1.22, 0.95, P.marbre_b, (0.12, 0, 0), n=32, r1=0.55); W.poly([(cx + 0.88 * math.cos(a), cy + 0.88 * math.sin(a), 1.2) for a in [i * 2 * math.pi / 32 for i in range(32)]], (1, 1, 1))
    S.cyl(cx, cy, 1.22, 1.9, 0.12, P.marbre_b, (0.15, 0, 0), n=12)
    S.cyl(cx, cy, 1.9, 2.0, 0.55, P.marbre_b, (0.12, 0, 0), n=28, r1=0.3); W.poly([(cx + 0.5 * math.cos(a), cy + 0.5 * math.sin(a), 1.98) for a in [i * 2 * math.pi / 28 for i in range(28)]], (1, 1, 1))
    S.cyl(cx, cy, 2.0, 2.45, 0.05, P.laiton, R_METAL, n=10)
    jet = lin('#e4f4fb')
    L.cyl(cx, cy, 2.45, 3.3, 0.035, jet, EM(0.8), n=8, r1=0.012)
    for k in range(10):   # nappes d'eau : arcs paraboliques du bol haut vers le bol médian
        a = k * math.pi / 5
        for s_ in range(9):
            t0, t1 = s_ / 9, (s_ + 1) / 9
            f = lambda t: (cx + (0.45 + 0.5 * t) * math.cos(a), cy + (0.45 + 0.5 * t) * math.sin(a), 2.05 + 0.55 * math.sin(math.pi * t * 0.95) - 0.85 * t * t * 0.9)
            L.capsule(f(t0), f(t1), 0.018, 0.018, jet, EM(0.6), n=5)
    for k in range(16):   # petits jets du bassin
        a = k * math.pi / 8; rr = ro - 0.55
        for s_ in range(6):
            f = lambda t: (cx + (rr - 0.35 * t) * math.cos(a), cy + (rr - 0.35 * t) * math.sin(a), 0.5 + 0.95 * math.sin(math.pi * t))
            L.capsule(f(s_ / 6), f((s_ + 1) / 6), 0.012, 0.012, jet, EM(0.6), n=5)


def arbre(env, hx, hy, taille=1.0, plan=1.0, seed=0):
    """arbre d'intérieur dans une jardinière de marbre : tronc, branches, couronne de grosses touffes (bruit radial, dégradé de vert)."""
    S, M, F = env.S, env.M, env.F; rnd = random.Random(1000 + seed)
    cx, cy = hx * E, -hy * E; w = 0.62 * plan
    M.box(cx - w, cy - w, 0, cx + w, cy + w, 0.55, lin('#e4dccb'), R_POLI); M.box(cx - w - 0.04, cy - w - 0.04, 0.55, cx + w + 0.04, cy + w + 0.04, 0.62, P.laiton, R_METAL)
    M.box(cx - w + 0.05, cy - w + 0.05, 0.55, cx + w - 0.05, cy + w - 0.05, 0.60, lin('#4a3a2a'), R_MAT2)
    M.cyl(cx, cy, 0.6, 2.4 * taille, 0.10 * taille, lin('#6a4a2d'), R_MAT2, n=9, r1=0.06 * taille)
    base = [lin('#2f6a3b'), lin('#3f7d45'), lin('#5a9552'), lin('#7cae5a')]
    for k in range(46):
        a = rnd.random() * 6.283; r = (0.12 + 0.95 * rnd.random() ** 0.8) * taille; z = (2.15 + 1.9 * rnd.random() + 0.5 * (1 - r / taille)) * taille; rr = (0.20 + 0.18 * rnd.random()) * taille
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        if k < 9: M.capsule((cx, cy, 1.9 * taille), (px, py, z - 0.15), 0.04 * taille, 0.022 * taille, lin('#6a4a2d'), R_MAT2, n=5)
        t_ = min(1.0, max(0.0, (z / taille - 2.2) / 2.0))
        F.ellipsoid((px, py, z), rr, rr, rr * 0.75, base[1], (0.8, 0, 0), n=9, m=6, jit=0.5, rnd=rnd, cols=[mix(mix(base[0], base[1], t_), mix(base[2], base[3], t_), j / 5) for j in range(5)])


def banc(env, hx, hy, rot):
    cx, cy = hx * E, -hy * E
    with place(env, cx, cy, rot):
        M, S = env.M, env.S
        for q in range(5): M.box(-0.8, -0.22 + q * 0.09, 0.44, 0.8, -0.15 + q * 0.09, 0.47, P.chene, R_MAT)
        for q in range(4): M.box(-0.8, 0.22, 0.58 + q * 0.09, 0.8, 0.245, 0.65 + q * 0.09, P.chene, R_MAT)
        for ux in (-0.7, 0.7): M.box(ux - 0.03, -0.24, 0, ux + 0.03, 0.26, 0.45, P.anthracite, R_METAL); M.box(ux - 0.03, 0.2, 0.45, ux + 0.03, 0.26, 0.98, P.anthracite, R_METAL)


def parasol(env, cx, cy, r, cols, z=2.6):
    M = env.M
    M.cyl(cx, cy, 0, z, 0.025, P.acier, R_METAL, n=8)
    n = 8
    for k in range(n):
        a0, a1 = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
        M.poly([(cx, cy, z + 0.38), (cx + r * math.cos(a0), cy + r * math.sin(a0), z), (cx + r * math.cos(a1), cy + r * math.sin(a1), z)], cols[k % len(cols)], R_MAT2)
        M.poly([(cx + r * math.cos(a0), cy + r * math.sin(a0), z), (cx + r * math.cos((a0 + a1) / 2), cy + r * math.sin((a0 + a1) / 2), z - 0.1), (cx + r * math.cos(a1), cy + r * math.sin(a1), z)], cols[k % len(cols)], R_MAT2)


def terrasse(env):
    cols = [lin('#c24a3a'), lin('#f1ece0')]; bleu = [lin('#2f6f9f'), lin('#f1ece0')]; vert = [lin('#3a8a63'), lin('#f1ece0')]
    for k, (hx, hy, c) in enumerate(((16.0, 7.5, cols), (18.4, 6.6, bleu), (15.6, 10.2, vert), (18.0, 9.0, bleu))):
        cx, cy = hx * E, -hy * E
        table_ronde(env, cx, cy, 0.42, 0.74, P.marbre_b, P.marbre_b)
        for q in range(2): chaise_bistro(env, cx + (0.62 if q else -0.62), cy, -90 if q else 90, P.bois_f)
        parasol(env, cx, cy, 1.3, c)
        env.M.cyl(cx + 0.1, cy, 0.74, 0.76, 0.05, lin('#f1ece0'), R_MAT2, n=8); env.M.cyl(cx - 0.12, cy + 0.05, 0.74, 0.88, 0.025, lin('#3f7d45'), R_MAT2, n=6)


def kiosque(env, hx, hy, col, rot=0):
    cx, cy = hx * E, -hy * E; M, S, L, G = env.M, env.S, env.L, env.G
    n = 8; R = 1.35
    M.cyl(cx, cy, 0, 0.12, R + 0.05, P.marbre_n, R_POLI, n=n)
    for k in range(n):
        a0, a1 = k * 2 * math.pi / n + math.pi / n, (k + 1) * 2 * math.pi / n + math.pi / n
        p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0)); p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1))
        if k in (0, 4):   # côtés ouverts : comptoir de service
            M.poly([(p0[0], p0[1], 0.12), (p1[0], p1[1], 0.12), (p1[0], p1[1], 1.05), (p0[0], p0[1], 1.05)], P.bois, R_MAT)
            M.poly([(p0[0], p0[1], 1.05), (p1[0], p1[1], 1.05), (p1[0] * 1.0 + (p1[0] - cx) * 0.06, p1[1] + (p1[1] - cy) * 0.06, 1.05), (p0[0] + (p0[0] - cx) * 0.06, p0[1] + (p0[1] - cy) * 0.06, 1.05)], lin('#d9d4c8'), R_POLI)
        else:
            M.poly([(p0[0], p0[1], 0.12), (p1[0], p1[1], 0.12), (p1[0], p1[1], 2.35), (p0[0], p0[1], 2.35)], col, R_MAT)
            G.poly([(p0[0], p0[1], 1.05), (p1[0], p1[1], 1.05), (p1[0], p1[1], 2.35), (p0[0], p0[1], 2.35)], (1, 1, 1)) if k in (2, 6) else None
        M.cyl(p0[0], p0[1], 0.12, 2.4, 0.04, P.laiton, R_METAL, n=6)
    for k in range(n):   # toit pointu rayé
        a0, a1 = k * 2 * math.pi / n + math.pi / n, (k + 1) * 2 * math.pi / n + math.pi / n
        M.poly([(cx, cy, 3.1), (cx + (R + 0.35) * math.cos(a0), cy + (R + 0.35) * math.sin(a0), 2.4), (cx + (R + 0.35) * math.cos(a1), cy + (R + 0.35) * math.sin(a1), 2.4)], [lin('#f1ece0'), col][k % 2], R_MAT2)
    L.cyl(cx, cy, 2.36, 2.42, R, P.chaud2, EM(2.4), n=n, caps=False)
    M.cyl(cx, cy, 3.1, 3.5, 0.02, P.laiton, R_METAL, n=6)


def chariot(env, hx, hy, rot):
    """chariot-kiosque de fleurs et de cadeaux : plateau, seaux de fleurs, auvent rayé."""
    cx, cy = hx * E, -hy * E
    with place(env, cx, cy, rot):
        M, F, L = env.M, env.F, env.L
        M.box(-0.9, -0.45, 0.35, 0.9, 0.45, 0.95, P.bois, R_MAT); M.box(-0.95, -0.5, 0.95, 0.95, 0.5, 0.99, lin('#e9e4d8'), R_POLI)
        for sx in (-0.8, 0.8):
            for sy in (-0.35, 0.35): M.cyl(sx, sy, 0.0, 0.35, 0.05, P.anthracite, R_METAL, n=8)
            M.cyl(sx, -0.1, 0.0, 0.1, 0.17, P.anthracite, R_METAL, n=12)
        rnd = random.Random(55)
        for k in range(7):
            u = -0.78 + k * 0.26; M.cyl(u, 0.0, 0.99, 1.2, 0.09, lin('#b0b7bb'), R_METAL, n=10, r1=0.11)
            for q in range(5): fleur(env, u + (rnd.random() - 0.5) * 0.12, (rnd.random() - 0.5) * 0.12, 1.25 + 0.06 * rnd.random(), 0.045, [lin('#d9486a'), lin('#f2b84b'), lin('#9a62c9'), lin('#f4efe6'), lin('#e7743c')][(k + q) % 5])
        for sx in (-0.92, 0.92): M.cyl(sx, 0.45, 0.99, 2.3, 0.02, P.laiton, R_METAL, n=6)
        for k in range(6):
            u0 = -1.0 + k * 0.34; M.poly([(u0, -0.55, 2.3), (u0 + 0.34, -0.55, 2.3), (u0 + 0.34, 0.5, 2.55), (u0, 0.5, 2.55)], [lin('#c24a3a'), lin('#f1ece0')][k % 2], R_MAT2)
            M.poly([(u0, -0.55, 2.3), (u0 + 0.34, -0.55, 2.3), (u0 + 0.34, -0.55, 2.18), (u0, -0.55, 2.18)], [lin('#c24a3a'), lin('#f1ece0')][k % 2], R_MAT2)
        L.box(-0.9, 0.46, 2.05, 0.9, 0.48, 2.12, P.chaud2, EM(3))


def totem(env, hx, hy, rot, cols):
    cx, cy = hx * E, -hy * E
    with place(env, cx, cy, rot):
        S, L = env.S, env.L
        S.box(-0.30, -0.08, 0, 0.30, 0.08, 0.12, P.anthracite, R_METAL); S.box(-0.05, -0.04, 0.12, 0.05, 0.04, 2.2, P.anthracite, R_METAL)
        S.box(-0.42, -0.07, 1.5, 0.42, 0.07, 2.35, P.anthracite, R_METAL)
        for k, c in enumerate(cols):   # panneaux directionnels : bandes lumineuses + pictogrammes (flèche, bonhomme, escalier)
            z0 = 1.56 + k * 0.28
            L.box(-0.38, -0.075, z0, 0.38, -0.07, z0 + 0.24, c, EM(1.6)); L.box(-0.38, 0.07, z0, 0.38, 0.075, z0 + 0.24, c, EM(1.6))
            for sgn, yy in ((-1, -0.078), (1, 0.078)):
                blanc = lin('#f6f4ee')
                L.poly([(0.30 * sgn, yy, z0 + 0.12), (0.16 * sgn, yy, z0 + 0.21), (0.16 * sgn, yy, z0 + 0.03)], blanc, EM(0.0))
                L.box(-0.28, yy - 0.001, z0 + 0.10, 0.17 * sgn if sgn > 0 else 0.28, yy + 0.001, z0 + 0.14, blanc, EM(0.0))



# ------------------------------------------------------------------ humains procéduraux (1,75 m = 59 px) : capsules effilées, vêtements, poses variées
PEAUX = [lin(c) for c in ('#f0c9a8', '#e3b48b', '#c48e63', '#9a6a45', '#6e4a30', '#f4d6bc')]
CHEVEUX = [lin(c) for c in ('#1c1612', '#3a281b', '#5b3b24', '#8a6a3a', '#b9985a', '#6b6b6b', '#7a3a22')]
HAUTS = [lin(c) for c in ('#2f4a6b', '#9c4a37', '#e8e3d6', '#4b6b52', '#c9a24a', '#2b2f3a', '#6b4a7a', '#d98a6a', '#5b8aa8', '#a8a69c', '#7a8f56', '#b5524a')]
BAS = [lin(c) for c in ('#232a3a', '#3a3f4a', '#5a4a3a', '#1b1d22', '#6a7a96', '#8a7a62', '#2f3d2f', '#c9bfa8')]
CHAUSS = [lin(c) for c in ('#1b1b1f', '#3a2a1e', '#e8e4d8', '#7a2f2f', '#2a3a5a')]
SACS = [lin(c) for c in ('#d98a3a', '#3f8a6d', '#c24a5a', '#e8e0cf', '#3a6fb0', '#8a5ac9', '#1b1b1f', '#e0c24a')]


def vdir(a, b, c):
    """direction unitaire d'un segment de membre : a = élévation avant/arrière (rad, + = vers l'avant +Y), b = écart latéral (+ = vers +X), c inutilisé."""
    return Vector((math.sin(b) * math.cos(a), math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b)))


def humain(env, hx, hy, face_deg, pose='stand', h=1.75, z=0.0, rnd=None, **o):
    """Un humain à la case (hx, hy) du hall (z = niveau du sol en m), orienté face_deg (0 = vers +y du hall ... voir yaw), pose parmi POSES.
    o : peau, cheveux, coiffure ('court', 'long', 'chignon', 'queue', 'chauve'), haut, bas, robe, chaussures, sac ('cabas', 'main', 'dos', 'gobelet'), enfant, seat_h, phase, tete (rad)."""
    rnd = rnd or env.rnd; Hm = env.H; M = env.M
    enfant = o.get('enfant', False)
    k = h / 1.75
    skin = o.get('peau', PEAUX[rnd.randrange(len(PEAUX))]); hair = o.get('cheveux', CHEVEUX[rnd.randrange(len(CHEVEUX))])
    haut = o.get('haut', HAUTS[rnd.randrange(len(HAUTS))]); bas = o.get('bas', BAS[rnd.randrange(len(BAS))]); sho = o.get('chaussures', CHAUSS[rnd.randrange(len(CHAUSS))])
    style = o.get('coiffure', rnd.choice(['court', 'court', 'long', 'chignon', 'queue']))
    robe = o.get('robe', False); fem = style in ('long', 'chignon', 'queue')
    ph = o.get('phase', rnd.random() * 6.28)
    P_ = dict(lh=0, rh=0, lk=0, rk=0, ls=0, rs=0, le=0.15, re=0.15, lt=0.06, rt=0.06, lean=0.0, tete=o.get('tete', 0.0), bras_sac=None)
    hipz = 0.93 * k; seat = o.get('seat_h')
    if pose == 'marche':
        a = 0.46 * math.sin(ph); P_.update(lh=a, rh=-a, lk=max(0, -a) * 1.1 + 0.05, rk=max(0, a) * 1.1 + 0.05, ls=-a * 0.8, rs=a * 0.8, le=0.25, re=0.25, lean=0.05)
    elif pose == 'debout':
        P_.update(lh=0.03, rh=-0.03, ls=0.05, rs=-0.04, lt=0.08, rt=0.08)
    elif pose == 'vitrine':   # regarde et montre du doigt une vitrine
        P_.update(lh=0.05, rh=-0.05, rs=1.15, re=0.2, ls=0.1, lt=0.08, rt=0.25, lean=0.03)
    elif pose == 'discute':   # geste de la main à hauteur de poitrine
        P_.update(lh=0.04, rh=-0.08, rs=0.75, re=1.3, ls=0.2, le=0.5, lt=0.08, rt=0.2)
    elif pose == 'telephone':
        P_.update(lh=0.03, rh=-0.03, rs=1.1, re=1.9, ls=0.08, lt=0.08)
    elif pose == 'achete':    # sacs aux mains
        P_.update(lh=0.1, rh=-0.1, ls=0.12, rs=0.1, le=0.35, re=0.35, lt=0.14, rt=0.14)
    elif pose == 'assis':
        P_.update(lh=1.45, rh=1.45, lk=1.5, rk=1.5, ls=0.5, rs=0.5, le=1.2, re=1.2, lt=0.05, rt=0.05, lean=0.0)
        hipz = (seat or 0.46) + 0.10
    elif pose == 'main_enfant':
        P_.update(lh=0.2, rh=-0.2, lk=0.1, rk=0.1, ls=-0.15, rs=0.3, rt=0.9, re=0.1, lt=0.05)
    elif pose == 'escalier':   # debout sur la marche, une main sur la rampe
        P_.update(lh=0.04, rh=-0.04, rs=0.55, rt=0.35, re=0.25, ls=0.05)
    elif pose == 'regarde_bas':
        P_.update(lh=0.03, rh=-0.03, ls=0.55, rs=0.55, le=1.5, re=1.5, lt=0.05, rt=0.05, lean=0.12, tete=0.0)
    elif pose == 'appuye':   # accoudé à la rambarde
        P_.update(lh=0.05, rh=-0.05, ls=0.6, rs=0.6, le=1.2, re=1.2, lean=0.25, lt=0.0, rt=0.0)
    elif pose == 'court':
        a = 0.7 * math.sin(ph); P_.update(lh=a, rh=-a, lk=max(0, -a) * 1.4 + 0.1, rk=max(0, a) * 1.4 + 0.1, ls=-a, rs=a, le=1.2, re=1.2, lean=0.2)
    P_.update({q: o[q] for q in o if q in P_})
    X, Y = hx * E, -hy * E
    yaw = face_deg + 180.0   # cap 0 = vers +y du hall (vers l'avant de l'écran), 90 = vers +x du hall
    with place(env, X, Y, yaw, z):
        lean = P_['lean']; tl = Matrix.Rotation(lean, 4, 'X')
        def U(v):   # point du haut du corps incliné autour des hanches
            v = Vector(v) - Vector((0, 0, hipz)); return tuple(tl @ v + Vector((0, 0, hipz)))
        hw_ = 0.09 * k
        # jambes
        hipL, hipR = Vector((-hw_, 0, hipz)), Vector((hw_, 0, hipz))
        shin = 0.43 * k; thigh = 0.45 * k
        if enfant: thigh *= 1.0; shin *= 1.0
        for (hp, a_, b_, side) in ((hipL, P_['lh'], P_['lk'], -1), (hipR, P_['rh'], P_['rk'], 1)):
            kn = hp + vdir(a_, 0.03 * side, 0) * thigh; an = kn + vdir(a_ - b_, 0.0, 0) * shin
            leg_col = bas
            if robe and pose != 'assis': leg_col = skin if rnd.random() < 0.0 else bas
            Hm.capsule(tuple(hp), tuple(kn), 0.075 * k, 0.058 * k, leg_col, R_MAT2, n=7); Hm.capsule(tuple(kn), tuple(an), 0.056 * k, 0.040 * k, leg_col, R_MAT2, n=7)
            f0 = an + Vector((0, -0.03 * k, -0.045 * k)); f1 = an + Vector((0, 0.14 * k, -0.055 * k))
            if pose == 'assis': f1 = an + Vector((0, 0.13 * k, -0.05 * k))
            Hm.capsule(tuple(f0), tuple(f1), 0.045 * k, 0.037 * k, sho, (0.5, 0, 0), n=6)
        # bassin et torse (anneaux elliptiques, inclinés)
        rings = []
        for (zz, rx, ry) in ((0.86, 0.150, 0.100), (0.95, 0.165, 0.108), (1.06, 0.145, 0.098), (1.20, 0.152, 0.102), (1.34, 0.185, 0.113), (1.43, 0.195, 0.100), (1.50, 0.090, 0.075)):
            zz = (zz - 0.93) * k + hipz
            if fem: rx *= 0.93
            rings.append([U((rx * k * math.cos(t), ry * k * math.sin(t) - 0.005, zz)) for t in [i * 2 * math.pi / 10 for i in range(10)]])
        n_ = len(rings) - 1
        Hm.loft(rings, haut, R_MAT2, closed_ends=True, cols=[bas, bas, haut, haut, haut, haut][:n_])
        if robe:   # jupe / robe évasée
            ring_w = [U((0.150 * k * math.cos(t), 0.102 * k * math.sin(t), hipz + 0.10 * k)) for t in [i * 2 * math.pi / 10 for i in range(10)]]
            ring_h = [U((0.23 * k * math.cos(t), 0.16 * k * math.sin(t), hipz - 0.38 * k)) for t in [i * 2 * math.pi / 10 for i in range(10)]]
            Hm.loft([ring_w, ring_h], o.get('bas_robe', bas), R_MAT2, closed_ends=False)
        # cou, tête, cheveux
        Hm.capsule(U((0, 0, hipz + 0.57 * k)), U((0, 0.01 * k, hipz + 0.66 * k)), 0.042 * k, 0.040 * k, skin, R_MAT2, n=7)
        hr = 1.35 if enfant else 1.0
        ct = Vector(U((0, 0.015 * k, hipz + 0.78 * k * (1.0 if not enfant else 0.98))))
        ty = P_['tete']
        Hm.ellipsoid(tuple(ct), 0.086 * k * hr, 0.100 * k * hr, 0.113 * k * hr, skin, R_MAT2, n=12, m=8, rotz=ty)
        hs = 0.086 * k * hr
        if style == 'court':
            Hm.ellipsoid(tuple(ct + Vector((0, -0.012 * k, 0.012 * k))), hs * 1.08, 0.108 * k * hr, 0.112 * k * hr, hair, R_MAT2, n=12, m=8, rotz=ty)
            Hm.ellipsoid(tuple(ct + Vector((0, 0.045 * k * hr, -0.035 * k))), hs * 0.8, 0.07 * k * hr, 0.07 * k * hr, skin, R_MAT2, n=8, m=5)   # visage dégagé
        elif style == 'long':
            Hm.ellipsoid(tuple(ct + Vector((0, -0.016 * k, 0.014 * k))), hs * 1.1, 0.112 * k * hr, 0.115 * k * hr, hair, R_MAT2, n=12, m=8)
            Hm.capsule(tuple(ct + Vector((0, -0.07 * k, 0.0))), tuple(ct + Vector((0, -0.09 * k, -0.20 * k))), 0.075 * k * hr, 0.06 * k * hr, hair, R_MAT2, n=8)
            Hm.ellipsoid(tuple(ct + Vector((0, 0.045 * k * hr, -0.035 * k))), hs * 0.78, 0.07 * k * hr, 0.07 * k * hr, skin, R_MAT2, n=8, m=5)
        elif style == 'chignon':
            Hm.ellipsoid(tuple(ct + Vector((0, -0.012 * k, 0.012 * k))), hs * 1.08, 0.108 * k * hr, 0.112 * k * hr, hair, R_MAT2, n=12, m=8)
            Hm.ellipsoid(tuple(ct + Vector((0, -0.05 * k, 0.12 * k * hr))), 0.045 * k, 0.045 * k, 0.045 * k, hair, R_MAT2, n=8, m=5)
            Hm.ellipsoid(tuple(ct + Vector((0, 0.045 * k * hr, -0.035 * k))), hs * 0.8, 0.07 * k * hr, 0.07 * k * hr, skin, R_MAT2, n=8, m=5)
        elif style == 'queue':
            Hm.ellipsoid(tuple(ct + Vector((0, -0.012 * k, 0.012 * k))), hs * 1.08, 0.108 * k * hr, 0.112 * k * hr, hair, R_MAT2, n=12, m=8)
            Hm.capsule(tuple(ct + Vector((0, -0.09 * k, 0.04 * k))), tuple(ct + Vector((0, -0.14 * k, -0.12 * k))), 0.03 * k, 0.02 * k, hair, R_MAT2, n=6)
            Hm.ellipsoid(tuple(ct + Vector((0, 0.045 * k * hr, -0.035 * k))), hs * 0.8, 0.07 * k * hr, 0.07 * k * hr, skin, R_MAT2, n=8, m=5)
        # bras
        shz = hipz + 0.49 * k; sh_w = 0.205 * k; up = 0.29 * k; fo = 0.26 * k
        hands = {}
        for (sx, s_, e_, t_, side) in ((-1, P_['ls'], P_['le'], P_['lt'], 'l'), (1, P_['rs'], P_['re'], P_['rt'], 'r')):
            sp_ = Vector(U((sx * sh_w, 0, shz)))
            el = sp_ + vdir(s_, t_ * sx, 0) * up
            # direction de l'avant-bras : plus fléchie vers l'avant ; l'écart latéral diminue
            wr = el + vdir(s_ + e_, t_ * sx * 0.4, 0) * fo
            Hm.capsule(tuple(sp_), tuple(el), 0.047 * k, 0.038 * k, haut, R_MAT2, n=7); Hm.capsule(tuple(el), tuple(wr), 0.036 * k, 0.029 * k, skin if o.get('manches_courtes', True) else haut, R_MAT2, n=7)
            Hm.ellipsoid(tuple(wr + Vector((0, 0.02 * k, -0.04 * k))), 0.032 * k, 0.04 * k, 0.045 * k, skin, R_MAT2, n=7, m=5)
            hands[side] = wr + Vector((0, 0.02 * k, -0.05 * k))
        sac = o.get('sac')
        if sac == 'cabas':
            for side in ('l', 'r'):
                if o.get('sac_cote', 'lr') and side in o.get('sac_cote', 'lr'):
                    c = hands[side]; col = SACS[rnd.randrange(len(SACS))]
                    M.box(c.x - 0.11, c.y - 0.06, c.z - 0.34, c.x + 0.11, c.y + 0.06, c.z - 0.02, col, R_MAT2)
                    M.capsule((c.x, c.y, c.z - 0.01), (c.x, c.y, c.z - 0.015), 0.012, 0.012, col, R_MAT2, n=4)
        elif sac == 'main':
            c = hands['r']; M.box(c.x - 0.14, c.y - 0.05, c.z - 0.24, c.x + 0.14, c.y + 0.05, c.z - 0.02, SACS[rnd.randrange(len(SACS))], R_MAT2)
        elif sac == 'dos':
            Hm.ellipsoid(tuple(U((0, -0.13 * k, hipz + 0.38 * k))), 0.14 * k, 0.07 * k, 0.19 * k, SACS[rnd.randrange(len(SACS))], R_MAT2, n=8, m=5)
        elif sac == 'gobelet':
            c = hands['r']; Hm.capsule((c.x, c.y + 0.02, c.z - 0.02), (c.x, c.y + 0.02, c.z + 0.10), 0.036, 0.032, lin('#f1ece0'), R_MAT2, n=7)
        elif sac == 'telephone':
            pass
    return True


# (x, y, cap, pose, options) en cases du hall ; cap : 0 = vers +y (avant de l'écran), 90 = vers +x ; galerie=True : sur la coursive haute
FOULE = [
    # --- devant les vitrines du rez-de-chaussée (face au mur)
    (4.3, 1.05, 178, 'vitrine', dict(sac='main')), (7.2, 1.0, 190, 'debout'), (10.4, 1.05, 170, 'regarde_bas'), (12.9, 1.0, 185, 'achete', dict(sac='cabas')),
    (15.6, 1.0, 172, 'vitrine'), (18.0, 1.05, 190, 'telephone'), (20.7, 1.0, 175, 'achete', dict(sac='cabas', sac_cote='r')), (0.85, 4.4, 268, 'vitrine', dict(sac='main')),
    # --- groupes qui discutent
    (7.7, 3.75, 90, 'discute', dict(sac='gobelet')), (8.55, 3.75, 270, 'discute'), (3.6, 3.9, 60, 'discute'), (4.3, 4.3, 240, 'discute', dict(sac='main')),
    (9.2, 4.9, 300, 'discute'), (9.8, 5.4, 120, 'discute', dict(sac='cabas')),
    # --- promeneurs (axes de circulation)
    (5.2, 3.4, 90, 'marche', dict(sac='cabas')), (10.6, 3.3, 80, 'marche'), (17.6, 2.5, 270, 'marche', dict(sac='dos')), (5.8, 5.4, 40, 'marche', dict(sac='gobelet')),
    (2.2, 7.8, 10, 'marche'), (8.0, 4.6, 10, 'marche', dict(sac='dos')), (11.2, 9.5, 195, 'marche'), (12.2, 4.3, 340, 'marche', dict(robe=True, coiffure='long')),
    (13.9, 5.6, 300, 'marche', dict(sac='gobelet')), (19.0, 3.7, 250, 'marche', dict(sac='cabas')), (9.8, 8.6, 160, 'marche', dict(robe=True)),
    # --- familles et enfants
    (11.8, 9.0, 195, 'main_enfant', dict(h=1.72)), (12.25, 9.05, 195, 'main_enfant', dict(enfant=True, coiffure='queue')),
    (7.0, 7.7, 120, 'court', dict(enfant=True, coiffure='court')), (18.0, 2.2, 90, 'court', dict(enfant=True, coiffure='court')),
    # --- assis (café en terrasse et bancs)
    (15.38, 7.5, 90, 'assis', dict(seat_h=0.46, sac='gobelet')), (16.62, 7.5, 270, 'assis', dict(seat_h=0.46, coiffure='long')),
    (17.78, 6.6, 90, 'assis', dict(seat_h=0.46)), (19.02, 6.6, 270, 'assis', dict(seat_h=0.46, coiffure='chignon')),
    (14.98, 10.2, 90, 'assis', dict(seat_h=0.46, sac='gobelet')), (17.38, 9.0, 90, 'assis', dict(seat_h=0.46)), (18.62, 9.0, 270, 'assis', dict(seat_h=0.46, coiffure='queue')),
    (8.3, 2.78, 0, 'assis', dict(seat_h=0.45, sac='cabas', sac_cote='l')), (18.5, 2.78, 0, 'assis', dict(seat_h=0.45, coiffure='long')), (2.8, 5.5, 90, 'assis', dict(seat_h=0.45)),
    # --- galerie haute
    (3.6, 0.78, 178, 'vitrine', dict(galerie=True)), (6.6, 0.65, 90, 'marche', dict(galerie=True, sac='cabas')), (9.6, 0.8, 90, 'marche', dict(galerie=True)), (11.4, 0.7, 185, 'debout', dict(galerie=True)),
    (14.6, 0.85, 270, 'marche', dict(galerie=True, sac='dos')), (16.5, 0.65, 175, 'telephone', dict(galerie=True)), (19.1, 0.8, 90, 'marche', dict(galerie=True)), (20.9, 0.75, 180, 'vitrine', dict(galerie=True)),
    (7.6, 1.12, 0, 'appuye', dict(galerie=True)), (12.9, 1.12, 0, 'appuye', dict(galerie=True, sac='gobelet')), (17.9, 1.1, 0, 'appuye', dict(galerie=True, coiffure='long')),
    (0.72, 3.8, 270, 'vitrine', dict(galerie=True)), (0.7, 6.6, 0, 'marche', dict(galerie=True, sac='cabas')), (0.8, 8.1, 270, 'debout', dict(galerie=True)),
]


def riders(env, rnd):
    """voyageurs debout sur les marches des deux escalators (z suit la pente)."""
    xb, xt = ESX * E, D * E
    for (lane, x, cap, kw) in ((0, 6.7, 270, dict(sac='cabas')), (0, 3.9, 270, {}), (1, 3.4, 90, dict(sac='dos')), (1, 5.8, 90, dict(coiffure='chignon', robe=True))):
        y = sum(ESY[lane]) / 2; zz = Z1 * (x * E - xb) / (xt - xb)
        humain(env, x, y, cap, 'escalier', h=1.62 + 0.28 * rnd.random(), z=zz, rnd=rnd, **kw)


def foule(env, avec_foule=True):
    """la foule : (x, y, cap, pose, taille, options) ; cap en degrés (0 = vers +y du hall, 90 = vers +x du hall) ; z = niveau (0 ou galerie)."""
    if not avec_foule: return
    rnd = random.Random(424242)
    for e in FOULE:
        x, y, cap, pose = e[:4]; o = dict(e[4]) if len(e) > 4 else {}
        z = Z1 if o.pop('galerie', False) else 0.0
        hgt = o.pop('h', 1.60 + 0.30 * rnd.random() if not o.get('enfant') else 1.12)
        if o.get('assis_sur') is not None: o['seat_h'] = o.pop('assis_sur')
        humain(env, x, y, cap, pose, h=hgt, z=z, rnd=rnd, **o)
    riders(env, rnd)


def mat_ecran():
    if 'ecran' in _mats: return _mats['ecran']
    m = bpy.data.materials.new('ecran'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.35
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 2.0
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (*lin('#16324f'), 1); e[1].color = (*lin('#e9f4f5'), 1)
    e.new(0.55).color = (*lin('#2f8fa8'), 1)
    nt.links.new(tc.outputs['Generated'], wv.inputs['Vector']); nt.links.new(wv.outputs['Color'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    _mats['ecran'] = m
    return m


def mur_gauche_decor(env):
    """mur de gauche : mur végétal derrière les escaliers mécaniques et grand écran au-dessus (repère local du mur de gauche)."""
    S, F = env.S, env.F; rnd = random.Random(77)
    for mb in env.mbs(): mb.push(T_L)
    u0, u1 = 6.2 * E, 11.6 * E; zt = zm(116)
    S.box(u0, -0.16, 0.0, u1, 0.0, zt, lin('#3d4a35'), R_MAT2)
    S.box(u0 - 0.1, -0.2, 0, u0, 0.0, zt + 0.05, P.pierre, R_MAT); S.box(u1, -0.2, 0, u1 + 0.1, 0.0, zt + 0.05, P.pierre, R_MAT); S.box(u0 - 0.1, -0.2, zt, u1 + 0.1, 0.0, zt + 0.08, P.laiton, R_METAL)
    pal_ = [lin('#2f6a3b'), lin('#3f7d45'), lin('#5a9552'), lin('#7cae5a'), lin('#4f8a4a'), lin('#2a5c34')]
    for k in range(430):
        u = u0 + 0.05 + rnd.random() * (u1 - u0 - 0.1); z = 0.05 + rnd.random() * (zt - 0.1); r = 0.10 + 0.12 * rnd.random()
        F.ellipsoid((u, -0.12 - 0.10 * rnd.random(), z), r * 1.1, r * 0.55, r * 0.8, pal_[rnd.randrange(6)], (0.75, 0, 0), n=6, m=4, jit=0.3, rnd=rnd)
    for k in range(7):   # trois lianes et fleurs pâles
        u = u0 + 0.3 + rnd.random() * (u1 - u0 - 0.6); z = 0.2 + rnd.random() * (zt - 0.4)
        F.ellipsoid((u, -0.22, z), 0.05, 0.04, 0.05, lin('#f2e9d0'), (0.6, 0, 0), n=6, m=4)
    # grand écran : cadre noir, image (vidéo générique), reflet lumineux
    a, b = 9.0 * E, 11.7 * E; z0, z1 = zm(190), zm(288)
    S.box(a - 0.1, -0.22, z0 - 0.1, b + 0.1, -0.05, z1 + 0.1, P.noir, R_METAL, skip=('-y',))
    sc = MB('ecran'); sc.push(T_L); sc.poly([(a, -0.225, z0), (b, -0.225, z0), (b, -0.225, z1), (a, -0.225, z1)], (1, 1, 1)); sc.pop()
    env.ecran = sc
    for mb in env.mbs(): mb.pop()


def assembler(a, avec_foule=True, ferme=False):
    env = Env(a); env.ecran = None
    construire_sol(env); construire_murs(env); construire_galerie(env); construire_verriere(env)
    for i, s in enumerate(TOUS):
        facade(env, i, s, ferme)
        if not ferme: interieur(env, i, s, THEME_DE[i])
    mur_gauche_decor(env); construire_escalators(env); construire_ascenseur(env); fontaine(env)
    for (x, y, t, p_) in ((6.3, 4.3, 1.0, 1.0), (3.0, 7.0, 0.8, 0.9), (19.6, 3.4, 0.95, 1.0), (12.6, 10.6, 0.9, 0.95)):
        arbre(env, x, y, t, p_, seed=int(x * 7 + y))
    for (x, y, r) in ((8.6, 2.75, 0), (13.4, 2.75, 0), (18.5, 2.75, 0), (2.75, 5.2, 90)): banc(env, x, y, r)
    terrasse(env); kiosque(env, 15.6, 3.7, lin('#3f8a6d')); chariot(env, 4.4, 6.6, 0)
    foule(env, avec_foule)
    totem(env, 4.2, 8.4, 45, [lin('#2f9bbf'), lin('#e08a2f'), lin('#7a62c9')]); totem(env, 20.6, 2.5, -45, [lin('#e08a2f'), lin('#2f9bbf')])
    return env


def sortir_scene(env, sc, nom_ecran=True):
    objs = env.sortir()
    if env.ecran is not None and env.ecran.f:
        ob = env.ecran.build(mat_ecran())
    return objs


def effacer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def exporter_ancres(chemin):
    import json
    out = {'W0': W0, 'H0': H0, 'rs': 1, 'cellules': [], 'extras': []}
    for i, sl in enumerate(TOUS):
        zc = Z_L0 if sl['lvl'] == 0 else Z_L1
        quad = []
        for (u, z) in ((sl['a0'], zc['sg1']), (sl['a1'], zc['sg1']), (sl['a1'], zc['sg0']), (sl['a0'], zc['sg0'])):   # plaque d'enseigne (plan du mur)
            hx, hy = (u, 0.0) if sl['wall'] == 'R' else (0.0, u)
            quad.append([round(q, 2) for q in proj(hx, hy, z * V)])
        out['cellules' if i < len(SLOTS) else 'extras'].append({'i': i, 'wall': sl['wall'], 'lvl': sl['lvl'], 'a0': sl['a0'], 'a1': sl['a1'], 'theme': THEME_DE[i], 'quad_px': quad})
    json.dump(out, open(chemin, 'w'), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sortie', default='/tmp/mall_int'); ap.add_argument('--rs', type=float, default=1.0); ap.add_argument('--spp', type=int, default=24)
    ap.add_argument('--variante', default='pleine'); ap.add_argument('--threads', type=int, default=2); ap.add_argument('--expo', type=float, default=0.0)
    ap.add_argument('--soleil', type=float, default=3.0); ap.add_argument('--ciel', type=float, default=0.55); ap.add_argument('--rapide', action='store_true')
    ap.add_argument('--nom', default='mall_int_v2'); ap.add_argument('--recorte', default='')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    os.makedirs(a.sortie, exist_ok=True)
    variantes = ['pleine', 'fermee', 'vide'] if a.variante == 'toutes' else a.variante.split(',')
    for v in variantes:
        t0 = time.time(); effacer()
        sc = regler_rendu(a); co = camera(sc, a.rs); pire = verifier_projection(sc, co); lumiere_et_monde(sc, a)
        env = assembler(a, avec_foule=(v == 'pleine' or v == 'fermee'), ferme=(v == 'fermee')); sortir_scene(env, sc)
        suf = '' if v == 'pleine' else ('_fermee' if v == 'fermee' else '_vide')
        if a.recorte:   # rendu d'une région seulement (x0,y0,x1,y1 en pixels de l'image 1240 x 800) : contrôles à 100 % sans tout rendre
            x0, y0, x1, y1 = [float(q) for q in a.recorte.split(',')]
            sc.render.use_border = True; sc.render.use_crop_to_border = True
            sc.render.border_min_x = x0 / W0; sc.render.border_max_x = x1 / W0; sc.render.border_min_y = 1 - y1 / H0; sc.render.border_max_y = 1 - y0 / H0
        sc.render.filepath = os.path.join(a.sortie, a.nom + suf + '.png')
        print('[%s] scène construite en %.1f s (projection max %.2f px) ; rendu %dx%d %d échantillons' % (v, time.time() - t0, pire, sc.render.resolution_x, sc.render.resolution_y, a.spp), flush=True)
        bpy.ops.render.render(write_still=True)
        print('[%s] écrit %s en %.1f s' % (v, sc.render.filepath, time.time() - t0), flush=True)
        if v == variantes[0] and not a.recorte: exporter_ancres(os.path.join(a.sortie, a.nom + '_ancres.json'))


if __name__ == '__main__':
    main()
