#!/usr/bin/env python3
"""Bibliothèque de rendu des intérieurs « guichets » (port de plaisance, chantier naval, station-service, bornes de recharge) : Blender (module bpy, Cycles CPU).

Ne se lance pas seule : importée par tools/factory_ai/blender_guichets.py.

Contenu
  - Projection EXACTE du jeu : caméra orthographique 60° / 0° / 45° (pente de dalle 0,500), ppc pixels par case de 10 m ; cadrage automatique d'une coupe dans une image 1280 x 800 ;
    vérification par projection (pente, px par mètre au sol et en hauteur).
  - Builder : accumule la géométrie par matériau (un objet par matériau, rapide), avec pile de transformations ``with B.at(x, y, z, yaw)`` ; primitives box, cyl (tronc de cône), sph (ellipsoïde),
    prism_xz / prism_xy (profil extrudé), loft, tube (polyligne épaisse), quad.
  - Matériaux PBR procéduraux en coordonnées monde (béton, asphalte, bois de ponton, bardage, eau, verre, gelcoat, peintures, caoutchouc, métal, voile, gazon...).
  - Objets : humains (maillage articulé, cinématique directe, 1,75 m par défaut), voiliers et yachts à moteur, voitures, camion-citerne, pompes, bornes, grues, portiques, etc.
"""
import math, os, sys, random, contextlib, json
import bpy, bmesh
from mathutils import Vector, Matrix

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Projection du jeu
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
TW, TH, CASE_M, PXV = 132, 66, 10.0, 8.091          # losange de case 132 x 66 px ; 1 case = 10 m ; 8,091 px par mètre de hauteur au pas du jeu
ELEV, AZIM, DIST = 30.0, 45.0, 300.0
SOLEIL = Vector((0.80, 0.35, -0.70)).normalized()   # direction de propagation de la lumière (convention du jeu : haut-gauche, ombre vers le bas-droite)


def px_par_m_sol(ppc):
    return ppc / (CASE_M * math.sqrt(2))               # pixels écran par mètre de sol (axe écran-droite)


def px_par_m_vert(ppc):
    return PXV * ppc / TW                              # pixels par mètre de hauteur


def _R():
    rx = Matrix.Rotation(math.radians(90 - ELEV), 3, 'X'); rz = Matrix.Rotation(math.radians(AZIM), 3, 'Z'); return rz @ rx


def cadrer(res, ppc, cible):
    """Caméra du jeu : renvoie (ortho_scale, rotation_deg, location) pour que le point monde `cible` tombe au centre de l'image."""
    ppm = px_par_m_sol(ppc); R = _R(); fwd = R @ Vector((0, 0, -1)); loc = Vector(cible) - fwd * DIST
    return max(res) / ppm, (90 - ELEV, 0.0, AZIM), loc


class Vue:
    """Scène Blender + caméra du jeu. `cible` : point monde au centre de l'image ; modifiable (decaler) tant que rien n'est rendu."""

    def __init__(self, res=(1280, 800), ppc=385, cible=(0, 0, 0), samples=32, threads=2, graine=7):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        MAT.clear()
        sc = bpy.context.scene; self.sc = sc; self.res = res; self.ppc = ppc
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.seed = graine
        c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 3
        c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.sample_clamp_indirect = 6.0; c.sample_clamp_direct = 0.0; c.filter_width = 1.2
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
        sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
        sc.render.image_settings.compression = 15
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
        cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.clip_start = 1.0; cd.clip_end = 2000
        self.cam = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(self.cam); sc.camera = self.cam
        self.placer(cible)

    def placer(self, cible):
        os_, rot, loc = cadrer(self.res, self.ppc, cible)
        cd = self.cam.data; cd.ortho_scale = os_; self.cam.rotation_euler = tuple(math.radians(a) for a in rot); self.cam.location = tuple(loc)
        bpy.context.view_layer.update(); self.cible = tuple(cible)

    def pix(self, p):
        from bpy_extras.object_utils import world_to_camera_view
        v = world_to_camera_view(self.sc, self.cam, Vector(p)); return v.x * self.res[0], (1 - v.y) * self.res[1]

    def boite_ecran(self, pts):
        xs, ys = zip(*[self.pix(p) for p in pts]); return min(xs), min(ys), max(xs), max(ys)

    def centrer_sur(self, pts, marge=(14, 10), decal=(0, 0)):
        """Déplace la cible pour que la boîte écran de `pts` soit centrée dans l'image (+ décalage px) ; renvoie la boîte finale."""
        x0, y0, x1, y1 = self.boite_ecran(pts); W, H = self.res
        dx = (x0 + x1) / 2 - W / 2 - decal[0]; dy = (y0 + y1) / 2 - H / 2 - decal[1]   # px écran à ramener au centre
        ppm = px_par_m_sol(self.ppc); R = _R(); right = R @ Vector((1, 0, 0)); up = R @ Vector((0, 1, 0))
        t = Vector(self.cible) + right * (dx / ppm) - up * (dy / ppm)
        self.placer(t); return self.boite_ecran(pts)

    def pts_scene(self, pas=1):
        """Tous les sommets des maillages de la scène (monde) : le cadrage se fait sur la géométrie réelle, pas sur une boîte englobante pessimiste."""
        import numpy as np
        out = []
        for o in bpy.data.objects:
            if o.type != 'MESH': continue
            n = len(o.data.vertices); a = np.empty(n * 3, dtype=np.float64); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
            M = np.array(o.matrix_world); a = a @ M[:3, :3].T + M[:3, 3]; out.append(a[::pas])
        return np.concatenate(out)

    def boite_sommets(self, A):
        import numpy as np
        o = np.array(self.pix((0, 0, 0))); ex = np.array(self.pix((1, 0, 0))) - o; ey = np.array(self.pix((0, 1, 0))) - o; ez = np.array(self.pix((0, 0, 1))) - o
        P = o[None, :] + A[:, 0:1] * ex[None, :] + A[:, 1:2] * ey[None, :] + A[:, 2:3] * ez[None, :]
        return float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())

    def centrer_sur_sommets(self, A):
        x0, y0, x1, y1 = self.boite_sommets(A); W, H = self.res
        dx = (x0 + x1) / 2 - W / 2; dy = (y0 + y1) / 2 - H / 2
        ppm = px_par_m_sol(self.ppc); R = _R(); right = R @ Vector((1, 0, 0)); up = R @ Vector((0, 1, 0))
        self.placer(Vector(self.cible) + right * (dx / ppm) - up * (dy / ppm)); return self.boite_sommets(A)

    def lumiere(self, soleil=3.4, ciel=0.9, couleur_ciel=(0.60, 0.68, 0.82), angle=4.0, teinte_soleil=(1.0, 0.96, 0.88)):
        sc = self.sc
        sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = soleil; sd.angle = math.radians(angle); sd.color = teinte_soleil
        so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = SOLEIL.to_track_quat('-Z', 'Y').to_euler()
        wd = bpy.data.worlds.new('ciel'); wd.use_nodes = True; bg = wd.node_tree.nodes['Background']
        bg.inputs['Color'].default_value = (*couleur_ciel, 1); bg.inputs['Strength'].default_value = ciel; sc.world = wd

    def verifier(self):
        """Contrôle de la projection : pente des arêtes d'un rectangle de sol, px par mètre au sol et en hauteur. Renvoie (ok, mesures)."""
        a = self.pix((0, 0, 0)); b = self.pix((10, 0, 0)); c = self.pix((0, 10, 0)); h = self.pix((0, 0, 10)); d = self.pix((10, 10, 0))
        pente_x = (b[1] - a[1]) / (b[0] - a[0]); pente_y = (c[1] - a[1]) / (c[0] - a[0])   # axes X et Y du monde : bas-droite (+0,5) et haut-droite (−0,5)
        larg_case = d[0] - a[0]                                                             # pointe gauche (0,0) .. pointe droite (10,10) d'une case de 10 m : largeur du losange
        pxv = (a[1] - h[1]) / 10.0; ppm = px_par_m_sol(self.ppc)
        m = dict(pente_x=pente_x, pente_y=pente_y, diag_case_px=larg_case, diag_attendue=self.ppc, px_par_m_vertical=pxv, attendu_vertical=px_par_m_vert(self.ppc), px_par_m_sol=ppm)
        ok = abs(pente_x - 0.5) < 0.003 and abs(pente_y + 0.5) < 0.003 and abs(larg_case - self.ppc) < 0.01 * self.ppc and abs(pxv - px_par_m_vert(self.ppc)) < 0.01 * px_par_m_vert(self.ppc)
        return ok, m

    def rendre(self, chemin):
        os.makedirs(os.path.dirname(chemin), exist_ok=True); self.sc.render.filepath = chemin; bpy.ops.render.render(write_still=True); return chemin


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Matériaux (nœuds procéduraux, coordonnées MONDE : les objets sont à l'origine, les sommets sont en mètres)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
MAT = {}


def hexlin(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


def _nt(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(p.outputs[0], out.inputs[0]); return m, nt, p


def _n(nt, typ, **kw):
    nd = nt.nodes.new(typ)
    for k, v in kw.items(): setattr(nd, k, v)
    return nd


def _l(nt, a, b):
    nt.links.new(a, b)


def _set(p, **kw):
    for k, v in kw.items():
        k = k.replace('_', ' ')
        if k in p.inputs:
            try: p.inputs[k].default_value = v
            except Exception: pass


def _bevel(nt, p, r=0.02, samples=3):
    b = _n(nt, 'ShaderNodeBevel'); b.inputs['Radius'].default_value = r; b.samples = samples; _l(nt, b.outputs[0], p.inputs['Normal']); return b


def _pos(nt):
    g = _n(nt, 'ShaderNodeNewGeometry'); return g.outputs['Position'], g.outputs['Normal']


def _noise(nt, vec, scale, detail=4.0, rough=0.55):
    n = _n(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; _l(nt, vec, n.inputs['Vector']); return n


def _mixc(nt, fac, a, b, blend='MIX'):
    m = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=blend)
    if fac is not None:
        if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
        else: _l(nt, fac, m.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple): m.inputs[i].default_value = v
        else: _l(nt, v, m.inputs[i])
    return m


def paint(col, rough=0.45, metal=0.0, coat=0.0, bev=0.012, emit=0.0, alpha=None, spec=0.5, name=None):
    k = ('paint', col, round(rough, 2), metal, coat, bev, emit, alpha, spec)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name or 'p_' + col.lstrip('#')); _set(p, Base_Color=hexlin(col), Roughness=rough, Metallic=metal, Coat_Weight=coat, Specular_IOR_Level=spec)
    if emit: _set(p, Emission_Color=hexlin(col), Emission_Strength=emit)
    if alpha is not None: _set(p, Alpha=alpha)
    if bev: _bevel(nt, p, bev)
    MAT[k] = m; return m


def glow(col, strength=6.0):
    return paint(col, 0.5, emit=strength, bev=0)


def concrete(col='#b8b6ae', var=0.16, rough=0.85, joints=None, scale=1.0, name='beton'):
    """Béton : variation de teinte par bruit + grain, joints de dilatation optionnels (pas en mètres) sur les faces horizontales."""
    k = ('conc', col, var, rough, joints, scale)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt)
    n1 = _noise(nt, pos, 0.5 * scale, 5); n2 = _noise(nt, pos, 18 * scale, 3)
    base = hexlin(col); dark = tuple(c * (1 - var * 1.6) for c in base[:3]) + (1,); lite = tuple(min(1, c * (1 + var)) for c in base[:3]) + (1,)
    mx = _mixc(nt, n1.outputs['Fac'], dark, lite); mg = _mixc(nt, 0.35, mx.outputs[2], (0.5, 0.5, 0.5, 1), 'MULTIPLY'); _l(nt, n2.outputs['Color'], mg.inputs[7]); mg.inputs[0].default_value = 0.22
    last = mg.outputs[2]
    if joints:
        sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
        def lines(axis):
            d = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _l(nt, sp.outputs[axis], d.inputs[0]); d.inputs[1].default_value = joints
            f = _n(nt, 'ShaderNodeMath', operation='FRACT'); _l(nt, d.outputs[0], f.inputs[0])
            lo = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); _l(nt, f.outputs[0], lo.inputs[0]); lo.inputs[1].default_value = 0.012 / joints * 3.0; return lo
        a, b = lines('X'), lines('Y'); s = _n(nt, 'ShaderNodeMath', operation='MAXIMUM'); _l(nt, a.outputs[0], s.inputs[0]); _l(nt, b.outputs[0], s.inputs[1])
        last = _mixc(nt, s.outputs[0], last, tuple(c * 0.55 for c in base[:3]) + (1,)).outputs[2]
    _l(nt, last, p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=0.3)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25; bmp.inputs['Distance'].default_value = 0.01; _l(nt, n2.outputs['Fac'], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def asphalt(col='#3b3d42', rough=0.9, name='asphalte'):
    k = ('asph', col, rough)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt)
    n1 = _noise(nt, pos, 1.3, 4); n2 = _noise(nt, pos, 45, 2); vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 120.0; _l(nt, pos, vo.inputs['Vector'])
    base = hexlin(col); dark = tuple(c * 0.72 for c in base[:3]) + (1,); lite = tuple(min(1, c * 1.25) for c in base[:3]) + (1,)
    mx = _mixc(nt, n1.outputs['Fac'], dark, lite)
    sp_ = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); _l(nt, vo.outputs['Distance'], sp_.inputs[0]); sp_.inputs[1].default_value = 0.09
    mg = _mixc(nt, sp_.outputs[0], mx.outputs[2], tuple(min(1, c * 1.8) for c in base[:3]) + (1,)); mg.inputs[0].default_value = 0.0; _l(nt, sp_.outputs[0], mg.inputs[0])
    mf = _mixc(nt, 0.2, mg.outputs[2], (0.4, 0.4, 0.4, 1), 'MULTIPLY'); _l(nt, n2.outputs['Color'], mf.inputs[7])
    _l(nt, mf.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=0.25)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35; bmp.inputs['Distance'].default_value = 0.01; _l(nt, vo.outputs['Distance'], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def decking(col='#b99a6a', axe='X', pas=0.12, rough=0.6, name='bois_ponton'):
    """Lames de bois (pas en m) dirigées selon `axe` (X ou Y), teinte variable par lame, joints sombres, veinage."""
    k = ('deck', col, axe, pas, rough)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
    across = 'Y' if axe == 'X' else 'X'; along = axe
    d = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _l(nt, sp.outputs[across], d.inputs[0]); d.inputs[1].default_value = pas
    fl = _n(nt, 'ShaderNodeMath', operation='FLOOR'); _l(nt, d.outputs[0], fl.inputs[0]); fr = _n(nt, 'ShaderNodeMath', operation='FRACT'); _l(nt, d.outputs[0], fr.inputs[0])
    cb = _n(nt, 'ShaderNodeCombineXYZ'); _l(nt, fl.outputs[0], cb.inputs['X']); wn = _n(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='3D'); _l(nt, cb.outputs[0], wn.inputs['Vector'])
    # joints (aboutement tous les 2,4 m, décalé par lame)
    al = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _l(nt, sp.outputs[along], al.inputs[0]); al.inputs[1].default_value = 2.4
    sh = _n(nt, 'ShaderNodeMath', operation='ADD'); _l(nt, al.outputs[0], sh.inputs[0]); _l(nt, wn.outputs['Value'], sh.inputs[1])
    fa = _n(nt, 'ShaderNodeMath', operation='FRACT'); _l(nt, sh.outputs[0], fa.inputs[0]); ja = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); _l(nt, fa.outputs[0], ja.inputs[0]); ja.inputs[1].default_value = 0.006
    jl = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); _l(nt, fr.outputs[0], jl.inputs[0]); jl.inputs[1].default_value = 0.07
    jj = _n(nt, 'ShaderNodeMath', operation='MAXIMUM'); _l(nt, jl.outputs[0], jj.inputs[0]); _l(nt, ja.outputs[0], jj.inputs[1])
    base = hexlin(col); dark = tuple(c * 0.78 for c in base[:3]) + (1,); lite = tuple(min(1, c * 1.14) for c in base[:3]) + (1,)
    mx = _mixc(nt, wn.outputs['Value'], dark, lite)
    gv = _n(nt, 'ShaderNodeTexNoise'); gv.inputs['Scale'].default_value = 5.0; gv.inputs['Detail'].default_value = 6.0; gv.inputs['Distortion'].default_value = 0.8
    sc2 = _n(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); _l(nt, pos, sc2.inputs[0]); sc2.inputs[1].default_value = (1.0, 1.0, 1.0) if axe == 'X' else (1.0, 1.0, 1.0)
    mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 9.0, 1.0) if axe == 'X' else (9.0, 1.0, 1.0); _l(nt, pos, mp.inputs['Vector']); _l(nt, mp.outputs[0], gv.inputs['Vector'])
    mg = _mixc(nt, 0.3, mx.outputs[2], (0.45, 0.4, 0.35, 1), 'MULTIPLY'); _l(nt, gv.outputs['Color'], mg.inputs[7])
    mj = _mixc(nt, jj.outputs[0], mg.outputs[2], tuple(c * 0.25 for c in base[:3]) + (1,)); _l(nt, mj.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=0.3)
    h = _n(nt, 'ShaderNodeMath', operation='SUBTRACT'); h.inputs[0].default_value = 1.0; _l(nt, jj.outputs[0], h.inputs[1])
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6; bmp.inputs['Distance'].default_value = 0.01; _l(nt, h.outputs[0], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def bardage(col='#8f969c', pas=0.25, rough=0.45, metal=0.55, name='bardage', axe='X'):
    """Tôle nervurée verticale (nervures tous les `pas` m selon l'axe horizontal du mur)."""
    k = ('bard', col, pas, rough, metal, axe)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
    sx = _n(nt, 'ShaderNodeMath', operation='ADD'); _l(nt, sp.outputs['X'], sx.inputs[0]); _l(nt, sp.outputs['Y'], sx.inputs[1])
    d = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _l(nt, sx.outputs[0], d.inputs[0]); d.inputs[1].default_value = pas
    sn = _n(nt, 'ShaderNodeMath', operation='PINGPONG'); _l(nt, d.outputs[0], sn.inputs[0]); sn.inputs[1].default_value = 0.5
    n1 = _noise(nt, pos, 0.8, 4); base = hexlin(col); dark = tuple(c * 0.8 for c in base[:3]) + (1,)
    mx = _mixc(nt, n1.outputs['Fac'], dark, base); _l(nt, mx.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Metallic=metal)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.55; bmp.inputs['Distance'].default_value = 0.03; _l(nt, sn.outputs[0], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def toit_bac(col='#9aa0a6', pas=0.6, rough=0.4, metal=0.6, name='toit_bac'):
    k = ('toit', col, pas)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
    d = _n(nt, 'ShaderNodeMath', operation='DIVIDE'); _l(nt, sp.outputs['Y'], d.inputs[0]); d.inputs[1].default_value = pas
    sn = _n(nt, 'ShaderNodeMath', operation='PINGPONG'); _l(nt, d.outputs[0], sn.inputs[0]); sn.inputs[1].default_value = 0.5
    n1 = _noise(nt, pos, 0.6, 4); base = hexlin(col); mx = _mixc(nt, n1.outputs['Fac'], tuple(c * 0.82 for c in base[:3]) + (1,), base)
    _l(nt, mx.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Metallic=metal)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.5; bmp.inputs['Distance'].default_value = 0.03; _l(nt, sn.outputs[0], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def carrelage(c1='#d9d6cc', c2='#c4c0b4', joint='#8e8a80', taille=0.6, rough=0.3, name='carrelage'):
    k = ('tile', c1, c2, taille)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt)
    br = _n(nt, 'ShaderNodeTexChecker'); _l(nt, pos, br.inputs['Vector']); br.inputs['Scale'].default_value = 1.0 / taille / 2
    mp = _n(nt, 'ShaderNodeMapping'); _l(nt, pos, mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1.0 / taille, 1.0 / taille, 1.0 / taille); _l(nt, mp.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 0.5
    br.inputs['Color1'].default_value = hexlin(c1); br.inputs['Color2'].default_value = hexlin(c2)
    sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, mp.outputs[0], sp.inputs[0])
    def ln(a):
        f = _n(nt, 'ShaderNodeMath', operation='FRACT'); _l(nt, sp.outputs[a], f.inputs[0]); lo = _n(nt, 'ShaderNodeMath', operation='LESS_THAN'); _l(nt, f.outputs[0], lo.inputs[0]); lo.inputs[1].default_value = 0.03; return lo
    a, b = ln('X'), ln('Y'); s = _n(nt, 'ShaderNodeMath', operation='MAXIMUM'); _l(nt, a.outputs[0], s.inputs[0]); _l(nt, b.outputs[0], s.inputs[1])
    mj = _mixc(nt, s.outputs[0], br.outputs['Color'], hexlin(joint)); _l(nt, mj.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=0.6, Coat_Weight=0.2)
    MAT[k] = m; return m


def eau(deep='#0f4a62', shallow='#2d8a9a', rough=0.05, name='eau', z_surf=0.0, prof=1.6):
    """Eau : opaque, miroir doux (reflet du ciel), vaguelettes en relief ; sur les flancs de la coupe : dégradé turquoise -> bleu nuit (par la hauteur z)."""
    k = ('eau', deep, shallow, rough, z_surf, prof)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
    gz = _n(nt, 'ShaderNodeMapRange'); _l(nt, sp.outputs['Z'], gz.inputs['Value']); gz.inputs['From Min'].default_value = z_surf - prof; gz.inputs['From Max'].default_value = z_surf
    deepc = hexlin(deep); sh = hexlin(shallow); mx = _mixc(nt, gz.outputs[0], tuple(c * 0.35 for c in deepc[:3]) + (1,), sh)
    nz = _noise(nt, pos, 0.9, 6, 0.6); nz2 = _noise(nt, pos, 3.5, 4, 0.5)
    vw = _mixc(nt, 0.35, mx.outputs[2], deepc); _l(nt, nz.outputs['Fac'], vw.inputs[0]); vw.inputs[0].default_value = 0.35
    _l(nt, vw.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=0.9, IOR=1.33)
    mp = _n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0); _l(nt, pos, mp.inputs['Vector'])
    ad = _n(nt, 'ShaderNodeMath', operation='ADD'); _l(nt, nz.outputs['Fac'], ad.inputs[0]); _l(nt, nz2.outputs['Fac'], ad.inputs[1])
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.22; bmp.inputs['Distance'].default_value = 0.05; _l(nt, ad.outputs[0], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def verre(col='#16212b', rough=0.04, name='verre'):
    k = ('verre', col, rough)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); sp = _n(nt, 'ShaderNodeSeparateXYZ'); _l(nt, pos, sp.inputs[0])
    g = _n(nt, 'ShaderNodeMapRange'); _l(nt, sp.outputs['Z'], g.inputs['Value']); g.inputs['From Min'].default_value = 0.0; g.inputs['From Max'].default_value = 6.0
    base = hexlin(col); mx = _mixc(nt, g.outputs[0], tuple(c * 0.6 for c in base[:3]) + (1,), tuple(min(1, c * 2.6) for c in base[:3]) + (1,))
    _l(nt, mx.outputs[2], p.inputs['Base Color']); _set(p, Roughness=rough, Specular_IOR_Level=1.0, IOR=1.5, Metallic=0.15); MAT[k] = m; return m


def metal(col='#9ea4aa', rough=0.35, bev=0.01, name=None, aniso=False):
    return paint(col, rough, metal=1.0, bev=bev, name=name)


def pelouse(c1='#4f7a36', c2='#6a8f43', name='gazon'):
    k = ('gazon', c1, c2)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); n1 = _noise(nt, pos, 1.6, 5); n2 = _noise(nt, pos, 60, 3)
    mx = _mixc(nt, n1.outputs['Fac'], hexlin(c1), hexlin(c2)); mm = _mixc(nt, 0.45, mx.outputs[2], (0.55, 0.55, 0.5, 1), 'MULTIPLY'); _l(nt, n2.outputs['Color'], mm.inputs[7])
    _l(nt, mm.outputs[2], p.inputs['Base Color']); _set(p, Roughness=0.92, Specular_IOR_Level=0.1)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.5; bmp.inputs['Distance'].default_value = 0.03; _l(nt, n2.outputs['Fac'], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def gravier(col='#a39a88', name='gravier'):
    k = ('grav', col)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); vo = _n(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 40.0; _l(nt, pos, vo.inputs['Vector']); n1 = _noise(nt, pos, 3, 4)
    base = hexlin(col); mx = _mixc(nt, vo.outputs['Distance'], tuple(c * 1.25 for c in base[:3]) + (1,), tuple(c * 0.6 for c in base[:3]) + (1,)); mm = _mixc(nt, n1.outputs['Fac'], mx.outputs[2], tuple(c * 0.8 for c in base[:3]) + (1,), 'MULTIPLY'); mm.inputs[0].default_value = 0.4
    _l(nt, mm.outputs[2], p.inputs['Base Color']); _set(p, Roughness=0.95)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.8; bmp.inputs['Distance'].default_value = 0.04; _l(nt, vo.outputs['Distance'], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


def tissu(col='#efe9da', rough=0.85, name=None):
    return paint(col, rough, bev=0, name=name or 'tissu', spec=0.15)


def rouille(col='#6b3d27', name='rouille'):
    k = ('rouille', col)
    if k in MAT: return MAT[k]
    m, nt, p = _nt(name); pos, nor = _pos(nt); n1 = _noise(nt, pos, 2.0, 6, 0.6); n2 = _noise(nt, pos, 22, 4)
    base = hexlin(col); mx = _mixc(nt, n1.outputs['Fac'], tuple(c * 0.55 for c in base[:3]) + (1,), tuple(min(1, c * 1.5) for c in base[:3]) + (1,))
    _l(nt, mx.outputs[2], p.inputs['Base Color']); _set(p, Roughness=0.7, Metallic=0.55)
    bmp = _n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.4; bmp.inputs['Distance'].default_value = 0.02; _l(nt, n2.outputs['Fac'], bmp.inputs['Height']); _l(nt, bmp.outputs[0], p.inputs['Normal'])
    MAT[k] = m; return m


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Builder : géométrie par matériau, pile de transformations
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
class Builder:
    def __init__(self, nom='scene', collection=None):
        self.nom = nom; self.g = {}; self.M = Matrix.Identity(4); self.st = []; self.col = collection or bpy.context.scene.collection

    @contextlib.contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, rx=0.0, ry=0.0, s=1.0):
        """Repère local : translation (x, y, z), puis rotation de `yaw` degrés autour de Z (vers +Y), `rx` autour de X, `ry` autour de Y (ordre : yaw, ry, rx), échelle uniforme s."""
        self.st.append(self.M)
        T = Matrix.Translation((x, y, z)); R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
        self.M = self.M @ T @ R @ Matrix.Scale(s, 4)
        try: yield self
        finally: self.M = self.st.pop()

    def pt(self, p):
        return self.M @ Vector(p)

    def _s(self, mat):
        return self.g.setdefault(mat, {'v': [], 'f': [], 's': []})

    def add(self, mat, verts, faces, smooth=False):
        s = self._s(mat); o = len(s['v']); M = self.M
        s['v'].extend([tuple(M @ Vector(v)) for v in verts])
        for f in faces:
            s['f'].append(tuple(i + o for i in f)); s['s'].append(smooth)

    # ---- primitives ----
    def quad(self, mat, a, b, c, d, smooth=False):
        self.add(mat, [a, b, c, d], [(0, 1, 2, 3)], smooth)

    def tri(self, mat, a, b, c):
        self.add(mat, [a, b, c], [(0, 1, 2)])

    def ngon(self, mat, pts, smooth=False):
        self.add(mat, pts, [tuple(range(len(pts)))], smooth)

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.add(mat, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def boxc(self, mat, cx, cy, z0, w, d, h):
        self.box(mat, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0, z0 + h)

    def cyl(self, mat, p0, p1, r0, r1=None, seg=12, caps=True, smooth=True):
        """Tronc de cône entre deux points (repère local)."""
        p0 = Vector(p0); p1 = Vector(p1); r1 = r0 if r1 is None else r1; d = p1 - p0
        if d.length < 1e-6: return
        d = d.normalized(); a = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0)); u = d.cross(a).normalized(); v = d.cross(u).normalized(); ver = []
        for p, r in ((p0, r0), (p1, r1)):
            for i in range(seg):
                t = 2 * math.pi * i / seg; ver.append(p + (u * math.cos(t) + v * math.sin(t)) * r)
        side = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        self.add(mat, ver, side, smooth)
        if caps:
            if r0 > 1e-6: self.add(mat, ver[:seg], [tuple(reversed(range(seg)))])
            if r1 > 1e-6: self.add(mat, ver[seg:], [tuple(range(seg))])

    def sph(self, mat, c, rx, ry=None, rz=None, seg=10, rings=6, zmin=-1.0, zmax=1.0):
        """Ellipsoïde (tranche en z possible : zmin/zmax dans [-1, 1] = fraction du rayon vertical)."""
        ry = rx if ry is None else ry; rz = rx if rz is None else rz; cx, cy, cz = c; ver = []; f = []
        a0, a1 = math.asin(max(-1, min(1, zmin))), math.asin(max(-1, min(1, zmax)))
        for j in range(rings + 1):
            a = a0 + (a1 - a0) * j / rings
            for i in range(seg):
                t = 2 * math.pi * i / seg; ver.append((cx + rx * math.cos(a) * math.cos(t), cy + ry * math.cos(a) * math.sin(t), cz + rz * math.sin(a)))
        for j in range(rings):
            for i in range(seg): f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
        self.add(mat, ver, f, True)

    @staticmethod
    def _ccw(poly):
        a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
        return list(poly) if a >= 0 else list(reversed(poly))   # orientation anti-horaire : normales des faces vers l'extérieur

    def prism_xz(self, mat, poly, y0, y1, smooth=False):
        """Profil (x, z) extrudé le long de Y entre y0 et y1."""
        poly = self._ccw(poly); n = len(poly); v = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
        f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.add(mat, v, f, smooth)

    def prism_xy(self, mat, poly, z0, z1, smooth=False):
        poly = self._ccw(poly); n = len(poly); v = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
        f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.add(mat, v, f, smooth)

    def prism_yz(self, mat, poly, x0, x1, smooth=False):
        poly = self._ccw(poly); n = len(poly); v = [(x0, y, z) for y, z in poly] + [(x1, y, z) for y, z in poly]
        f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.add(mat, v, f, smooth)

    def loft(self, mat, rings, smooth=True, caps=True, closed=True):
        """Anneaux (listes de points de même longueur) reliés deux à deux. closed=False : bandes ouvertes (surfaces)."""
        n = len(rings[0]); v = []
        for r in rings: v.extend(tuple(p) for p in r)
        f = []; m = n if closed else n - 1
        for k in range(len(rings) - 1):
            for i in range(m): f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
        self.add(mat, v, f, smooth)
        if caps and closed:
            self.add(mat, v[:n], [tuple(reversed(range(n)))]); self.add(mat, v[-n:], [tuple(range(n))])

    def tube(self, mat, pts, r, seg=6, caps=True, smooth=True):
        """Polyligne épaisse (cordages, tuyaux, rambardes) : anneaux perpendiculaires à la tangente."""
        P = [Vector(p) for p in pts]; rings = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0)); u = t.cross(a).normalized(); v = t.cross(u).normalized()
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * rr for j in range(seg)])
        self.loft(mat, rings, smooth=smooth, caps=caps)

    def finish(self):
        objs = []
        for mat, s in self.g.items():
            if not s['f']: continue
            me = bpy.data.meshes.new('%s_%s' % (self.nom, mat.name)); bm = bmesh.new(); vs = [bm.verts.new(p) for p in s['v']]
            for fi, sm in zip(s['f'], s['s']):
                try:
                    fc = bm.faces.new([vs[i] for i in fi]); fc.smooth = bool(sm)
                except ValueError:
                    pass
            try: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            except Exception: pass
            bm.to_mesh(me); bm.free(); me.materials.append(mat)
            ob = bpy.data.objects.new('%s_%s' % (self.nom, mat.name), me); self.col.objects.link(ob); objs.append(ob)
        self.g = {}
        return objs


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Humains : maillage articulé low-poly posé par cinématique directe (angles en degrés). Repère local : face à +X, gauche = +Y, pieds à z = 0.
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
POSES = {
    #            tronc : penche, torsion ; bras (tangage, ouverture, coude) ; jambes (tangage hanche, genou, ouverture) ; tête (tangage, lacet)
    'debout':   dict(lean=0, twist=0, aR=(5, 6, 8), aL=(-4, 6, 8), lR=(2, 3, 2), lL=(-2, 2, 2)),
    'marche':   dict(lean=4, twist=0, aR=(-26, 4, 14), aL=(26, 4, 14), lR=(24, 4, 2), lL=(-22, 30, 2)),
    'marche2':  dict(lean=4, twist=0, aR=(26, 4, 14), aL=(-26, 4, 14), lR=(-22, 30, 2), lL=(24, 4, 2)),
    'penche':   dict(lean=28, twist=0, aR=(46, 6, 30), aL=(46, 6, 30), lR=(14, 16, 3), lL=(8, 10, 3)),
    'accroupi': dict(lean=22, twist=0, aR=(52, 8, 60), aL=(48, 8, 60), lR=(88, 125, 6), lL=(92, 128, 6)),
    'genou':    dict(lean=26, twist=0, aR=(40, 8, 70), aL=(30, 8, 55), lR=(78, 100, 5), lL=(-6, 100, 5)),
    'porte':    dict(lean=-4, twist=0, aR=(68, -4, 88), aL=(68, -4, 88), lR=(4, 4, 2), lL=(-3, 3, 2)),
    'marche_porte': dict(lean=-2, twist=0, aR=(64, -4, 90), aL=(64, -4, 90), lR=(22, 3, 2), lL=(-20, 26, 2)),
    'travail':  dict(lean=12, twist=0, aR=(52, 8, 46), aL=(44, 8, 50), lR=(6, 8, 3), lL=(-4, 6, 3)),
    'pointe':   dict(lean=0, twist=0, aR=(82, 10, 6), aL=(-4, 6, 8), lR=(2, 3, 2), lL=(-2, 2, 2)),
    'salue':    dict(lean=0, twist=0, aR=(152, 14, 40), aL=(-4, 6, 8), lR=(2, 3, 2), lL=(-2, 2, 2)),
    'tient':    dict(lean=2, twist=0, aR=(70, 10, 80), aL=(5, 6, 10), lR=(2, 3, 2), lL=(-2, 2, 2)),
    'deux_mains': dict(lean=6, twist=0, aR=(62, 6, 56), aL=(62, 8, 56), lR=(3, 4, 2), lL=(-3, 3, 2)),
    'tel':      dict(lean=4, twist=0, aR=(70, 6, 100), aL=(8, 6, 10), lR=(3, 4, 2), lL=(-3, 3, 2)),
    'assis':    dict(lean=2, twist=0, aR=(54, 8, 60), aL=(54, 8, 60), lR=(88, 90, 4), lL=(88, 90, 4)),
    'souleve':  dict(lean=-6, twist=0, aR=(150, 12, 24), aL=(150, 12, 24), lR=(3, 4, 2), lL=(-3, 3, 2)),
    'soude':    dict(lean=34, twist=0, aR=(58, 4, 50), aL=(66, 4, 62), lR=(70, 96, 6), lL=(30, 96, 6)),
    'bras_croises': dict(lean=0, twist=0, aR=(48, -14, 120), aL=(48, -14, 120), lR=(2, 3, 2), lL=(-2, 2, 2)),
    'main_hanche': dict(lean=0, twist=0, aR=(8, 34, 78), aL=(-4, 6, 8), lR=(2, 3, 2), lL=(-2, 2, 2)),
}


def human(B, x, y, yaw=0.0, pose='debout', haut='#3f6fa8', bas='#2d3646', peau='#e0ac85', cheveux='#3a2a1c', casque=None, gilet=None, h=1.75, f=False, coiffure='court', chaussures='#2a2420',
          pose_params=None, manches='court', casquette=None, sac=None, z0=0.0, regarde=0.0, tete_pitch=0.0, gants=None, tablier=None, masque=None):
    """Ajoute un humain au Builder. Renvoie un dict de repères monde : main_d, main_g, tete, pieds, coude... pour accrocher des accessoires.
    x, y : position des pieds (m) ; yaw : cap en degrés (0 = regarde +X ; 90 = regarde +Y) ; h : taille (m)."""
    P = dict(POSES[pose]);
    if pose_params: P.update(pose_params)
    k = h / 1.75
    thigh, shin, uarm, farm = 0.43 * k, 0.43 * k, 0.29 * k, 0.26 * k
    hipw = (0.095 if not f else 0.10) * k; shw = (0.215 if not f else 0.19) * k
    lean = math.radians(P['lean']); twist = math.radians(P.get('twist', 0))
    mp = paint(peau, 0.55, bev=0, spec=0.3); mt = paint(haut, 0.8, bev=0, spec=0.2); mb = paint(bas, 0.85, bev=0, spec=0.2); mh = paint(cheveux, 0.6, bev=0, spec=0.3); ms = paint(chaussures, 0.5, bev=0)
    def Rl(pitch, roll=0.0):   # direction d'un segment : (0,0,-1) tourné en tangage (avant positif) puis en ouverture (roll)
        return Matrix.Rotation(math.radians(roll), 3, 'X') @ Matrix.Rotation(-math.radians(pitch), 3, 'Y')
    def leg(sd, par):
        pit, kn, roll = par; hip = Vector((0, sd * hipw, 0))
        d1 = Rl(pit, sd * roll) @ Vector((0, 0, -1)); knee = hip + d1 * thigh; d2 = Rl(pit - kn, sd * roll) @ Vector((0, 0, -1)); ank = knee + d2 * shin
        return hip, knee, ank
    legs = {1: leg(-1, P['lR']), -1: leg(1, P['lL'])}     # +Y = gauche ; 'R' = droite = −Y
    dz = -min(l[2].z for l in legs.values()) + 0.075 * k   # hauteur du bassin pour que le pied le plus bas touche le sol (cheville à 7,5 cm)
    hipz = dz + 0
    base = Vector((x, y, z0 + hipz))
    with B.at(x, y, z0 + hipz, yaw=yaw):
        # jambes
        for sd, (hip, knee, ank) in ((-1, legs[1]), (1, legs[-1])):
            B.cyl(mb, hip, knee, 0.088 * k, 0.068 * k, 8); B.sph(mb, knee, 0.07 * k, seg=8, rings=4); B.cyl(mb, knee, ank, 0.066 * k, 0.045 * k, 8)
            # pied : boîte orientée selon le cap du pied (avant)
            fx = Vector((1, 0, 0)); B.box(ms, ank.x - 0.06 * k, ank.x + 0.20 * k, ank.y - 0.045 * k, ank.y + 0.045 * k, ank.z - 0.075 * k, ank.z + 0.02 * k)
        # bassin et tronc (pivot à la hanche, penché de `lean` degrés vers l'avant)
        with B.at(0, 0, 0, ry=-math.degrees(lean)):
            B.box(mb, -0.115 * k, 0.115 * k, -hipw - 0.08 * k, hipw + 0.08 * k, -0.04 * k, 0.15 * k)
            with B.at(0, 0, 0.12 * k, yaw=math.degrees(twist)):
                tw = 0.19 * k if not f else 0.165 * k
                # tronc : cylindre elliptique approché par prisme à 8 pans
                rings = []
                for zz, ww, dd in ((0.0, 0.17 * k, 0.11 * k), (0.12 * k, 0.165 * k, 0.11 * k), (0.28 * k, 0.19 * k if not f else 0.165 * k, 0.12 * k), (0.42 * k, 0.215 * k if not f else 0.185 * k, 0.12 * k), (0.47 * k, 0.13 * k, 0.08 * k)):
                    rings.append([(math.cos(2 * math.pi * i / 10) * dd, math.sin(2 * math.pi * i / 10) * ww, zz) for i in range(10)])
                B.loft(mt, rings, smooth=True)
                if gilet:
                    mg = paint(gilet, 0.8, bev=0, spec=0.2); ms2 = paint('#d9dde0', 0.4, metal=0.3, bev=0, emit=0.15)
                    rr = []
                    for zz, ww, dd in ((0.0, 0.178 * k, 0.118 * k), (0.12 * k, 0.173 * k, 0.118 * k), (0.28 * k, 0.198 * k, 0.128 * k), (0.40 * k, 0.223 * k, 0.128 * k)):
                        rr.append([(math.cos(2 * math.pi * i / 10) * dd, math.sin(2 * math.pi * i / 10) * ww, zz) for i in range(10)])
                    B.loft(mg, rr, smooth=True, caps=False)
                    for zz in (0.10 * k, 0.27 * k):
                        B.box(ms2, -0.132 * k, 0.132 * k, -0.2 * k, 0.2 * k, zz, zz + 0.035 * k)
                if tablier:
                    B.box(paint(tablier, 0.8, bev=0), 0.095 * k, 0.12 * k, -0.15 * k, 0.15 * k, -0.30 * k, 0.28 * k)
                # cou et tête
                B.cyl(mp, (0, 0, 0.44 * k), (0, 0, 0.55 * k), 0.052 * k, 0.05 * k, 8)
                with B.at(0, 0, 0.64 * k, yaw=regarde, ry=-tete_pitch):
                    B.sph(mp, (0.005 * k, 0, 0), 0.097 * k, 0.088 * k, 0.115 * k, seg=10, rings=6)
                    if casque:
                        B.sph(paint(casque, 0.4, bev=0.0, spec=0.6), (0, 0, 0.02 * k), 0.108 * k, 0.102 * k, 0.108 * k, seg=10, rings=5, zmin=-0.15, zmax=1.0)
                        B.box(paint(casque, 0.4, bev=0, spec=0.6), 0.04 * k, 0.15 * k, -0.075 * k, 0.075 * k, 0.04 * k, 0.055 * k)
                    elif casquette:
                        B.sph(paint(casquette, 0.7, bev=0), (0, 0, 0.025 * k), 0.10 * k, 0.095 * k, 0.1 * k, seg=10, rings=5, zmin=0.05, zmax=1.0)
                        B.box(paint(casquette, 0.7, bev=0), 0.07 * k, 0.17 * k, -0.06 * k, 0.06 * k, 0.045 * k, 0.058 * k)
                    elif coiffure != 'chauve':
                        B.sph(mh, (-0.012 * k, 0, 0.025 * k), 0.098 * k, 0.093 * k, 0.108 * k, seg=10, rings=5, zmin=-0.05, zmax=1.0)
                        if coiffure in ('long', 'queue'):
                            B.sph(mh, (-0.06 * k, 0, -0.03 * k), 0.06 * k, 0.085 * k, 0.15 * k, seg=8, rings=5)
                    if masque:
                        B.box(paint(masque, 0.3, metal=0.5, bev=0), 0.07 * k, 0.12 * k, -0.085 * k, 0.085 * k, -0.07 * k, 0.095 * k)
                # bras
                outs = {}
                for sd, par, nom in ((-1, P['aR'], 'main_d'), (1, P['aL'], 'main_g')):
                    pit, roll, el = par; sho = Vector((0, sd * shw, 0.41 * k))
                    d1 = Rl(pit, sd * roll) @ Vector((0, 0, -1)); elb = sho + d1 * uarm
                    d2 = Rl(pit + el, sd * roll * 0.5) @ Vector((0, 0, -1)); wr = elb + d2 * farm
                    sl = mt if manches != 'none' else mp
                    B.sph(mt, sho, 0.058 * k, seg=8, rings=4)
                    B.cyl(sl, sho, elb, 0.056 * k, 0.047 * k, 8)
                    B.sph(sl if manches == 'long' else mp, elb, 0.043 * k, seg=8, rings=4)
                    B.cyl(mt if manches == 'long' else mp, elb, wr, 0.045 * k, 0.036 * k, 8)
                    mg_ = paint(gants, 0.6, bev=0) if gants else mp
                    B.sph(mg_, wr + d2 * 0.04 * k, 0.045 * k, 0.04 * k, 0.05 * k, seg=8, rings=4)
                    outs[nom] = (B.M @ (wr + d2 * 0.05 * k), B.M @ elb)
    # les points « mains » ont été calculés dans le repère du tronc : renvoyés en monde
    res = {'main_d': outs['main_d'][0], 'main_g': outs['main_g'][0], 'coude_d': outs['main_d'][1], 'coude_g': outs['main_g'][1], 'tete': base + Vector((0, 0, 0.0)), 'pieds': Vector((x, y, z0))}
    return res


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Cadre de coupe : dalle, bords, ombre de contact
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def dalle(B, LX, LY, haut_sol=0.0, epaisseur=0.7, mat_dessus=None, mat_flanc=None, x0=0.0, y0=0.0):
    """Bloc de sol de x0..x0+LX, y0..y0+LY : dessus à z = haut_sol, flancs jusqu'à haut_sol - epaisseur (visibles en coupe)."""
    mat_dessus = mat_dessus or asphalt(); mat_flanc = mat_flanc or concrete('#b9b7b0')
    B.box(mat_dessus, x0, x0 + LX, y0, y0 + LY, haut_sol - 0.0001, haut_sol)
    B.box(mat_flanc, x0, x0 + LX, y0, y0 + LY, haut_sol - epaisseur, haut_sol - 0.0001)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Bateaux
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def _ss(u):
    return u * u * (3 - 2 * u)


def coque(B, L, Bm, fb, draft, m_haut, m_bas, m_pont, m_filet=None, wl=0.0, bow_up=0.3, stern_ratio=0.82, bow_pow=2.3, n=18, p_stern=0.42, transom_h=1.0):
    """Coque le long de X (poupe x = -L/2, étrave x = +L/2), ligne de flottaison z = wl, bordé jusqu'au livet du pont. Renvoie deux fonctions (z du pont, demi-largeur) de x."""
    def b_of(u):
        if u <= p_stern: return (Bm / 2) * (stern_ratio + (1 - stern_ratio) * (1 - (1 - u / p_stern) ** 2))
        return (Bm / 2) * max(0.0, 1 - ((u - p_stern) / (1 - p_stern)) ** bow_pow) ** 0.9
    def zd_of(u):
        return wl + fb * (1 + bow_up * u ** 2.4 + 0.10 * (1 - u) ** 3)
    def zk_of(u):
        return wl - draft * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.15 + 0.85 * u))) * (1 - 0.55 * max(0.0, (u - 0.8) / 0.2) ** 2)
    rows_lo, rows_up_a, rows_up_b, rows_up_c, deck = [], [], [], [], []
    for i in range(n + 1):
        u = i / n; x = -L / 2 + u * L; b = max(b_of(u), 0.001); zd = zd_of(u); zk = zk_of(u); tw = (wl - zk) / (zd - zk)
        def pt(t, sd):
            yy = b * (1 - (1 - t) ** 2.0) ** 0.62; return (x, sd * yy, zk + (zd - zk) * t)
        tl = [tw * j / 4 for j in range(5)]
        lo = [pt(t, -1) for t in reversed(tl)] + [pt(t, 1) for t in tl[1:]]          # bâbord ... quille ... tribord (ligne de flottaison à ligne de flottaison)
        # le lofting lo va de la flottaison droite (y<0) vers la quille puis flottaison gauche
        ts1 = tw + (0.80 - tw) * 0; t_cove0, t_cove1 = tw + (1 - tw) * 0.72, tw + (1 - tw) * 0.84
        up_a = lambda sd: [pt(tw + (t_cove0 - tw) * j / 2, sd) for j in range(3)]
        up_b = lambda sd: [pt(t_cove0 + (t_cove1 - t_cove0) * j / 1, sd) for j in range(2)]
        up_c = lambda sd: [pt(t_cove1 + (1 - t_cove1) * j / 2, sd) for j in range(3)]
        rows_lo.append(lo)
        rows_up_a.append((up_a(-1), up_a(1))); rows_up_b.append((up_b(-1), up_b(1))); rows_up_c.append((up_c(-1), up_c(1)))
        deck.append([(x, -b, zd), (x, b, zd)])
    B.loft(m_bas, rows_lo, smooth=True, caps=False, closed=False)
    for rows, mat in ((rows_up_a, m_haut), (rows_up_b, m_filet or m_haut), (rows_up_c, m_haut)):
        B.loft(mat, [r[0] for r in rows], smooth=True, caps=False, closed=False); B.loft(mat, [r[1] for r in rows], smooth=True, caps=False, closed=False)
    B.loft(m_pont, deck, smooth=False, caps=False, closed=False)
    # tableau arrière (miroir) : polygone fermé
    r0 = rows_lo[0]; ring = [p for p in r0] + [rows_up_a[0][1][-1]] if False else None
    u0 = 0.0; x0 = -L / 2; b0 = b_of(0.0); zd0 = zd_of(0.0); zk0 = zk_of(0.0)
    poly = [(x0, -b0 * (1 - (1 - t) ** 2.0) ** 0.62, zk0 + (zd0 - zk0) * t) for t in [j / 8 for j in range(9)]] + [(x0, b0 * (1 - (1 - t) ** 2.0) ** 0.62, zk0 + (zd0 - zk0) * t) for t in [j / 8 for j in reversed(range(9))]]
    B.ngon(m_haut, poly)
    return (lambda x: zd_of((x + L / 2) / L)), (lambda x: b_of((x + L / 2) / L))


def voilier(B, x, y, yaw=0.0, L=10.5, couleur='#f2f2ee', filet='#1f3c6e', pont='#b89c70', bache='#1f3c6e', voile=False, z0=0.0, cale=False, wl=0.0, bordeaux=False):
    """Voilier de croisière (monocoque) : coque, rouf vitré, cockpit, mât, bôme, enrouleur de génois, haubans, filières, bouées. Origine au milieu du flotteur, proue vers +X (avant rotation yaw).
    cale=True : bateau sorti de l'eau (flottaison à z0 + 1,05 m, quille visible, bers), sinon z0 = niveau de l'eau."""
    Bm = L * 0.34; fb = L * 0.085; dr = L * 0.14
    haut = paint(couleur, 0.22, coat=0.8, bev=0, spec=0.6, name='gelcoat'); stripe = paint(filet, 0.3, coat=0.6, bev=0); anti = paint('#7a2b22' if not bordeaux else '#2a2f3a', 0.7, bev=0); teck = decking(pont, 'X', 0.07)
    alu = metal('#cfd3d8', 0.3); inox = metal('#b9bec4', 0.25); verre_ = verre('#10202c'); cov = paint(bache, 0.8, bev=0, spec=0.15); blanc = paint('#f4f2ec', 0.5, bev=0)
    with B.at(x, y, z0 + (1.05 if cale else 0.0), yaw=yaw):
        zd, bh = coque(B, L, Bm, fb, dr, haut, anti, teck, stripe, wl=wl)
        # rouf (cabine)
        xr0, xr1 = -0.06 * L, 0.24 * L; hz = 0.55 + 0.02 * L
        zb = lambda xx: zd(xx)
        B.prism_xz(haut, [(xr0, zb(xr0) - 0.05), (xr0, zb(xr0) + hz), (xr1 - 0.25, zb(xr1) + hz - 0.05), (xr1 + 0.2, zb(xr1) + 0.05), (xr1 + 0.2, zb(xr1) - 0.05)], -Bm * 0.31, Bm * 0.31)
        B.prism_xz(teck, [(xr0 + 0.05, zb(xr0) + hz), (xr1 - 0.3, zb(xr1) + hz - 0.05), (xr1 - 0.28, zb(xr1) + hz - 0.02), (xr0 + 0.05, zb(xr0) + hz + 0.03)], -Bm * 0.31 + 0.04, Bm * 0.31 - 0.04)
        for sd in (-1, 1):
            B.prism_xz(verre_, [(xr0 + 0.3, zb(xr0) + 0.28), (xr0 + 0.3, zb(xr0) + hz - 0.14), (xr1 - 0.5, zb(xr1) + hz - 0.2), (xr1 - 0.4, zb(xr1) + 0.28)], sd * Bm * 0.31 - (0.01 if sd > 0 else -0.02), sd * Bm * 0.31 + (0.02 if sd > 0 else -0.01))
        B.prism_xz(verre_, [(xr1 - 0.3, zb(xr1) + hz - 0.12), (xr1 + 0.18, zb(xr1) + 0.08), (xr1 + 0.2, zb(xr1) + 0.1), (xr1 - 0.28, zb(xr1) + hz - 0.05)], -Bm * 0.22, Bm * 0.22)
        B.box(blanc, xr1 + 0.35, xr1 + 1.0, -0.35, 0.35, zd(xr1 + 0.6), zd(xr1 + 0.6) + 0.08)   # panneau avant
        # cockpit : banquettes et table
        xc0, xc1 = -0.44 * L, -0.08 * L
        for sd in (-1, 1):
            B.box(teck, xc0, xc1, sd * (Bm * 0.5 - 0.5), sd * (Bm * 0.5 - 0.12) if sd > 0 else sd * (Bm * 0.5 - 0.12), zd(xc0), zd(xc0) + 0.30) if False else None
            ya, yb = sorted((sd * (Bm * 0.5 - 0.62), sd * (Bm * 0.5 - 0.10)))
            B.box(teck, xc0, xc1, ya, yb, zd(xc0) + 0.01, zd(xc0) + 0.32)
        B.box(haut, xc1 - 0.1, xc1 + 0.05, -Bm * 0.5 + 0.12, Bm * 0.5 - 0.12, zd(xc1), zd(xc1) + 0.42)
        # barre à roue
        wx = xc0 + 1.2; B.cyl(inox, (wx, 0, zd(wx)), (wx, 0, zd(wx) + 0.9), 0.03, 0.03, 6); B.tube(inox, [(wx - 0.02 + 0.32 * math.cos(2 * math.pi * i / 14), 0.0 + 0.05 * math.sin(0), zd(wx) + 1.0 + 0.32 * math.sin(2 * math.pi * i / 14)) for i in range(15)], 0.012, seg=4) if False else None
        # mât, bôme, enrouleur
        mx = 0.06 * L + 0.5; mh = 1.0 * L; zm = zd(mx) + hz
        B.cyl(alu, (mx, 0, zm - hz), (mx, 0, zm + mh), 0.075, 0.045, 8)
        for hh in (0.35, 0.62):   # barres de flèche
            zz = zm + mh * hh; B.box(alu, mx - 0.03, mx + 0.03, -0.55, 0.55, zz, zz + 0.035)
        bz = zm + 0.55
        if voile:
            vo = paint('#f3efe2', 0.9, bev=0, spec=0.1)
            pts = lambda t: [(mx - 0.1 - (mx + 0.1 - (-0.40 * L)) * (1 - j / 4) * (t) , 0, 0) for j in range(5)]
            rings = []
            for j in range(7):   # voile de grand-voile : triangle (écoute, point d'amure, tête) avec ventre
                v = j / 6.0; z = bz + (mh * 0.88 - 0.55) * v; ln = (mx - 0.1) - (-0.42 * L) * 1.0; xl = (mx - 0.1) - ln * (1 - v) ** 1.0
                rings.append([(mx - 0.1, 0.0, z), (mx - 0.1 - (mx - 0.1 - xl) * 0.5, 0.14 * math.sin(math.pi * 0.5) * (1 - v) * 1.2, z), (xl, 0.0, z)])
            B.loft(vo, rings, smooth=True, caps=False, closed=False)
            B.cyl(alu, (mx - 0.1, 0, bz), (-0.42 * L, 0, bz - 0.05), 0.05, 0.05, 8)
        else:
            B.cyl(alu, (mx - 0.12, 0, bz), (-0.43 * L, 0, bz - 0.08), 0.055, 0.055, 8)
            B.cyl(cov, (mx - 0.14, 0, bz + 0.09), (-0.41 * L, 0, bz + 0.04), 0.17, 0.17, 10)
        bx = 0.47 * L
        B.cyl(blanc, (bx - 0.05, 0, zd(bx) + 0.4), (mx + 0.05, 0, zm + mh * 0.82), 0.1, 0.07, 8)   # génois enroulé
        # haubanage
        B.tube(inox, [(bx, 0, zd(bx) + 0.1), (mx, 0, zm + mh * 0.97)], 0.011, seg=4); B.tube(inox, [(-0.5 * L + 0.05, 0, zd(-0.5 * L) + 0.1), (mx, 0, zm + mh * 0.97)], 0.011, seg=4)
        for sd in (-1, 1):
            B.tube(inox, [(mx, sd * 0.1, zm + mh * 0.62), (mx - 0.1, sd * (Bm * 0.5 - 0.05), zd(mx) + 0.05)], 0.009, seg=4)
            B.tube(inox, [(mx, sd * 0.1, zm + mh * 0.97), (mx + 0.05, sd * 0.45, zm + mh * 0.62)], 0.008, seg=4)
        # filières et chandeliers
        for sd in (-1, 1):
            xs = [-0.45 * L + i * 0.9 for i in range(int((0.9 * L) / 0.9) + 1)]
            for xx in xs:
                if xx > 0.42 * L: continue
                yy = sd * (bh(xx) - 0.06); B.cyl(inox, (xx, yy, zd(xx)), (xx, yy, zd(xx) + 0.55), 0.011, 0.011, 4, caps=False)
            B.tube(inox, [(xx, sd * (bh(xx) - 0.06), zd(xx) + 0.5) for xx in xs if xx <= 0.42 * L], 0.007, seg=4)
        # bouées de défense, taquets, winches
        for sd in (-1, 1):
            for xx in (-0.2 * L, 0.05 * L, 0.3 * L):
                B.cyl(paint('#f2f2f0' if sd < 0 else '#d6d9de', 0.5, bev=0), (xx, sd * (bh(xx) + 0.14), zd(xx) - 0.55), (xx, sd * (bh(xx) + 0.14), zd(xx) - 0.05), 0.095, 0.095, 8)
        for sd in (-1, 1): B.cyl(inox, (xc0 + 0.6, sd * (Bm * 0.5 - 0.7), zd(xc0) + 0.32), (xc0 + 0.6, sd * (Bm * 0.5 - 0.7), zd(xc0) + 0.42), 0.09, 0.07, 8)
        if cale:   # quille d'aileron visible + bers
            B.prism_xz(anti, [(-0.06 * L, wl - 0.1), (0.14 * L, wl - 0.1), (0.08 * L, wl - dr - 0.35), (-0.02 * L, wl - dr - 0.35)], -0.06, 0.06)
            B.box(paint('#5b6068', 0.5, metal=0.7), -0.09 * L, 0.17 * L, -0.4, 0.4, wl - dr - 0.42, wl - dr - 0.35)
    return zd


def yacht(B, x, y, yaw=0.0, L=14.5, couleur='#f6f7fa', filet='#1c2a4a', z0=0.0, wl=0.0, pont='#b89c70', bordeaux=False):
    """Yacht à moteur (flybridge) : franc-bord élevé, grand rouf vitré, passerelle, arche radar, plage arrière avec annexe, bossoirs. Proue vers +X."""
    Bm = L * 0.29; fb = L * 0.105; dr = L * 0.085
    haut = paint(couleur, 0.2, coat=0.9, bev=0, spec=0.7, name='gelcoat'); stripe = paint(filet, 0.25, coat=0.6, bev=0); anti = paint('#7a2b22' if not bordeaux else '#2a2f3a', 0.7, bev=0); teck = decking(pont, 'X', 0.07)
    verre_ = verre('#0e1b26'); inox = metal('#c4c8cc', 0.22); gris = paint('#d7dadf', 0.4, bev=0.01); coussin = paint('#e8dcc2', 0.7, bev=0.02); noir = paint('#25282d', 0.6, bev=0); blanc = paint('#f6f6f2', 0.4, bev=0.01)
    with B.at(x, y, z0, yaw=yaw):
        zd, bh = coque(B, L, Bm, fb, dr, haut, anti, teck, stripe, wl=wl, bow_up=0.26, stern_ratio=0.9, bow_pow=2.0, p_stern=0.5)
        # superstructure principale
        xa, xb = -0.33 * L, 0.19 * L; h1 = 2.15; w1 = Bm * 0.40
        B.prism_xz(haut, [(xa, zd(xa)), (xa, zd(xa) + h1), (xb - 0.5, zd(xb) + h1), (xb, zd(xb) + 0.15), (xb, zd(xb))], -w1, w1)
        for sd in (-1, 1):   # baies vitrées continues
            yy0, yy1 = (sd * w1 - 0.015, sd * w1 + 0.03) if sd > 0 else (sd * w1 - 0.03, sd * w1 + 0.015)
            B.prism_xz(verre_, [(xa + 0.5, zd(xa) + 0.75), (xa + 0.5, zd(xa) + 1.75), (xb - 1.2, zd(xb) + 1.75), (xb - 0.6, zd(xb) + 0.8)], yy0, yy1)
        B.prism_xz(verre_, [(xb - 0.52, zd(xb) + h1 - 0.15), (xb - 0.02, zd(xb) + 0.55), (xb + 0.0, zd(xb) + 0.62), (xb - 0.5, zd(xb) + h1 - 0.08)], -w1 * 0.8, w1 * 0.8)
        B.prism_xz(stripe, [(xa - 0.02, zd(xa) + h1 - 0.35), (xa - 0.02, zd(xa) + h1 - 0.15), (xb - 0.5, zd(xb) + h1 - 0.15), (xb - 0.25, zd(xb) + h1 - 0.35)], -w1 - 0.02, w1 + 0.02)
        # toit + flybridge
        zt = zd(xb) + h1
        xf0, xf1 = -0.22 * L, 0.06 * L; B.box(teck, xa - 0.05, xb - 0.45, -w1 - 0.1, w1 + 0.1, zd(xa) + h1, zd(xa) + h1 + 0.06)
        B.box(haut, xf0, xf1, -w1 * 0.8, w1 * 0.8, zd(xf0) + h1 + 0.06, zd(xf0) + h1 + 0.72)
        for sd in (-1, 1): B.box(verre_, xf0 + 0.2, xf1 - 0.05, sd * w1 * 0.8 - 0.02, sd * w1 * 0.8 + 0.02, zd(xf0) + h1 + 0.3, zd(xf0) + h1 + 0.62)
        B.prism_xz(verre_, [(xf1, zd(xf0) + h1 + 0.72), (xf1 + 0.55, zd(xf0) + h1 + 0.15), (xf1 + 0.58, zd(xf0) + h1 + 0.17), (xf1 + 0.05, zd(xf0) + h1 + 0.74)], -w1 * 0.7, w1 * 0.7)
        B.box(haut, xf0 - 0.1, xf1 + 0.2, -w1 * 0.9, w1 * 0.9, zd(xf0) + h1 + 0.72, zd(xf0) + h1 + 0.80)   # hard-top du poste de pilotage
        zr = zd(xf0) + h1 + 0.8
        for sd in (-1, 1):
            for xx in (xf0 + 0.1, xf1 + 0.1): B.cyl(inox, (xx, sd * w1 * 0.84, zr - 0.08), (xx, sd * w1 * 0.84, zr - 0.7), 0.025, 0.025, 6)
        # arche radar
        xa2 = xf0 + 0.4; B.tube(inox, [(xa2, -w1 * 0.8, zr), (xa2, -w1 * 0.8, zr + 0.9), (xa2, -0.4, zr + 1.35), (xa2, 0.4, zr + 1.35), (xa2, w1 * 0.8, zr + 0.9), (xa2, w1 * 0.8, zr)], 0.04, seg=6)
        B.cyl(gris, (xa2 + 0.1, 0, zr + 1.38), (xa2 + 0.1, 0, zr + 1.52), 0.26, 0.26, 12); B.cyl(inox, (xa2, 0.25, zr + 1.36), (xa2, 0.25, zr + 2.1), 0.016, 0.016, 5)
        # plage avant (coussins), rambardes, ancre
        xs0 = xb + 0.4; B.box(coussin, xs0, xs0 + 2.4, -Bm * 0.28, Bm * 0.28, zd(xs0) + 0.01, zd(xs0) + 0.20)
        for sd in (-1, 1):
            xs = [xb - 0.3 + i * 0.8 for i in range(int((0.48 * L - xb + 0.3) / 0.8))]
            for xx in xs:
                if xx > 0.43 * L: break
                yy = sd * (bh(xx) - 0.07); B.cyl(inox, (xx, yy, zd(xx)), (xx, yy, zd(xx) + 0.78), 0.016, 0.016, 5, caps=False)
            B.tube(inox, [(xx, sd * (bh(xx) - 0.07), zd(xx) + 0.74) for xx in xs if xx <= 0.43 * L], 0.012, seg=5)
        # cockpit arrière + plage de bain + annexe
        B.box(teck, -L / 2 - 1.0, -L / 2 + 0.05, -Bm * 0.36, Bm * 0.36, 0.28 + wl, 0.35 + wl)
        B.box(coussin, xa - 1.9, xa - 0.2, -w1 * 0.9, w1 * 0.9, zd(xa) + 0.01, zd(xa) + 0.34)
        with B.at(-L / 2 - 0.9, 0, 0.5 + wl):
            B.box(paint('#2a2e35', 0.9, bev=0.02), -1.5, 1.5, -0.55, 0.55, 0.0, 0.1) if False else None
            tub = paint('#7e8791', 0.75, bev=0.03)
            B.box(tub, -1.5, 1.5, -0.65, -0.35, 0.0, 0.3); B.box(tub, -1.5, 1.5, 0.35, 0.65, 0.0, 0.3); B.box(paint('#3b4048', 0.8, bev=0.02), -1.4, 1.4, -0.35, 0.35, 0.0, 0.14)
        for sd in (-1, 1):   # bouées
            for xx in (-0.22 * L, 0.0, 0.22 * L): B.cyl(paint('#f2f2f0', 0.5, bev=0), (xx, sd * (bh(xx) + 0.15), zd(xx) - 0.6), (xx, sd * (bh(xx) + 0.15), zd(xx) - 0.1), 0.1, 0.1, 8)
    return zd


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Véhicules
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def roue(B, cx, cy, cz, r=0.33, w=0.22, axe=1):
    pn = paint('#15171a', 0.85, bev=0.01); jante = metal('#b8bcc2', 0.3)
    s = 1 if cy > 0 else -1
    B.cyl(pn, (cx, cy - w / 2, cz), (cx, cy + w / 2, cz), r, r, 14)
    B.cyl(jante, (cx, cy + s * (w / 2 + 0.004) - 0.01 * s, cz), (cx, cy + s * (w / 2 + 0.014), cz), r * 0.62, r * 0.62, 12)
    B.cyl(paint('#2a2d31', 0.5, metal=0.5, bev=0), (cx, cy + s * (w / 2 + 0.01), cz), (cx, cy + s * (w / 2 + 0.03), cz), r * 0.16, r * 0.16, 8)


def voiture(B, x, y, yaw=0.0, couleur='#b33a32', kind='citadine', ev=False, z0=0.0, charge_flap=False):
    """Voiture 3D (profil extrudé + vitrages + roues). Avant vers +X. kind : citadine, berline, suv, break, utilitaire."""
    P = {   # (longueur, largeur, [profil bas du corps], [profil cabine], z0 roue)
        'citadine': (3.95, 1.74, [(-1.98, 0.30), (-1.98, 0.84), (-1.3, 0.92), (1.1, 0.88), (1.98, 0.70), (1.98, 0.30)], [(-1.45, 0.90), (-1.05, 1.46), (0.45, 1.46), (1.20, 0.92)]),
        'berline': (4.6, 1.82, [(-2.3, 0.30), (-2.3, 0.88), (-1.55, 0.96), (1.25, 0.94), (2.3, 0.76), (2.3, 0.30)], [(-1.55, 0.96), (-0.92, 1.44), (0.50, 1.44), (1.30, 0.96)]),
        'suv': (4.55, 1.90, [(-2.27, 0.36), (-2.27, 1.0), (1.3, 1.02), (2.27, 0.84), (2.27, 0.36)], [(-2.0, 1.0), (-1.7, 1.66), (0.6, 1.68), (1.35, 1.02)]),
        'break': (4.6, 1.82, [(-2.3, 0.30), (-2.3, 0.90), (1.25, 0.94), (2.3, 0.76), (2.3, 0.30)], [(-2.2, 0.92), (-1.85, 1.44), (0.45, 1.46), (1.30, 0.96)]),
        'utilitaire': (5.0, 2.0, [(-2.5, 0.36), (-2.5, 1.20), (1.05, 1.22), (2.5, 0.90), (2.5, 0.36)], [(-2.5, 1.20), (-2.5, 2.35), (0.55, 2.35), (1.15, 1.45), (1.3, 1.24)]),
    }[kind]
    Lc, Wc, low, cab = P
    peint = paint(couleur, 0.28, coat=0.9, bev=0.02, spec=0.6, name='carrosserie'); verre_ = verre('#0c161e'); noir = paint('#1c1e22', 0.6, bev=0.01); phare = glow('#fff3cf', 5.0); feu = glow('#ff2a1a', 4.0)
    chrome = metal('#c8ccd0', 0.2)
    with B.at(x, y, z0, yaw=yaw):
        w2 = Wc / 2
        B.prism_xz(peint, low, -w2, w2)
        B.prism_xz(noir, [(low[0][0] + 0.05, 0.22), (low[0][0] + 0.05, 0.34), (low[-1][0] - 0.05, 0.34), (low[-1][0] - 0.05, 0.22)], -w2 + 0.08, w2 - 0.08)
        B.prism_xz(peint, cab, -w2 + 0.1, w2 - 0.1)
        zt = max(p[1] for p in cab)
        # vitrages latéraux (deux fenêtres) et pare-brise / lunette
        x0, z0c = cab[0]; x1, z1c = cab[1]; x2, z2c = cab[2]; x3, z3c = cab[3]; zb = max(z0c, z3c)
        for sd in (-1, 1):
            e = w2 - 0.1; ya, yb = (sd * e - 0.012, sd * e + 0.018) if sd > 0 else (sd * e - 0.018, sd * e + 0.012)
            xm = (x1 + x2) / 2 + 0.05
            B.prism_xz(verre_, [(x1 + 0.28, zt - 0.08), (x1 + 0.1, zb + 0.08), (xm - 0.08, zb + 0.08), (xm - 0.08, zt - 0.08)], ya, yb)
            B.prism_xz(verre_, [(xm + 0.08, zt - 0.08), (xm + 0.08, zb + 0.08), (x3 - 0.14, zb + 0.08), (x2 + 0.18, zt - 0.08)], ya, yb)
        d = Vector((x3 - x2, z3c - z2c)).normalized(); nx, nz = -d.y, d.x   # normale du pare-brise (vers l'extérieur/haut-avant)
        B.quad(verre_, (x2 + 0.1 + nx * 0.012, -w2 + 0.22, z2c - 0.05 + nz * 0.012), (x2 + 0.1 + nx * 0.012, w2 - 0.22, z2c - 0.05 + nz * 0.012), (x3 - 0.1 + nx * 0.012, w2 - 0.2, z3c + 0.06 + nz * 0.012), (x3 - 0.1 + nx * 0.012, -w2 + 0.2, z3c + 0.06 + nz * 0.012))
        if kind != 'utilitaire':
            d2 = Vector((x1 - x0, z1c - z0c)).normalized(); mx_, mz_ = d2.y, -d2.x
            B.quad(verre_, (x0 + 0.1 + mx_ * 0.012, -w2 + 0.22, z0c + 0.05 + mz_ * 0.012), (x0 + 0.1 + mx_ * 0.012, w2 - 0.22, z0c + 0.05 + mz_ * 0.012), (x1 + 0.1 + mx_ * 0.012, w2 - 0.2, z1c - 0.05 + mz_ * 0.012), (x1 + 0.1 + mx_ * 0.012, -w2 + 0.2, z1c - 0.05 + mz_ * 0.012))
        # phares, feux, calandre
        xf = low[-2][0]; xr = low[0][0]
        for sd in (-1, 1):
            B.box(phare, xf - 0.02, xf + 0.02, sd * w2 * 0.62 - 0.22, sd * w2 * 0.62 + 0.22, low[-2][1] - 0.18, low[-2][1] - 0.08)
            B.box(feu, xr - 0.02, xr + 0.02, sd * w2 * 0.66 - 0.2, sd * w2 * 0.66 + 0.2, low[1][1] - 0.2, low[1][1] - 0.08)
        B.box(noir, xf - 0.015, xf + 0.02, -w2 * 0.35, w2 * 0.35, 0.45, 0.68)
        # roues
        wb = Lc * 0.62; xf_w = Lc * 0.30 if kind != 'utilitaire' else Lc * 0.30; r = 0.33 if kind != 'suv' else 0.37
        for xw in (xf_w, xf_w - wb * 0.95):
            for sd in (-1, 1):
                roue(B, xw, sd * (w2 - 0.03), r, r, 0.24)
        B.prism_xz(noir, [(xf_w - 0.46, 0.40), (xf_w - 0.46 - 0.0, 0.62), (xf_w + 0.46, 0.62), (xf_w + 0.46, 0.40)], -w2 - 0.002, -w2 + 0.0) if False else None
        if ev:   # liseré bleu / vert sur le bas de caisse (voiture électrique)
            B.box(glow('#58e6a0', 1.5), -Lc * 0.28, Lc * 0.2, -w2 - 0.004, -w2 + 0.004, 0.44, 0.47)
    return Lc


def camion_citerne(B, x, y, yaw=0.0, couleur_cab='#f2f2ee', cuve='#d8dce0', z0=0.0, bande='#d9a21b'):
    """Camion-citerne routier : une cabine, châssis 3 essieux, citerne elliptique à 3 compartiments, passerelle, trou d'homme, tuyaux de dépotage. Avant vers +X."""
    cab = paint(couleur_cab, 0.3, coat=0.8, bev=0.02); noir = paint('#1c1e22', 0.6, bev=0.01); verre_ = verre('#0c161e'); alu = metal(cuve, 0.28); inox = metal('#bcc0c5', 0.25); chassis = paint('#2a2d31', 0.6, bev=0.01)
    jaune = paint(bande, 0.4, bev=0); rouge = paint('#b0231c', 0.5, bev=0.01)
    with B.at(x, y, z0, yaw=yaw):
        L = 10.2; w2 = 1.28
        B.box(chassis, -L / 2, L / 2 - 2.2, -0.55, 0.55, 0.75, 1.0)
        # cabine
        xc = L / 2 - 2.1
        B.prism_xz(cab, [(xc, 0.7), (xc, 3.0), (xc + 1.55, 3.05), (xc + 1.95, 2.25), (xc + 2.1, 1.15), (xc + 2.1, 0.7)], -w2, w2)
        B.prism_xz(verre_, [(xc + 1.58, 2.95), (xc + 1.94, 2.3), (xc + 1.96, 2.31), (xc + 1.6, 2.98)], -w2 + 0.15, w2 - 0.15)
        for sd in (-1, 1):
            yy = sd * w2; ya, yb = (yy - 0.012, yy + 0.02) if sd > 0 else (yy - 0.02, yy + 0.012)
            B.prism_xz(verre_, [(xc + 0.35, 2.85), (xc + 0.35, 1.75), (xc + 1.75, 1.75), (xc + 1.45, 2.85)], ya, yb)
            B.box(noir, xc + 0.15, xc + 0.3, ya - 0.04, yb + 0.04, 1.2, 2.8) if False else None
        B.box(noir, xc + 2.08, xc + 2.16, -w2 + 0.1, w2 - 0.1, 0.9, 1.25); B.box(glow('#fff3cf', 4.0), xc + 2.09, xc + 2.13, -w2 + 0.1, w2 - 0.1, 1.28, 1.38)
        B.box(rouge, xc + 0.0, xc + 2.1, -w2 - 0.005, w2 + 0.005, 1.05, 1.18)   # bandeau
        # citerne (section elliptique) sur le châssis
        rings = []
        for i in range(2):
            xx = -L / 2 + 0.15 + i * (L - 2.6)
            rings.append([(xx, math.cos(2 * math.pi * j / 20) * 1.1, 2.05 + math.sin(2 * math.pi * j / 20) * 0.95) for j in range(20)])
        B.loft(alu, rings, smooth=True, caps=True)
        for k_ in range(1, 3):
            xx = -L / 2 + 0.15 + k_ * (L - 2.6) / 3; B.cyl(inox, (xx, 0, 2.05), (xx + 0.001, 0, 2.05), 1.12, 1.12, 20, caps=False) if False else None
            B.tube(inox, [(xx, math.cos(2 * math.pi * j / 20) * 1.108, 2.05 + math.sin(2 * math.pi * j / 20) * 0.958) for j in range(21)], 0.025, seg=4, caps=False)
        B.box(jaune, -L / 2 + 0.2, L / 2 - 2.45, -1.105, 1.105, 1.60, 1.72) if False else None
        for sd in (-1, 1): B.box(jaune, -L / 2 + 0.3, L / 2 - 2.6, sd * 1.085 - 0.012, sd * 1.085 + 0.012, 1.75, 1.95)
        # passerelle et trous d'homme
        B.box(inox, -L / 2 + 0.3, L / 2 - 2.6, -0.28, 0.28, 3.0, 3.04)
        for k_ in range(3):
            xx = -L / 2 + 1.0 + k_ * 2.7; B.cyl(inox, (xx, 0, 2.98), (xx, 0, 3.16), 0.3, 0.27, 12); B.cyl(paint('#2a2d31', 0.5, metal=0.6, bev=0), (xx, 0, 3.16), (xx, 0, 3.19), 0.19, 0.19, 10)
        # arrière : coffre à tuyaux, vannes
        B.box(inox, -L / 2 - 0.05, -L / 2 + 0.5, -0.9, 0.9, 0.85, 1.55)
        B.tube(paint('#222428', 0.8, bev=0), [(-L / 2 + 0.2, 0.6, 1.2), (-L / 2 - 0.35, 0.8, 1.0), (-L / 2 - 0.9, 0.9, 0.5)], 0.06, seg=8)
        # roues : 1 essieu avant, 2 essieux arrière
        for xw in (xc + 1.05, -L / 2 + 1.75, -L / 2 + 3.1):
            for sd in (-1, 1): roue(B, xw, sd * (w2 - 0.12), 0.5, 0.5, 0.3)
        B.box(noir, -L / 2, L / 2 - 2.2, -w2, w2, 0.62, 0.78)
    return L


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Post-traitement
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def ombre_contact(png_in, png_out=None, ombre=0.22, flou=14, decal=(7, 9)):
    """Pas de post-traitement destructif : ajoute seulement une ombre portée diffuse sous la dalle (alpha), pour ancrer la coupe sur le fond sombre du panneau."""
    from PIL import Image, ImageFilter
    im = Image.open(png_in).convert('RGBA'); a = im.getchannel('A')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = a.filter(ImageFilter.GaussianBlur(flou)).point(lambda v: int(v * ombre)); sh.putalpha(m)
    sh2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh2.paste(sh, decal)
    out = Image.alpha_composite(sh2, im); out.save(png_out or png_in); return png_out or png_in


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Accessoires d'extérieur
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def arbre(B, x, y, h=5.5, r=1.8, z0=0.0, col='#3f6b2f', col2='#5b8a3a', tronc='#5a4330', graine=1):
    rnd = random.Random(graine); mt = paint(tronc, 0.9, bev=0); f1 = paint(col, 0.85, bev=0, spec=0.1); f2 = paint(col2, 0.85, bev=0, spec=0.1)
    B.cyl(mt, (x, y, z0), (x, y, z0 + h * 0.55), 0.14 * r / 1.8 + 0.05, 0.09, 7)
    for i in range(7):
        a = rnd.random() * 6.28; d = rnd.random() * r * 0.45; B.sph(f1 if i % 2 else f2, (x + math.cos(a) * d, y + math.sin(a) * d, z0 + h * (0.62 + 0.25 * rnd.random())), r * (0.55 + 0.25 * rnd.random()), seg=9, rings=5)


def buisson(B, x, y, r=0.7, z0=0.0, col='#4a7a35', graine=1):
    rnd = random.Random(graine); m = paint(col, 0.9, bev=0, spec=0.08)
    for i in range(3): B.sph(m, (x + (rnd.random() - 0.5) * r, y + (rnd.random() - 0.5) * r, z0 + r * 0.5 + rnd.random() * 0.2), r * (0.6 + 0.3 * rnd.random()), r * (0.6 + 0.3 * rnd.random()), r * 0.6, seg=8, rings=4)


def haie(B, x0, y0, x1, y1, h=1.1, e=0.7, z0=0.0, col='#3f6b2f'):
    """Haie taillée : boîte de section e ; le long de X si y0 == y1, sinon le long de Y."""
    m = paint(col, 0.9, bev=0.0, spec=0.08)
    if abs(y1 - y0) < 1e-6: B.box(m, min(x0, x1), max(x0, x1), y0 - e / 2, y0 + e / 2, z0, z0 + h)
    else: B.box(m, x0 - e / 2, x0 + e / 2, min(y0, y1), max(y0, y1), z0, z0 + h)


def lampadaire(B, x, y, h=7.0, z0=0.0, bras=1.4, yaw=0.0, col='#4a4f55'):
    m = paint(col, 0.5, metal=0.6, bev=0.01); led = glow('#fff6dc', 5.0)
    with B.at(x, y, z0, yaw=yaw):
        B.cyl(m, (0, 0, 0), (0, 0, h), 0.09, 0.06, 8); B.tube(m, [(0, 0, h), (0.15, 0, h + 0.35), (bras * 0.6, 0, h + 0.4), (bras, 0, h + 0.2)], 0.04, seg=6); B.box(m, bras - 0.35, bras + 0.35, -0.16, 0.16, h + 0.12, h + 0.24)
        B.box(led, bras - 0.3, bras + 0.3, -0.12, 0.12, h + 0.1, h + 0.12)


def poubelle(B, x, y, z0=0.0, col='#3d4a40'):
    m = paint(col, 0.6, bev=0.02); B.cyl(m, (x, y, z0), (x, y, z0 + 0.95), 0.27, 0.31, 12); B.cyl(paint('#2b312c', 0.6, bev=0), (x, y, z0 + 0.95), (x, y, z0 + 1.0), 0.32, 0.32, 12)


def banc(B, x, y, yaw=0.0, z0=0.0, L=1.8):
    w = decking('#a8845a', 'X', 0.08); m = metal('#555a60', 0.4)
    with B.at(x, y, z0, yaw=yaw):
        B.box(w, -L / 2, L / 2, -0.22, 0.2, 0.43, 0.47); B.box(w, -L / 2, L / 2, 0.16, 0.2, 0.47, 0.85)
        for sx in (-L / 2 + 0.15, L / 2 - 0.15): B.box(m, sx - 0.03, sx + 0.03, -0.2, 0.2, 0.0, 0.43)


def cone(B, x, y, z0=0.0):
    B.cyl(paint('#e8561c', 0.6, bev=0), (x, y, z0 + 0.02), (x, y, z0 + 0.7), 0.17, 0.04, 10); B.box(paint('#e8561c', 0.6, bev=0), x - 0.22, x + 0.22, y - 0.22, y + 0.22, z0, z0 + 0.03)
    B.cyl(paint('#f2f2ee', 0.5, bev=0), (x, y, z0 + 0.3), (x, y, z0 + 0.42), 0.115, 0.095, 10)


def bollard(B, x, y, z0=0.0, h=0.9, col='#f2c21a'):
    B.cyl(paint(col, 0.5, bev=0.01), (x, y, z0), (x, y, z0 + h), 0.09, 0.09, 8)


def marquage(B, pts_poly, col='#eeeeea', z=0.004, h=0.006):
    B.prism_xy(paint(col, 0.7, bev=0, spec=0.2), pts_poly, z, z + h)


def trait(B, x0, y0, x1, y1, w=0.12, col='#eeeeea', z=0.004):
    dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy); nx, ny = -dy / n * w / 2, dx / n * w / 2
    marquage(B, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col, z)


def caisse(B, x0, y0, x1, y1, z0, z1, mat_face, mat_dessus=None):
    B.box(mat_dessus or mat_face, x0, x1, y0, y1, z0, z1)
