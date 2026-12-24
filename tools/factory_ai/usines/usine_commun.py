#!/usr/bin/env python3
"""Noyau commun des usines (famille 5) : scène Blender à la projection EXACTE du jeu, coque du bâtiment (plan -> murs, toit, quai, annexe), matériaux, humains posés,
calques (jour, ombre, émission), meta.json, preuve de flux (grille de marche à 25 cm + flèches sur l'image).

Repère du PLAN (source unique) : u vers le bas-droite de l'écran, v vers le bas-gauche, en mètres, parcelle f2 = 20 x 10 m (2 x 1 cases), z vers le haut.
Repère Blender : (X, Y, Z) = (u - 10, 5 - v, z) : le centre de la parcelle est à l'origine (comme `blender_iso_gabarit.py`).
Orientation d'un objet : `hd` = cap en degrés dans le plan, 0 = vers +u, 90 = vers +v (sens horaire à l'écran) ; l'axe local +x de l'objet pointe vers son cap, +y est à sa gauche vue de dessus.

Ne se lance pas seul : importé par les scripts `blender_usine_<type>.py`.
"""
import os, sys, math, json, random, copy, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); FA = os.path.dirname(HERE); sys.path.insert(0, FA); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix
import blender_guichets_lib as L
import blender_iso_gabarit as GAB
import blender_humains as H

REPO = os.path.dirname(os.path.dirname(FA))
PARC = (20.0, 10.0)          # parcelle f2 en m (u, v)
CX, CY = PARC[0] / 2, PARC[1] / 2
FZ = 1.15                    # hauteur du quai / du plancher du hall (camion sec : 46 pouces = 1,17 m, source S4)
HEURE_SOLEIL = L.SOLEIL


def hexlin(h, a=1.0):
    return L.hexlin(h, a)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Matériaux propres aux usines (nœuds procéduraux en coordonnées monde)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def _hz(nt, pos):
    """Coordonnée horizontale d'un mur aligné sur X ou sur Y : X + Y (une des deux est constante le long du mur)."""
    sp = L._n(nt, 'ShaderNodeSeparateXYZ'); L._l(nt, pos, sp.inputs[0])
    ad = L._n(nt, 'ShaderNodeMath', operation='ADD'); L._l(nt, sp.outputs['X'], ad.inputs[0]); L._l(nt, sp.outputs['Y'], ad.inputs[1])
    return sp, ad


def brique(c1='#a9553a', c2='#8a4330', mortier='#cfc7b6', echelle=1.0, name='brique'):
    k = ('brique', c1, c2, mortier, echelle)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt); sp, ad = _hz(nt, pos)
    cb = L._n(nt, 'ShaderNodeCombineXYZ'); L._l(nt, ad.outputs[0], cb.inputs['X']); L._l(nt, sp.outputs['Z'], cb.inputs['Y'])
    br = L._n(nt, 'ShaderNodeTexBrick'); L._l(nt, cb.outputs[0], br.inputs['Vector'])
    br.inputs['Scale'].default_value = 1.0 / (0.215 * echelle)      # brique de 21,5 cm x 6,5 cm (+ joint)
    br.inputs['Color1'].default_value = hexlin(c1); br.inputs['Color2'].default_value = hexlin(c2); br.inputs['Mortar'].default_value = hexlin(mortier)
    br.inputs['Mortar Size'].default_value = 0.025; br.inputs['Bias'].default_value = 0.0; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 0.30
    n1 = L._noise(nt, pos, 1.3, 5); mx = L._mixc(nt, 0.35, br.outputs['Color'], (0.45, 0.42, 0.38, 1.0), 'MULTIPLY'); L._l(nt, n1.outputs['Fac'], mx.inputs[0]); mx.inputs[0].default_value = 0.25
    L._l(nt, mx.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.88, Specular_IOR_Level=0.2)
    bmp = L._n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.9; bmp.inputs['Distance'].default_value = 0.012; L._l(nt, br.outputs['Fac'], bmp.inputs['Height']); L._l(nt, bmp.outputs[0], p.inputs['Normal'])
    L.MAT[k] = m; return m


def crepi(col='#e2d9c2', patine=0.35, name='crepi'):
    """Enduit patiné : grain, taches larges, coulures verticales (bruit étiré en Z)."""
    k = ('crepi', col, patine)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt); sp, ad = _hz(nt, pos)
    base = hexlin(col); dark = tuple(c * 0.62 for c in base[:3]) + (1,)
    cb = L._n(nt, 'ShaderNodeCombineXYZ'); L._l(nt, ad.outputs[0], cb.inputs['X']); L._l(nt, sp.outputs['Z'], cb.inputs['Y'])
    mp = L._n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 0.16, 1.0); L._l(nt, cb.outputs[0], mp.inputs['Vector'])   # coulures : étiré en hauteur
    nz = L._n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.65; L._l(nt, mp.outputs[0], nz.inputs['Vector'])
    rp = L._n(nt, 'ShaderNodeMapRange'); L._l(nt, nz.outputs['Fac'], rp.inputs['Value']); rp.inputs['From Min'].default_value = 0.45; rp.inputs['From Max'].default_value = 0.8; rp.inputs['To Max'].default_value = patine
    gz = L._n(nt, 'ShaderNodeMapRange'); L._l(nt, sp.outputs['Z'], gz.inputs['Value']); gz.inputs['From Min'].default_value = 0.0; gz.inputs['From Max'].default_value = 1.4; gz.inputs['To Min'].default_value = 0.55; gz.inputs['To Max'].default_value = 0.0   # salissure au pied
    ssum = L._n(nt, 'ShaderNodeMath', operation='ADD'); L._l(nt, rp.outputs[0], ssum.inputs[0]); L._l(nt, gz.outputs[0], ssum.inputs[1])
    mx = L._mixc(nt, ssum.outputs[0], base, dark); n2 = L._noise(nt, pos, 22, 4); mg = L._mixc(nt, 0.2, mx.outputs[2], (0.6, 0.6, 0.6, 1), 'MULTIPLY'); L._l(nt, n2.outputs['Color'], mg.inputs[7])
    L._l(nt, mg.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.9, Specular_IOR_Level=0.15)
    bmp = L._n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25; bmp.inputs['Distance'].default_value = 0.01; L._l(nt, n2.outputs['Fac'], bmp.inputs['Height']); L._l(nt, bmp.outputs[0], p.inputs['Normal'])
    L.MAT[k] = m; return m


def tole_nervuree(col='#8f969c', pas=0.25, rough=0.42, metal=0.55, patine=0.3, name='tole'):
    """Bardage nervuré vertical, avec salissures qui coulent depuis le haut."""
    k = ('tole', col, pas, patine)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt); sp, ad = _hz(nt, pos)
    d = L._n(nt, 'ShaderNodeMath', operation='DIVIDE'); L._l(nt, ad.outputs[0], d.inputs[0]); d.inputs[1].default_value = pas
    sn = L._n(nt, 'ShaderNodeMath', operation='PINGPONG'); L._l(nt, d.outputs[0], sn.inputs[0]); sn.inputs[1].default_value = 0.5
    base = hexlin(col); dark = tuple(c * 0.55 for c in base[:3]) + (1,)
    cb = L._n(nt, 'ShaderNodeCombineXYZ'); L._l(nt, ad.outputs[0], cb.inputs['X']); L._l(nt, sp.outputs['Z'], cb.inputs['Y'])
    mp = L._n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.0, 0.25, 1.0); L._l(nt, cb.outputs[0], mp.inputs['Vector'])
    nz = L._n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 5.0; L._l(nt, mp.outputs[0], nz.inputs['Vector'])
    rp = L._n(nt, 'ShaderNodeMapRange'); L._l(nt, nz.outputs['Fac'], rp.inputs['Value']); rp.inputs['From Min'].default_value = 0.5; rp.inputs['From Max'].default_value = 0.78; rp.inputs['To Max'].default_value = patine
    mx = L._mixc(nt, rp.outputs[0], base, dark); n1 = L._noise(nt, pos, 0.9, 4); mg = L._mixc(nt, 0.18, mx.outputs[2], (0.7, 0.7, 0.7, 1), 'MULTIPLY'); L._l(nt, n1.outputs['Color'], mg.inputs[7])
    L._l(nt, mg.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=rough, Metallic=metal)
    bmp = L._n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.7; bmp.inputs['Distance'].default_value = 0.035; L._l(nt, sn.outputs[0], bmp.inputs['Height']); L._l(nt, bmp.outputs[0], p.inputs['Normal'])
    L.MAT[k] = m; return m


def toit_joint(col='#7c858c', pas=0.65, axe='X', patine=0.35, name='toit'):
    """Toit en bac acier à joints debout ; les joints courent selon la pente (perpendiculaire au faîtage). axe = axe monde le long duquel varie l'espacement des joints."""
    k = ('toitj', col, pas, axe, patine)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt); sp = L._n(nt, 'ShaderNodeSeparateXYZ'); L._l(nt, pos, sp.inputs[0])
    d = L._n(nt, 'ShaderNodeMath', operation='DIVIDE'); L._l(nt, sp.outputs[axe], d.inputs[0]); d.inputs[1].default_value = pas
    sn = L._n(nt, 'ShaderNodeMath', operation='PINGPONG'); L._l(nt, d.outputs[0], sn.inputs[0]); sn.inputs[1].default_value = 0.5
    base = hexlin(col); n1 = L._noise(nt, pos, 0.7, 5); n2 = L._noise(nt, pos, 6.0, 4)
    mx = L._mixc(nt, n1.outputs['Fac'], tuple(c * 0.7 for c in base[:3]) + (1,), tuple(min(1, c * 1.12) for c in base[:3]) + (1,))
    sm = L._mixc(nt, 0.0, mx.outputs[2], (0.22, 0.30, 0.16, 1.0)); L._l(nt, n2.outputs['Fac'], sm.inputs[0]); sm.inputs[0].default_value = 0.0                 # mousse discrète
    rp = L._n(nt, 'ShaderNodeMapRange'); L._l(nt, n2.outputs['Fac'], rp.inputs['Value']); rp.inputs['From Min'].default_value = 0.6; rp.inputs['From Max'].default_value = 0.8; rp.inputs['To Max'].default_value = patine
    sm2 = L._mixc(nt, rp.outputs[0], mx.outputs[2], (0.2, 0.26, 0.15, 1.0)); L._l(nt, sm2.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.42, Metallic=0.5)
    bmp = L._n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6; bmp.inputs['Distance'].default_value = 0.025; L._l(nt, sn.outputs[0], bmp.inputs['Height']); L._l(nt, bmp.outputs[0], p.inputs['Normal'])
    L.MAT[k] = m; return m


def epoxy(col='#8e9a8c', var=0.12, joints=3.0, name='epoxy'):
    """Sol de hall : résine lisse, légers reflets, joints de dilatation tous les `joints` m, traces de roues."""
    k = ('epoxy', col, var, joints)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt)
    n1 = L._noise(nt, pos, 0.35, 5); n2 = L._noise(nt, pos, 9.0, 4)
    base = hexlin(col); dark = tuple(c * (1 - var * 2.2) for c in base[:3]) + (1,); lite = tuple(min(1, c * (1 + var)) for c in base[:3]) + (1,)
    mx = L._mixc(nt, n1.outputs['Fac'], dark, lite); sp = L._n(nt, 'ShaderNodeSeparateXYZ'); L._l(nt, pos, sp.inputs[0])
    def lines(axis):
        d = L._n(nt, 'ShaderNodeMath', operation='DIVIDE'); L._l(nt, sp.outputs[axis], d.inputs[0]); d.inputs[1].default_value = joints
        f = L._n(nt, 'ShaderNodeMath', operation='FRACT'); L._l(nt, d.outputs[0], f.inputs[0]); lo = L._n(nt, 'ShaderNodeMath', operation='LESS_THAN'); L._l(nt, f.outputs[0], lo.inputs[0]); lo.inputs[1].default_value = 0.012 / joints * 2.5; return lo
    a, b = lines('X'), lines('Y'); s = L._n(nt, 'ShaderNodeMath', operation='MAXIMUM'); L._l(nt, a.outputs[0], s.inputs[0]); L._l(nt, b.outputs[0], s.inputs[1])
    mj = L._mixc(nt, s.outputs[0], mx.outputs[2], tuple(c * 0.45 for c in base[:3]) + (1,))
    L._l(nt, mj.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.38, Specular_IOR_Level=0.55, Coat_Weight=0.15)
    bmp = L._n(nt, 'ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15; bmp.inputs['Distance'].default_value = 0.004; L._l(nt, n2.outputs['Fac'], bmp.inputs['Height']); L._l(nt, bmp.outputs[0], p.inputs['Normal'])
    L.MAT[k] = m; return m


def bois_palette(col='#b58a55', name='bois'):
    k = ('bois', col)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt)
    mp = L._n(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14.0, 1.0, 1.0); L._l(nt, pos, mp.inputs['Vector'])
    nz = L._n(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 6.0; L._l(nt, mp.outputs[0], nz.inputs['Vector'])
    base = hexlin(col); mx = L._mixc(nt, nz.outputs['Fac'], tuple(c * 0.62 for c in base[:3]) + (1,), tuple(min(1, c * 1.15) for c in base[:3]) + (1,))
    L._l(nt, mx.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.8, Specular_IOR_Level=0.2)
    L.MAT[k] = m; return m


def glow(col, strength=6.0):
    """Matériau émissif nommé `glow_*` : seul type de matériau conservé par la passe d'émission (calque de nuit)."""
    return L.paint(col, 0.5, emit=strength, bev=0, name='glow_' + col.lstrip('#') + '_%g' % strength)


def plastique(col, rough=0.38, coat=0.3, name=None):
    return L.paint(col, rough, coat=coat, bev=0.01, spec=0.5, name=name or 'pl_' + col.lstrip('#'))


def film_etirable(name='film'):
    k = ('film',)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); L._set(p, Base_Color=(0.9, 0.95, 1.0, 1.0), Roughness=0.08, Alpha=0.14, Specular_IOR_Level=0.9); L.MAT[k] = m; return m


def vitre_ext(name='vitre'):
    k = ('vitre_ext',)
    if k in L.MAT: return L.MAT[k]
    m, nt, p = L._nt(name); pos, nor = L._pos(nt); sp = L._n(nt, 'ShaderNodeSeparateXYZ'); L._l(nt, pos, sp.inputs[0])
    g = L._n(nt, 'ShaderNodeMapRange'); L._l(nt, sp.outputs['Z'], g.inputs['Value']); g.inputs['From Min'].default_value = 0.0; g.inputs['From Max'].default_value = 9.0
    mx = L._mixc(nt, g.outputs[0], hexlin('#1d3447'), hexlin('#6a95b8'))
    L._l(nt, mx.outputs[2], p.inputs['Base Color']); L._set(p, Roughness=0.03, Specular_IOR_Level=1.0, IOR=1.5, Metallic=0.2)
    em = L._n(nt, 'ShaderNodeEmission')   # léger éclairage intérieur chaud pour lire des fenêtres « habitées » en journée
    L.MAT[k] = m; return m


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Scène
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
class Scene:
    """Une scène d'usine à rendre. mode : 'ext' (bâtiment fermé) ou 'int' (coupe : toit et murs avant ôtés, soubassement 0,5 m). passe : 'jour', 'ombre', 'emission'."""

    def __init__(self, plan, mode='ext', ppc=396, samples=32, threads=2, passe='jour', graine=7):
        self._acteurs_diff = []; self.plan = plan; self.mode = mode; self.ppc = ppc; self.passe = passe; self.samples = samples; self.meta = []; self.actors = []; self.seed = graine
        self.rnd = random.Random(graine)
        self.cam = GAB.camera((2, 1), ppc, plan.get('haut_m', 14.0), marge_px=int(24 * ppc / 396))
        res = self.cam['res']
        bpy.ops.wm.read_factory_settings(use_empty=True)
        L.MAT.clear(); H._MATS.clear()
        sc = bpy.context.scene; self.sc = sc
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = passe != 'emission'; c.denoiser = 'OPENIMAGEDENOISE'; c.seed = graine
        c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 6
        c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.sample_clamp_indirect = 6.0; c.filter_width = 1.2
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
        sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
        sc.render.image_settings.compression = 15
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
        cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.ortho_scale = self.cam['ortho_scale']; cd.clip_start = 1.0; cd.clip_end = 2000
        co = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(co); sc.camera = co; self.camobj = co
        co.rotation_euler = tuple(math.radians(x) for x in self.cam['rotation_deg']); co.location = tuple(self.cam['location'] if True else (0, 0, 0))
        cd.shift_x = 0.0; cd.shift_y = self.cam['shift_y']; bpy.context.view_layer.update()
        y0 = self.pix((0, 0, 0))[1]
        if abs(y0 - self.cam['yc']) > 1.0:
            cd.shift_y = -cd.shift_y; bpy.context.view_layer.update(); y0 = self.pix((0, 0, 0))[1]
        assert abs(y0 - self.cam['yc']) <= 1.0, ('caméra : rangée du centre', y0, self.cam['yc'])
        self.B = L.Builder('usine')
        self.mats = {}
        self._lumiere()

    # --- projection / coordonnées ---------------------------------------------------------------------------------------------------------------------------------
    def pix(self, p):
        from bpy_extras.object_utils import world_to_camera_view
        v = world_to_camera_view(self.sc, self.camobj, Vector(p)); return v.x * self.cam['res'][0], (1 - v.y) * self.cam['res'][1]

    @staticmethod
    def w(u, v, z=0.0):
        """Plan (u, v, z) -> monde Blender."""
        return (u - CX, CY - v, z)

    def pix_plan(self, u, v, z=0.0):
        return self.pix(self.w(u, v, z))

    def _lumiere(self):
        sc = self.sc
        if self.passe == 'emission':
            wd = bpy.data.worlds.new('noir'); wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0, 0, 0, 1); bg.inputs['Strength'].default_value = 0.0; sc.world = wd
            return
        # lumière chaude (≈ 4 500 K) sur les faces éclairées, ciel froid (≈ 7 500 K) à l'ombre : cap Anno (D5)
        sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 4.3; sd.angle = math.radians(3.0); sd.color = (1.0, 0.90, 0.74)
        so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = HEURE_SOLEIL.to_track_quat('-Z', 'Y').to_euler()
        wd = bpy.data.worlds.new('ciel'); wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
        bg.inputs['Color'].default_value = (0.50, 0.64, 0.90, 1); bg.inputs['Strength'].default_value = 0.85; sc.world = wd

    # --- géométrie plan -------------------------------------------------------------------------------------------------------------------------------------------
    @contextlib.contextmanager
    def at(self, u, v, z=0.0, hd=0.0, s=1.0):
        X, Y, Z = self.w(u, v, z)
        with self.B.at(X, Y, Z, yaw=-hd, s=s):
            yield self.B

    def bx(self, mat, u0, u1, v0, v1, z0, z1):
        self.B.box(mat, u0 - CX, u1 - CX, CY - v1, CY - v0, z0, z1)

    def cyl_v(self, mat, u, v, z0, z1, r0, r1=None, seg=24, caps=True):
        X, Y, _ = self.w(u, v); self.B.cyl(mat, (X, Y, z0), (X, Y, z1), r0, r1, seg, caps)

    def poly(self, mat, pts_uv, z0, z1):
        self.B.prism_xy(mat, [(u - CX, CY - v) for u, v in pts_uv], z0, z1)

    def tube_uv(self, mat, pts, r, seg=8):
        self.B.tube(mat, [self.w(*p) for p in pts], r, seg=seg)

    def reg(self, ident, kind, u, v, z=0.0, hd=0.0, raison='', **kw):
        e = dict(id=ident, kind=kind, u=round(u, 3), v=round(v, 3), z=round(z, 3), hd=round(hd, 1), raison=raison); e.update(kw); self.meta.append(e); return e

    def finish(self):
        """Matérialise la géométrie, puis les acteurs (`show_pose` purge les orphelins : les matériaux doivent déjà être portés par des maillages)."""
        objs = self.B.finish()
        for ob in objs: ob.visible_shadow = True
        for (spec, pose, u, v, z, hd, frame, ctx) in self._acteurs_diff:
            a = H.Actor(spec); H.show_pose(a, pose, frame, ctx)
            X, Y, Z = self.w(u, v, z); phi = math.degrees(math.atan2(-math.sin(math.radians(hd)), math.cos(math.radians(hd))))
            # direction monde du regard (cos hd, -sin hd) ; le local +Y de l'acteur doit pointer là : rotation z = phi - 90
            a.root.location = (X, Y, Z); a.root.rotation_euler = (0, 0, math.radians(phi - 90)); self.actors.append(a)
        self._acteurs_diff = []
        return objs

    # --- humains posés ---------------------------------------------------------------------------------------------------------------------------------------------
    def humain(self, ident, spec, pose, u, v, z, hd, frame=0, ctx=None, verbe='', poste='', outil='', tenue='', zone='int', sol='plancher'):
        """Pose un acteur de `blender_humains` (maillage articulé) : pieds en (u, v, z), cap hd (le visage regarde vers hd). Construit à `finish()`."""
        self._acteurs_diff.append((spec, pose, u, v, z, hd, frame, ctx))
        return self.reg(ident, 'humain', u, v, z, hd, raison=verbe, metier=spec['id'], pose=pose, poste=poste, outil=outil, tenue=tenue, verbe=verbe, zone=zone, sol=sol, taille_m=round(1.75 * spec.get('body', {}).get('k', 1.0), 2))

    # --- rendu -----------------------------------------------------------------------------------------------------------------------------------------------------
    def _remplace_materiaux_emission(self):
        noir = L.paint('#000000', 1.0, bev=0, spec=0.0, name='noir_mat')
        for ob in bpy.data.objects:
            if ob.type != 'MESH': continue
            for i, ms in enumerate(ob.material_slots):
                if ms.material and not ms.material.name.startswith('glow'):
                    ms.material = noir

    def preparer_passe(self):
        sc = self.sc
        if self.passe == 'emission':
            self._remplace_materiaux_emission()
        elif self.passe == 'ombre':
            # ombres seules : tout est invisible à la caméra mais projette ; un plan récepteur d'ombre (60 x 60 m) reçoit les ombres, y compris hors parcelle
            for ob in bpy.data.objects:
                if ob.type == 'MESH': ob.visible_camera = False
            me = bpy.data.meshes.new('sol_ombre'); me.from_pydata([(-30, -30, 0.002), (30, -30, 0.002), (30, 30, 0.002), (-30, 30, 0.002)], [], [(0, 1, 2, 3)])
            ob = bpy.data.objects.new('sol_ombre', me); sc.collection.objects.link(ob); ob.is_shadow_catcher = True
            sc.cycles.use_denoising = True

    def rendre(self, chemin):
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        self.preparer_passe()
        self.sc.render.filepath = chemin; bpy.ops.render.render(write_still=True); return chemin

    def verifier_projection(self):
        a = self.pix((0, 0, 0)); b = self.pix((10, 0, 0)); c = self.pix((0, 10, 0)); h = self.pix((0, 0, 10)); d = self.pix((10, 10, 0))
        pente_x = (b[1] - a[1]) / (b[0] - a[0]); pente_y = (c[1] - a[1]) / (c[0] - a[0]); pxv = (a[1] - h[1]) / 10.0
        ppm = self.ppc / (10 * math.sqrt(2)); att_v = 8.091 * self.ppc / 132
        ok = abs(pente_x - 0.5) < 0.003 and abs(pente_y + 0.5) < 0.003 and abs(d[0] - a[0] - self.ppc) < 0.01 * self.ppc and abs(pxv - att_v) < 0.01 * att_v
        return ok, dict(pente_x=round(pente_x, 4), pente_y=round(pente_y, 4), diag_case_px=round(d[0] - a[0], 2), px_par_m_vertical=round(pxv, 3), attendu_vertical=round(att_v, 3), px_par_m_sol=round(ppm, 3), res=self.cam['res'])
