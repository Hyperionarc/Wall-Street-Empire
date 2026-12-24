#!/usr/bin/env python3
"""Briques communes des rendus Blender isométriques (bpy dans le conteneur, Cycles CPU) : bâtiments v2 (banque néoclassique, éolienne tripale).

Ne se lance pas seul : importé par tools/factory_ai/blender_banque.py et blender_eolienne.py.

Contenu
  - Builder      : accumule la géométrie par matériau (sommets/faces) puis crée UN objet par matériau (rapide, pas de bpy.ops par pièce) ;
                   primitives : box, frustum (cylindre/cône, ellipse), lathe (révolution), extrude (profil 2D extrudé), molding (profil le long d'un segment),
                   loft (sections successives), quad, ngon.
  - Matériaux    : pierre de taille (appareil à joints, bossages), ardoise, plomb, bronze, verre, fonte, gazon... en nœuds procéduraux, coordonnées MONDE
                   (aucun UV) avec choix automatique du plan de projection selon la normale ; nœud Bevel (arêtes adoucies) partout.
  - Caméra       : celle du gabarit testé (blender_iso_gabarit.py : ortho 60°/0°/45°, pente de dalle 0,500) mais pour une « case » de CASE_M mètres de côté
                   (la banque tient dans une case de 30 m, l'éolienne dans 52 m) : la projection reste EXACTE, seule l'échelle change.
                   Vérification par projection (world_to_camera_view) : pente 0,500, largeur du losange, rangée du centre de dalle.
  - Soleil, ciel : direction du soleil du jeu (0,80 ; 0,35 ; −0,70) : flanc gauche (normale −Y) clair, flanc droit (normale +X) sombre, ombre vers le bas-droite.
  - Rendu        : Cycles CPU + OpenImageDenoise, fond transparent, ombre portée par « shadow catcher » (ombre douce), PNG RGBA.
"""
import math, os, sys, importlib.util
import bpy, bmesh
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('blender_iso_gabarit', os.path.join(ICI, 'blender_iso_gabarit.py'))
GAB = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(GAB)
SOLEIL = Vector((0.80, 0.35, -0.70)).normalized()   # direction de propagation de la lumière (convention du jeu)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Géométrie
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
class Builder:
    """Accumule des polygones par matériau ; finish() crée un objet par matériau. Les normales sont recalculées vers l'extérieur (maillages fermés)."""

    def __init__(self, nom='bat'):
        self.nom = nom; self.g = {}

    def _slot(self, mat):
        return self.g.setdefault(mat, {'v': [], 'f': [], 's': []})

    def add(self, mat, verts, faces, smooth=False):
        s = self._slot(mat); o = len(s['v']); s['v'].extend([tuple(v) for v in verts])
        for f in faces:
            s['f'].append(tuple(i + o for i in f)); s['s'].append(smooth)

    def quad(self, mat, a, b, c, d, smooth=False):
        self.add(mat, [a, b, c, d], [(0, 1, 2, 3)], smooth)

    def ngon(self, mat, pts, smooth=False):
        self.add(mat, pts, [tuple(range(len(pts)))], smooth)

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.add(mat, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def boxc(self, mat, cx, cy, z0, w, d, h):
        self.box(mat, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0, z0 + h)

    def frustum(self, mat, cx, cy, z0, z1, r0, r1, seg=24, rx=1.0, ry=1.0, smooth=True, caps=True, rot=0.0):
        """Tronc de cône d'axe Z (cylindre si r0 = r1) ; rx, ry : facteurs d'ellipse."""
        v = []; f = []
        for k, (r, z) in enumerate(((r0, z0), (r1, z1))):
            for i in range(seg):
                a = rot + 2 * math.pi * i / seg; v.append((cx + r * rx * math.cos(a), cy + r * ry * math.sin(a), z))
        for i in range(seg):
            j = (i + 1) % seg; f.append((i, j, seg + j, seg + i))
        if caps:
            f.append(tuple(reversed(range(seg)))); f.append(tuple(range(seg, 2 * seg)))
        # on sépare les capuchons (arête vive) de la paroi lisse
        self.add(mat, v, f[:seg], smooth)
        if caps:
            self.add(mat, v, f[seg:], False)

    def lathe(self, mat, cx, cy, profil, seg=32, smooth=True, rx=1.0, ry=1.0, rot=0.0, closed=True, xf=None):
        """Surface de révolution autour de l'axe Z passant par (cx, cy) ; profil = [(rayon, z), ...] du bas vers le haut."""
        n = len(profil); v = []
        for (r, z) in profil:
            for i in range(seg):
                a = rot + 2 * math.pi * i / seg; v.append((cx + r * rx * math.cos(a), cy + r * ry * math.sin(a), z))
        if xf is not None: v = [tuple(xf @ Vector(p)) for p in v]
        f = []
        for k in range(n - 1):
            for i in range(seg):
                j = (i + 1) % seg; f.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
        self.add(mat, v, f, smooth)
        if closed:
            if profil[0][0] > 1e-6: self.add(mat, v[:seg], [tuple(reversed(range(seg)))], False)
            if profil[-1][0] > 1e-6: self.add(mat, v[(n - 1) * seg:], [tuple(range(seg))], False)

    def extrude(self, mat, poly, o, U, V, W, w0, w1, smooth=False):
        """Polygone 2D (u, v) extrudé le long de W entre w0 et w1 ; point = o + u U + v V + w W (U, V, W : vecteurs)."""
        o = Vector(o); U = Vector(U); V = Vector(V); W = Vector(W); n = len(poly); v = []
        for w in (w0, w1):
            for (a, b) in poly: v.append(o + a * U + b * V + w * W)
        f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n; f.append((i, j, n + j, n + i))
        self.add(mat, v, f, smooth)

    def molding(self, mat, p0, p1, profil, sortant, haut=(0, 0, 1)):
        """Moulure : profil [(a, b), ...] (a = saillie dans la direction `sortant`, b = dans la direction « haut » locale) balayé de p0 à p1 (coupe droite)."""
        p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0).normalized(); out = Vector(sortant).normalized(); hint = Vector(haut)
        u = d.cross(out).normalized()
        if u.dot(hint) < 0: u = -u
        n = len(profil); v = []
        for p in (p0, p1):
            for (a, b) in profil: v.append(p + a * out + b * u)
        f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n; f.append((i, j, n + j, n + i))
        self.add(mat, v, f)

    def loft(self, mat, sections, smooth=True, caps=True):
        """Sections = liste d'anneaux (listes de Vector de même longueur) reliés deux à deux (pales d'éolienne, etc.)."""
        n = len(sections[0]); v = []
        for s in sections: v.extend(tuple(p) for p in s)
        f = []
        for k in range(len(sections) - 1):
            for i in range(n):
                j = (i + 1) % n; f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        self.add(mat, v, f, smooth)
        if caps:
            self.add(mat, v[:n], [tuple(reversed(range(n)))], False); self.add(mat, v[-n:], [tuple(range(n))], False)

    def finish(self, collection=None, recalc=True):
        objs = []
        col = collection or bpy.context.scene.collection
        for mat, s in self.g.items():
            me = bpy.data.meshes.new('%s_%s' % (self.nom, mat.name))
            bm = bmesh.new()
            vs = [bm.verts.new(p) for p in s['v']]
            for fi, sm in zip(s['f'], s['s']):
                try:
                    fc = bm.faces.new([vs[i] for i in fi]); fc.smooth = bool(sm)
                except ValueError:
                    pass   # face dégénérée / doublon
            bm.verts.ensure_lookup_table()
            if recalc:
                try: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                except Exception: pass
            bm.to_mesh(me); bm.free()
            me.materials.append(mat)
            ob = bpy.data.objects.new('%s_%s' % (self.nom, mat.name), me); col.objects.link(ob); objs.append(ob)
        return objs


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Matériaux
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def _n(nt, typ, **kw):
    nd = nt.nodes.new(typ)
    for k, v in kw.items(): setattr(nd, k, v)
    return nd


def _lk(nt, a, b):
    nt.links.new(a, b)


def _principled(nt, **kw):
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in kw.items():
        if k in p.inputs: p.inputs[k].default_value = v
    return p


def _rgba(c):
    return (c[0], c[1], c[2], 1.0) if len(c) == 3 else tuple(c)


BEVEL_ON = os.environ.get('WSE_BEVEL', '1') != '0'


def _bevel(nt, rayon=0.03, samples=6):
    """Nœud Bevel (arêtes adoucies au rendu) ; WSE_BEVEL=0 le remplace par la normale d'origine (essais rapides)."""
    if not BEVEL_ON:
        g = nt.nodes.new('ShaderNodeNewGeometry')
        class _O:   # faux nœud : sorties[0] = Normal
            outputs = [g.outputs['Normal']]
        return _O()
    b = nt.nodes.new('ShaderNodeBevel'); b.inputs['Radius'].default_value = rayon; b.samples = samples; return b


def coords_triplanaires(nt, echelle=1.0):
    """Sortie vectorielle : (X, Z) pour une face tournée vers ±Y, (Y, Z) vers ±X, (X, Y) pour un plan horizontal (coordonnées MONDE, en mètres)."""
    g = _n(nt, 'ShaderNodeNewGeometry'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); sn = _n(nt, 'ShaderNodeSeparateXYZ')
    _lk(nt, g.outputs['Position'], sp.inputs[0]); _lk(nt, g.outputs['Normal'], sn.inputs[0])

    def comb(a, b):
        c = _n(nt, 'ShaderNodeCombineXYZ'); _lk(nt, sp.outputs[a], c.inputs['X']); _lk(nt, sp.outputs[b], c.inputs['Y']); return c
    xz, yz, xy = comb('X', 'Z'), comb('Y', 'Z'), comb('X', 'Y')

    def absn(o):
        m = _n(nt, 'ShaderNodeMath', operation='ABSOLUTE'); _lk(nt, o, m.inputs[0]); return m
    ax, ay, az = absn(sn.outputs['X']), absn(sn.outputs['Y']), absn(sn.outputs['Z'])
    dxy = _n(nt, 'ShaderNodeMath', operation='SUBTRACT'); _lk(nt, ax.outputs[0], dxy.inputs[0]); _lk(nt, ay.outputs[0], dxy.inputs[1])
    isx = _n(nt, 'ShaderNodeMath', operation='GREATER_THAN'); _lk(nt, dxy.outputs[0], isx.inputs[0]); isx.inputs[1].default_value = 0.0
    top = _n(nt, 'ShaderNodeMath', operation='GREATER_THAN'); _lk(nt, az.outputs[0], top.inputs[0]); top.inputs[1].default_value = 0.72
    m1 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, isx.outputs[0], m1.inputs[0]); _lk(nt, xz.outputs[0], m1.inputs[6]); _lk(nt, yz.outputs[0], m1.inputs[7])
    m2 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, top.outputs[0], m2.inputs[0]); _lk(nt, m1.outputs[2], m2.inputs[6]); _lk(nt, xy.outputs[0], m2.inputs[7])
    if echelle != 1.0:
        mp = _n(nt, 'ShaderNodeVectorMath', operation='SCALE'); _lk(nt, m2.outputs[2], mp.inputs[0]); mp.inputs['Scale'].default_value = echelle; return mp.outputs[0]
    return m2.outputs[2]


def mat_simple(nom, couleur, rugosite=0.5, metal=0.0, emission=None, bevel=0.01, extra=None, alpha=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, **{'Base Color': _rgba(couleur), 'Roughness': rugosite, 'Metallic': metal})
    if emission: p.inputs['Emission Color'].default_value = _rgba(emission[0]); p.inputs['Emission Strength'].default_value = emission[1]
    if alpha is not None: p.inputs['Alpha'].default_value = alpha
    if extra:
        for k, v in extra.items(): p.inputs[k].default_value = v
    if bevel:
        b = _bevel(nt, bevel); _lk(nt, b.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_pierre(nom, c1, c2, joint, hauteur_assise=0.6, largeur=1.4, decalage=0.5, joint_taille=0.03, rugosite=0.62, bosse=0.6, bevel=0.04, grain=1.0,
               patine=0.0, echelle_variation=3.0, bossage=False, metal=0.0, couleur_patine=(0.30, 0.27, 0.22)):
    """Pierre de taille : appareil en assises (Brick) en coordonnées monde, joints creux (bump), variation de teinte par pierre + grande échelle, grain fin.
    bossage=True : joints larges et profonds (soubassement à bossages)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rugosite, Metallic=metal)
    co = coords_triplanaires(nt)
    br = _n(nt, 'ShaderNodeTexBrick'); br.offset = decalage; br.offset_frequency = 2; br.squash = 1.0; br.squash_frequency = 2
    _lk(nt, co, br.inputs['Vector']); br.inputs['Color1'].default_value = _rgba(c1); br.inputs['Color2'].default_value = _rgba(c2); br.inputs['Mortar'].default_value = _rgba(joint)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = joint_taille; br.inputs['Mortar Smooth'].default_value = 0.35 if not bossage else 0.6
    br.inputs['Bias'].default_value = 0.0; br.inputs['Brick Width'].default_value = largeur; br.inputs['Row Height'].default_value = hauteur_assise
    # variation grande échelle (taches, lessivage) et grain fin
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = echelle_variation; nz.inputs['Detail'].default_value = 5.0; nz.inputs['Roughness'].default_value = 0.6
    ramp = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, nz.outputs['Fac'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
    mul = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs[0].default_value = 0.65
    _lk(nt, br.outputs['Color'], mul.inputs[6]); _lk(nt, ramp.outputs['Color'], mul.inputs[7])
    last = mul.outputs[2]
    if patine > 0:   # voile sombre qui monte du sol (salissures) et coulures : bruit étiré en Z
        nz2 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz2.inputs['Vector']); nz2.inputs['Scale'].default_value = 7.0; nz2.inputs['Detail'].default_value = 8.0
        r2 = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, nz2.outputs['Fac'], r2.inputs['Fac']); r2.color_ramp.elements[0].position = 0.5; r2.color_ramp.elements[1].position = 0.75
        mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, r2.outputs['Color'], mx.inputs[0]); mx.inputs[0].default_value = 0.0
        mx2 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); mx2.inputs[0].default_value = patine
        _lk(nt, last, mx2.inputs[6]); mx2.inputs[7].default_value = _rgba(couleur_patine); _lk(nt, r2.outputs['Color'], mx2.inputs[0]); last = mx2.outputs[2]
    _lk(nt, last, p.inputs['Base Color'])
    # relief : joints creux (Fac de la brique : 0 dans le joint) + grain
    grn = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, grn.inputs['Vector']); grn.inputs['Scale'].default_value = 60.0; grn.inputs['Detail'].default_value = 6.0
    h = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, grn.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = 0.06 * grain; _lk(nt, br.outputs['Fac'], h.inputs[2])
    bmp = _n(nt, 'ShaderNodeBump'); _lk(nt, h.outputs[0], bmp.inputs['Height']); bmp.inputs['Strength'].default_value = bosse; bmp.inputs['Distance'].default_value = 0.08 if bossage else 0.04
    bv = _bevel(nt, bevel, 6); _lk(nt, bv.outputs[0], bmp.inputs['Normal']); _lk(nt, bmp.outputs[0], p.inputs['Normal'])
    # rugosité variable
    rr = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, nz.outputs['Fac'], rr.inputs[0]); rr.inputs[1].default_value = 0.25; rr.inputs[2].default_value = rugosite - 0.1
    _lk(nt, rr.outputs[0], p.inputs['Roughness'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_pavage(nom, c1, c2, joint, dalle=(1.6, 1.0), joint_taille=0.035, rugosite=0.75):
    return mat_pierre(nom, c1, c2, joint, hauteur_assise=dalle[1], largeur=dalle[0], decalage=0.5, joint_taille=joint_taille, rugosite=rugosite, bosse=0.5, bevel=0.01, grain=1.4, echelle_variation=1.4)


def mat_ardoise(nom, c1=(0.10, 0.12, 0.15), c2=(0.16, 0.18, 0.22), joint=(0.03, 0.03, 0.04), module=(0.5, 0.32), rugosite=0.5):
    """Toiture d'ardoise : petites assises décalées, légèrement brillantes."""
    m = mat_pierre(nom, c1, c2, joint, hauteur_assise=module[1], largeur=module[0], decalage=0.5, joint_taille=0.02, rugosite=rugosite, bosse=0.8, bevel=0.012, grain=0.6, echelle_variation=2.0)
    return m


def mat_verre(nom, couleur=(0.02, 0.04, 0.07), rugosite=0.03):
    """Vitrage vu de l'extérieur : sombre, très réfléchissant (reflète le ciel), léger dégradé bleu ; pas de transmission (pas d'intérieur modélisé)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, **{'Base Color': _rgba(couleur), 'Roughness': rugosite, 'Metallic': 0.0, 'IOR': 1.5})
    p.inputs['Specular IOR Level'].default_value = 1.0
    gr = _n(nt, 'ShaderNodeNewGeometry'); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _lk(nt, gr.outputs['Position'], sp.inputs[0])
    ramp = _n(nt, 'ShaderNodeValToRGB'); _lk(nt, sp.outputs['Z'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.015, 0.025, 0.045, 1); ramp.color_ramp.elements[1].position = 20.0 if False else 1.0
    ramp.color_ramp.elements[1].color = (0.05, 0.09, 0.15, 1)
    _lk(nt, ramp.outputs['Color'], p.inputs['Base Color']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_metal(nom, couleur, rugosite=0.35, anisotrope=0.0, bevel=0.01, bruit=0.15):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, **{'Base Color': _rgba(couleur), 'Roughness': rugosite, 'Metallic': 1.0})
    co = coords_triplanaires(nt)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 6.0
    rr = _n(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); _lk(nt, nz.outputs['Fac'], rr.inputs[0]); rr.inputs[1].default_value = bruit; rr.inputs[2].default_value = rugosite - bruit / 2
    _lk(nt, rr.outputs[0], p.inputs['Roughness'])
    bv = _bevel(nt, bevel, 4); _lk(nt, bv.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_toiture_plomb(nom, couleur=(0.36, 0.38, 0.38), panneau=(3.2, 0.95)):
    """Couverture de plomb : lés à joints debout (assises décalées, joints en relief), mat, légèrement oxydée."""
    m = mat_pierre(nom, couleur, (couleur[0] * 0.88, couleur[1] * 0.9, couleur[2] * 0.92), (couleur[0] * 0.55, couleur[1] * 0.55, couleur[2] * 0.55), hauteur_assise=panneau[1], largeur=panneau[0], decalage=0.5,
                   joint_taille=0.05, rugosite=0.5, bosse=0.9, bevel=0.015, grain=0.5, echelle_variation=1.6, metal=0.35)
    return m


def mat_gravier(nom, c1=(0.60, 0.56, 0.49), c2=(0.50, 0.47, 0.41)):
    """Gravillon concassé : cellules de Voronoï (cailloux) teintées + grain fin, relief par bump."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=0.92)
    co = coords_triplanaires(nt)
    vo = _n(nt, 'ShaderNodeTexVoronoi'); _lk(nt, co, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 9.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, vo.outputs['Distance'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 4.0
    mm = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 0.35; _lk(nt, mx.outputs[2], mm.inputs[6]); _lk(nt, nz.outputs['Color'], mm.inputs[7])
    _lk(nt, mm.outputs[2], p.inputs['Base Color'])
    bmp = _n(nt, 'ShaderNodeBump'); _lk(nt, vo.outputs['Distance'], bmp.inputs['Height']); bmp.inputs['Strength'].default_value = 0.5; bmp.inputs['Distance'].default_value = 0.05
    _lk(nt, bmp.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_gazon(nom, c1=(0.16, 0.27, 0.07), c2=(0.22, 0.34, 0.09)):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=0.9)
    co = coords_triplanaires(nt)
    nz = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, nz.inputs['Vector']); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 6.0
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, nz.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c1); mx.inputs[7].default_value = _rgba(c2)
    n2 = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, n2.inputs['Vector']); n2.inputs['Scale'].default_value = 90.0; n2.inputs['Detail'].default_value = 3.0
    mm = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 0.5; _lk(nt, mx.outputs[2], mm.inputs[6]); _lk(nt, n2.outputs['Color'], mm.inputs[7])
    _lk(nt, mm.outputs[2], p.inputs['Base Color'])
    bmp = _n(nt, 'ShaderNodeBump'); _lk(nt, n2.outputs['Fac'], bmp.inputs['Height']); bmp.inputs['Strength'].default_value = 0.4; bmp.inputs['Distance'].default_value = 0.03
    _lk(nt, bmp.outputs[0], p.inputs['Normal']); _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_feuillage(nom, c1=(0.08, 0.19, 0.06), c2=(0.14, 0.28, 0.08)):
    m = mat_gazon(nom, c1, c2); return m


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Scène : caméra du gabarit à l'échelle d'une « case » de case_m mètres, soleil, ciel, ombre
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def camera_case(case_m, cases=(1, 1), ppc=396, haut_m=20.0, marge_px=24, marge_haut_px=None):
    """Caméra du gabarit pour une case de case_m mètres : px/m au sol = ppc / (case_m √2) ; hauteur : × cos 30° (projection orthographique vraie)."""
    GAB.CASE_M = case_m; GAB.PX_PAR_M_V_JEU = 8.091 * 10.0 / case_m   # le gabarit lit ces constantes (module) : à 10 m ce sont les valeurs d'origine
    cam = GAB.camera(cases, ppc, haut_m, marge_px)
    if marge_haut_px is not None:
        pass
    return cam


def preparer_scene(cam, echantillons=96, taille_soleil_deg=2.2, force_soleil=3.6, force_ciel=0.9, exposition=0.0, graine=7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = echantillons; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.seed = graine
    cy.max_bounces = 8; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.transmission_bounces = 2; cy.filter_width = 1.4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01
    sc.render.threads_mode = 'AUTO'
    sc.render.resolution_x, sc.render.resolution_y = cam['res']; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = exposition
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
    # caméra orthographique du gabarit
    cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.ortho_scale = cam['ortho_scale']; cd.clip_start = 0.1; cd.clip_end = 2000
    co = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = tuple(math.radians(x) for x in cam['rotation_deg']); co.location = tuple(cam['location']); cd.shift_x = 0.0; cd.shift_y = cam['shift_y']
    # soleil du jeu (douceur : disque de quelques degrés) + ciel de Nishita sans disque solaire (lumière ambiante bleutée)
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = force_soleil; sd.angle = math.radians(taille_soleil_deg); sd.color = (1.0, 0.96, 0.88)
    so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = SOLEIL.to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputWorld'); bg = _n(nt, 'ShaderNodeBackground'); sk = _n(nt, 'ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
    sk.sun_disc = False; sk.sun_elevation = math.radians(52); sk.sun_rotation = math.radians(200); sk.air_density = 1.0; sk.aerosol_density = 1.0; sk.altitude = 0
    hs = _n(nt, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.45; _lk(nt, sk.outputs[0], hs.inputs['Color'])
    _lk(nt, hs.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = force_ciel; _lk(nt, bg.outputs[0], out.inputs[0])
    bpy.context.view_layer.update()
    return sc, co


def verifier_camera(sc, co, cam, case_m, cases=(1, 1), ppc=396):
    """Projette la dalle (case_m × case_m par case) et un mètre de hauteur : pente 0,500, largeur du losange (l+p)/2 × ppc, centre de dalle sur la rangée yc. Renvoie (ok, mesures)."""
    from bpy_extras.object_utils import world_to_camera_view
    res = cam['res']
    def pix(pt):
        v = world_to_camera_view(sc, co, Vector(pt)); return v.x * res[0], (1 - v.y) * res[1]
    cd = co.data
    y0 = pix((0, 0, 0))[1]
    if abs(y0 - cam['yc']) > 1.0:
        cd.shift_y = -cd.shift_y; bpy.context.view_layer.update(); y0 = pix((0, 0, 0))[1]
    l, p = cases; a, b = l * case_m / 2, p * case_m / 2
    gauche = pix((-a, -b, 0)); bas = pix((a, -b, 0)); droite = pix((a, b, 0)); haut = pix((-a, b, 0))
    pente = (bas[1] - gauche[1]) / (bas[0] - gauche[0]); pente_d = (bas[1] - droite[1]) / (droite[0] - bas[0]); largeur = droite[0] - gauche[0]
    z0, z1 = pix((0, 0, 0)), pix((0, 0, 1.0)); pxv = z0[1] - z1[1]; pxh = ppc / (case_m * math.sqrt(2))
    mes = dict(rangee_centre=y0, rangee_attendue=cam['yc'], pente_gauche=pente, pente_droite=pente_d, largeur_losange=largeur, largeur_attendue=(l + p) / 2 * ppc,
               px_par_m_vertical=pxv, px_par_m_vertical_attendu=pxh * math.cos(math.radians(30)), res=res, case_m=case_m)
    ok = (abs(y0 - cam['yc']) <= 1.0 and abs(pente - 0.5) <= 0.005 and abs(pente_d - 0.5) <= 0.005 and abs(largeur - mes['largeur_attendue']) <= 0.01 * mes['largeur_attendue']
          and abs(pxv - mes['px_par_m_vertical_attendu']) <= 0.01 * mes['px_par_m_vertical_attendu'])
    return ok, mes


def anneau_plat(B, mat, h_ext, h_int, z=0.004):
    """Bordure plane (aucune épaisseur) : couronne carrée entre les demi-côtés h_int et h_ext, en 4 trapèzes sans recouvrement."""
    c = [(-h_ext, -h_ext), (h_ext, -h_ext), (h_ext, h_ext), (-h_ext, h_ext)]; d = [(-h_int, -h_int), (h_int, -h_int), (h_int, h_int), (-h_int, h_int)]
    for i in range(4):
        j = (i + 1) % 4; B.quad(mat, (*c[i], z), (*c[j], z), (*d[j], z), (*d[i], z))


def ombre_sol(sc, taille=400.0, z=-0.01):
    """Plan « shadow catcher » : ne rend que l'ombre portée (alpha), couleur noire ; fond transparent partout ailleurs."""
    bpy.ops.mesh.primitive_plane_add(size=taille, location=(0, 0, z)); ob = bpy.context.active_object; ob.name = 'ombre_sol'
    ob.is_shadow_catcher = True; return ob


def rendre(sc, chemin, zone=None):
    """zone = (fx0, fy0, fx1, fy1) en fractions de l'image (0,0 = haut gauche) : rendu partiel recadré, pour inspecter un détail sans payer l'image entière."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True); sc.render.filepath = chemin
    if zone:
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = zone[0], zone[2]; sc.render.border_min_y, sc.render.border_max_y = 1 - zone[3], 1 - zone[1]
    bpy.ops.render.render(write_still=True); return chemin


def masque_losange(res, cam, case_m, cases=(1, 1), marge=0):
    """Masque booléen (numpy) du losange de la dalle dans l'image (pour limiter l'ombre hors dalle)."""
    import numpy as np
    larg, haut = res; ppm = cam['px_par_m']; r, u = cam['right'], cam['up']; l, p = cases; a, b = l * case_m / 2 + marge, p * case_m / 2 + marge
    def prj(pt):
        sx = sum(pt[i] * r[i] for i in range(3)); sy = sum(pt[i] * u[i] for i in range(3)); return larg / 2.0 + sx * ppm, cam['yc'] - sy * ppm
    pts = [prj((-a, -b, 0)), prj((a, -b, 0)), prj((a, b, 0)), prj((-a, b, 0))]
    from PIL import Image, ImageDraw
    im = Image.new('L', (larg, haut), 0); ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.array(im) > 127
