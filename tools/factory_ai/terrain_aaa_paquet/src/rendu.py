"""Rendu Cycles (bpy) d'une tuile de terrain : maillage = champ de hauteur (vrai relief : bordures, joints, fissures), albédo / rugosité en textures,
caméra EXACTE du jeu (ortho 60° / 45°, pente 0,500, 28 px/m ; blender_iso_gabarit.py), soleil du jeu (0,80 ; 0,35 ; -0,70), ciel d'ambiance (occlusion douce naturelle).
Sortie : PNG RVBA ppc x ppc/2 (rendu direct, sans réduction : 396 = x1, 792 = x2, 1584 = x4). Aucune dépendance hors numpy et bpy (ni PIL, ni scipy)."""
import os, sys, math, time, importlib.util
import numpy as np
import bpy
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))
for _d in (ICI, os.path.join(ICI, '..')):   # caméra du jeu : copie embarquée (paquet), sinon celle du dépôt
    _p = os.path.join(_d, 'blender_iso_gabarit.py')
    if os.path.exists(_p): break
_s = importlib.util.spec_from_file_location('gab', _p)
GAB = importlib.util.module_from_spec(_s); _s.loader.exec_module(GAB)
import champs as C

SOLEIL = Vector((0.80, 0.35, -0.70)).normalized()
_state = {}


GPU = False


def _gpu(sc):
    """Cycles sur GPU : Metal (Mac), sinon OptiX/CUDA/HIP ; repli silencieux sur le processeur."""
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for t in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                pr.compute_device_type = t; pr.get_devices()
                if [d for d in pr.devices if d.type != 'CPU']:
                    for d in pr.devices: d.use = True
                    sc.cycles.device = 'GPU'; return
            except Exception: continue
    except Exception as e: print('GPU indisponible :', e)


def png8(path, arr):
    """Écrit un PNG 8 bits (gris, RVB ou RVBA) avec numpy + zlib seulement ; ligne 0 en haut."""
    import zlib, struct
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    if a.ndim == 2: a = a[..., None]
    h, w, c = a.shape; ct = {1: 0, 3: 2, 4: 6}[c]
    raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, w * c)], 1).tobytes()
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))


def init(samples=48, ppc=792, threads=4, gpu=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; cy = sc.cycles
    cy.device = 'CPU'; cy.samples = samples; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = 4; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transparent_max_bounces = 4
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
    sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    if gpu: _gpu(sc)
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    cam = GAB.camera((1, 1), ppc, 0.0, marge_px=0)   # ppc = largeur de la tuile finale en px (396 = x1, 792 = x2, 1584 = x4)
    sc.render.resolution_x, sc.render.resolution_y = cam['res']; sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = cam['ortho_scale']; cd.clip_start = 0.1; cd.clip_end = 1000
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = tuple(math.radians(x) for x in cam['rotation_deg']); co.location = tuple(cam['location']); cd.shift_x = 0.0; cd.shift_y = cam['shift_y']
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    y0 = (1 - world_to_camera_view(sc, co, Vector((0, 0, 0))).y) * cam['res'][1]
    if abs(y0 - cam['yc']) > 1.0: cd.shift_y = -cd.shift_y; bpy.context.view_layer.update()
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 3.3; sd.angle = math.radians(3.0); sd.color = (1.0, 0.95, 0.84)
    so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = SOLEIL.to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.70, 0.76, 0.88, 1); bg.inputs['Strength'].default_value = 0.78
    _state.update(sc=sc, cam=cam, res=cam['res'])


def _img(name, arr, srgb):
    if arr.ndim == 2: arr = np.repeat(arr[..., None], 3, axis=2)
    p = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'ter_%d_%s.png' % (os.getpid(), name))
    png8(p, np.clip(arr, 0, 1)[::-1])   # PNG : ligne 0 en haut ; Blender lit de bas en haut
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; im.name = name; im.pack(); os.remove(p)
    return im


def _mesh(name, V, F, uv=None, col=None):
    me = bpy.data.meshes.new(name)
    n = len(V); me.vertices.add(n); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    nf = len(F); me.loops.add(nf * F.shape[1]); me.polygons.add(nf)
    me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.foreach_set('loop_start', (np.arange(nf) * F.shape[1]).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(nf, F.shape[1], np.int32)) if hasattr(me.polygons[0] if nf else None, 'loop_total') else None
    me.update(calc_edges=True)
    if uv is not None:
        ul = me.uv_layers.new(name='UV'); ul.data.foreach_set('uv', uv[F.ravel()].astype(np.float32).ravel())
    if col is not None:
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.astype(np.float32).ravel())
    me.shade_smooth()
    return me


def terrain_mesh(h, step=2):
    """Grille de hauteurs (NE,NE) -> sommets, faces, UV."""
    hh = h[::step, ::step]; ny, nx = hh.shape
    xs = C.AX[::step]; ys = C.AX[::step]
    gx, gy = np.meshgrid(xs, ys)
    V = np.stack([gx.ravel(), gy.ravel(), hh.ravel()], 1)
    i = np.arange(ny - 1)[:, None]; j = np.arange(nx - 1)[None, :]
    a = (i * nx + j); F = np.stack([a, a + 1, a + nx + 1, a + nx], -1).reshape(-1, 4)
    u = (gx.ravel() - C.AX[0]) / (C.AX[-1] - C.AX[0]); v = (gy.ravel() - C.AX[0]) / (C.AX[-1] - C.AX[0])
    return V, F, np.stack([u, v], 1)


def _mat(alb_im, rou_im, vertex_col=False, rough=0.9, spec=0.35, trans=0.0):
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    if trans > 0:   # brins : lueur propre faible (lumière diffuse qui traverse / se réfléchit dans le gazon ; les faces vues sont à contre-jour donc sinon trop sombres)
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = trans; ad = nt.nodes.new('ShaderNodeAddShader')
        nt.links.new(bs.outputs['BSDF'], ad.inputs[0]); nt.links.new(em.outputs['Emission'], ad.inputs[1]); nt.links.new(ad.outputs['Shader'], out.inputs['Surface'])
        if vertex_col:
            ca2 = nt.nodes.new('ShaderNodeAttribute'); ca2.attribute_name = 'Col'; nt.links.new(ca2.outputs['Color'], em.inputs['Color'])
    else:
        nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    bs.inputs['Roughness'].default_value = rough
    try: bs.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if vertex_col:
        ca = nt.nodes.new('ShaderNodeAttribute'); ca.attribute_name = 'Col'; nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
    else:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = alb_im; t.interpolation = 'Linear'; t.extension = 'EXTEND'; nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        if rou_im is not None:
            r = nt.nodes.new('ShaderNodeTexImage'); r.image = rou_im; r.extension = 'EXTEND'; nt.links.new(r.outputs['Color'], bs.inputs['Roughness'])
    return m


def rendre(tuile, chemin, step=1, spec=0.35, gain=1.0):
    """tuile : dict(alb, rou, h[, tufts=(V,F,col)]) ; écrit chemin (PNG RVBA, ppc x ppc/2, fond transparent)."""
    sc = _state['sc']
    for ob in list(bpy.data.objects):
        if ob.type == 'MESH': bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for b in list(coll):
            if b.users == 0: coll.remove(b)
    V, F, UV = terrain_mesh(tuile['h'], step)
    me = _mesh('sol', V, F, UV)
    ob = bpy.data.objects.new('sol', me); sc.collection.objects.link(ob)
    ob.data.materials.append(_mat(_img('alb', np.clip(tuile['alb'] * gain, 0, 1), True), _img('rou', tuile['rou'], False), spec=spec))
    if 'tufts' in tuile and tuile['tufts'] is not None and len(tuile['tufts'][0]):
        tv, tf, tc = tuile['tufts']
        m2 = _mesh('tufts', tv, tf, None, tc); o2 = bpy.data.objects.new('tufts', m2); sc.collection.objects.link(o2)
        m2.materials.append(_mat(None, None, vertex_col=True, rough=0.7, spec=0.3, trans=tuile.get('trans', 0.0)))
        for p in o2.data.polygons: p.use_smooth = True
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
