#!/usr/bin/env python3
"""GABARIT 3D d'ordinateur portable générique (photo produit « laptop » du jeu Wall Street Empire).
Écran et base de MÊME largeur PAR CONSTRUCTION (une seule constante W), charnière cylindrique sombre sur toute la largeur, angle d'ouverture 110°,
châssis anthracite épais à arêtes chanfreinées, clavier à touches VIDES (aucun glyphe), trackpad, ports sur les flancs, AUCUN logo / texte / encoche.

    nice -n 10 python3 blender_laptop_gabarit.py rendu  --out laptop_gabarit.png [--samples 48] [--pct 100]
    nice -n 10 python3 blender_laptop_gabarit.py ortho  --out ortho_face.png          (vue orthogonale de face, aplats par pièce : mesure des largeurs)
    nice -n 10 python3 blender_laptop_gabarit.py ortho  --out ortho_haut.png --vue haut

Unités : 1 unité Blender = 1 m ; les cotes ci-dessous sont en CM (helper cm()). Repère : X = largeur, Y = profondeur (avant y=0, charnière au fond), Z = haut.
"""
import bpy, bmesh, math, sys, os, argparse, json
import numpy as np
from mathutils import Vector, Matrix, Euler

# ---------------------------------------------------------------------------------------------------------------- cotes (cm)
W = 32.0            # LARGEUR UNIQUE : base = charnière = écran
D = 22.0            # profondeur de la base
T = 1.7             # épaisseur de la base (assez épais, pas ultrafin)
CHAMF = 0.22        # chanfrein des arêtes
HR = 0.80           # rayon de la charnière
HY = D - 0.85       # axe de la charnière (y)
HZ = T + 0.05       # axe de la charnière (z)
LID_L = 21.0        # hauteur de l'écran (le long du plan)
LID_T = 0.95        # épaisseur de l'écran
ANGLE = 110.0       # angle d'ouverture écran/base
OUV = math.radians(180.0 - ANGLE)


def cm(v):
    return v * 0.01


def pt(x, y, z):
    return Vector((cm(x), cm(y), cm(z)))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------------------------------------------------------- matériaux
def mat(nom, couleur, metal=0.0, rug=0.5, **kw):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*couleur, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    for k, v in kw.items():
        b.inputs[k.replace('_', ' ')].default_value = v
    return m


def mat_ecran(chemin):
    m = bpy.data.materials.new('ecran')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(chemin)
    tex.extension = 'EXTEND'
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 0.8
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.05
    gl.inputs['Color'].default_value = (0.8, 0.8, 0.85, 1)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs['Fac'].default_value = 0.035          # vitre : léger reflet
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tex.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], mix.inputs[1])
    nt.links.new(gl.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m


def fond_ecran(chemin, w=1280, h=800):
    """Dégradé abstrait (rubans courbes bleu / violet / corail), sans aucun motif reconnaissable."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    base = np.stack([0.02 + 0.06 * u, 0.04 + 0.08 * (1 - v), 0.30 + 0.30 * (1 - u)], -1)
    def ruban(cx, cy, ampl, ep, col, k):
        c = cy + ampl * np.sin(u * k + cx) + 0.25 * (u - 0.5)
        d = np.exp(-((v - c) / ep) ** 2)
        return d[..., None] * np.array(col, np.float32)
    img = base
    img = img + ruban(0.3, 0.42, 0.20, 0.17, (0.60, 0.05, 0.50), 5.0)
    img = img + ruban(1.7, 0.60, 0.16, 0.13, (1.00, 0.28, 0.10), 4.2)
    img = img + ruban(3.1, 0.30, 0.14, 0.11, (0.02, 0.45, 0.95), 6.0)
    img = img + ruban(2.2, 0.78, 0.10, 0.09, (0.20, 0.75, 0.65), 3.3)
    img = 0.8 * img / (1 + 0.5 * img)                  # compression douce
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    from PIL import Image
    Image.fromarray((img * 255).astype(np.uint8)).save(chemin)


def mat_bureau():
    m = bpy.data.materials.new('bureau')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    coord = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (2.0, 60.0, 1.0)
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 6.0
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Distortion'].default_value = 0.6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.006, 0.005, 0.005, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.016, 0.013, 0.012, 1)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    bump.inputs['Distance'].default_value = 0.001
    nt.links.new(coord.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Specular IOR Level'].default_value = 0.6
    return m


# ---------------------------------------------------------------------------------------------------------------- géométrie
def objet(nom, bm_ou_mesh, materiau, parent=None):
    if isinstance(bm_ou_mesh, bmesh.types.BMesh):
        me = bpy.data.meshes.new(nom)
        bm_ou_mesh.to_mesh(me)
        bm_ou_mesh.free()
    else:
        me = bm_ou_mesh
    ob = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(ob)
    if materiau:
        ob.data.materials.append(materiau)
    if parent:
        ob.parent = parent
    return ob


def boite(nom, x0, x1, y0, y1, z0, z1, materiau, chanfrein=0.0, seg=1, parent=None):
    """Boîte alignée sur les axes, cotes en cm ; chanfrein = modificateur Bevel (non appliqué)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cm(x0 if v.co.x < 0 else x1), cm(y0 if v.co.y < 0 else y1), cm(z0 if v.co.z < 0 else z1)))
    ob = objet(nom, bm, materiau, parent)
    if chanfrein:
        md = ob.modifiers.new('chanfrein', 'BEVEL')
        md.width = cm(chanfrein)
        md.segments = seg
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(30)
    return ob


def lisse(ob, angle=35):
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        ob.data.set_sharpness_by_angle(math.radians(angle)) if hasattr(ob.data, 'set_sharpness_by_angle') else None
    except Exception:
        pass


def touches(mat_touche, mat_plateau):
    """Clavier : plateau noir + touches VIDES (aucun glyphe), 6 rangées régulières ; une seule maille bevelée."""
    kx0, kx1 = -13.9, 13.9
    larg = kx1 - kx0
    kz = T                       # dessus du châssis
    rangees = [                  # (hauteur de touche, largeurs relatives)
        (1.05, [1.0] * 14),
        (1.70, [1.0] * 12 + [2.0]),
        (1.70, [1.5] + [1.0] * 11 + [1.5]),
        (1.70, [1.75] + [1.0] * 10 + [2.25]),
        (1.70, [2.25] + [1.0] * 9 + [2.75]),
        (1.70, [1.15] * 4 + [5.6] + [1.15] * 3 + [1.0] * 0),
    ]
    pas_y = 1.95
    y_top = D - 2.45                  # bord arrière de la première rangée
    y = y_top
    bm = bmesh.new()
    gap = 0.17
    for (h, ws) in rangees:
        tot = sum(ws)
        unit = larg / tot
        x = kx0
        for w in ws:
            wx = w * unit
            cx, cy = x + wx / 2, y - h / 2
            sx, sy = (wx - gap) / 2, (h - gap) / 2
            r = bmesh.ops.create_cube(bm, size=1.0)
            vs = r['verts']
            for v in vs:
                v.co = Vector((cm(cx + (sx if v.co.x > 0 else -sx)), cm(cy + (sy if v.co.y > 0 else -sy)),
                               cm(kz + (0.36 if v.co.z > 0 else 0.0))))
            es = list({e for v in vs for e in v.link_edges if e.verts[0] in vs and e.verts[1] in vs})
            bmesh.ops.bevel(bm, geom=es, offset=cm(0.07), segments=2, affect='EDGES')
            x += wx
        y -= (h + (pas_y - 1.7 if h > 1.5 else 0.30))
    y_fin = y
    ob = objet('touches', bm, mat_touche)
    lisse(ob)
    # plateau noir sous les touches
    plateau = boite('plateau_clavier', kx0 - 0.35, kx1 + 0.35, y_fin + 0.55, y_top + 0.35, T - 0.02, T + 0.06, mat_plateau, 0.05, 1)
    return ob, plateau, y_fin


def construire(chemin_papier):
    m_alu = mat('alu_anthracite', (0.085, 0.090, 0.100), metal=0.90, rug=0.40)
    m_alu2 = mat('alu_flanc', (0.060, 0.064, 0.072), metal=0.95, rug=0.32)
    m_noir = mat('noir_vitre', (0.003, 0.003, 0.004), metal=0.0, rug=0.08)
    m_tray = mat('noir_mat', (0.004, 0.004, 0.005), metal=0.0, rug=0.7)
    m_touche = mat('touche', (0.012, 0.013, 0.015), metal=0.0, rug=0.55)
    m_pad = mat('trackpad', (0.020, 0.022, 0.026), metal=0.6, rug=0.18)
    m_char = mat('charniere', (0.006, 0.006, 0.007), metal=0.85, rug=0.42)
    m_port = mat('port', (0.001, 0.001, 0.001), rug=0.9)
    m_pied = mat('pied', (0.004, 0.004, 0.004), rug=0.8)
    m_ecr = mat_ecran(chemin_papier)
    parts = {}

    # base (une seule boîte de largeur W)
    base = boite('base', -W / 2, W / 2, 0, D, 0, T, m_alu, CHAMF, 1)
    parts['base'] = base
    # lèvre de repose-paumes : léger liseré sombre autour du plateau clavier + trackpad
    tc, tp, y_fin = touches(m_touche, m_tray)
    parts['touches'] = tc
    parts['plateau'] = tp
    pad = boite('trackpad', -6.0, 6.0, 1.9, 8.3, T - 0.03, T + 0.03, m_pad, 0.12, 1)
    parts['trackpad'] = pad
    # ports sur les flancs : découpes booléennes + fond noir
    cut = []
    def port(cote, y, z, l, h, prof=1.4):
        x0, x1 = (W / 2 - prof, W / 2 + 0.5) if cote > 0 else (-W / 2 - 0.5, -W / 2 + prof)
        c = boite('cut_port', x0, x1, y - l / 2, y + l / 2, z - h / 2, z + h / 2, m_port, 0.08, 2)
        c.display_type = 'WIRE'
        c.hide_render = True
        cut.append(c)
        n = boite('fond_port', (W / 2 - prof) if cote > 0 else (-W / 2 + prof - 0.02), (W / 2 - prof + 0.02) if cote > 0 else (-W / 2 + prof), y - l / 2 + 0.05, y + l / 2 - 0.05, z - h / 2 + 0.05, z + h / 2 - 0.05, m_port)
        return c
    port(+1, 6.0, 0.85, 1.05, 0.38)       # USB-C
    port(+1, 9.2, 0.85, 1.05, 0.38)       # USB-C
    port(+1, 13.4, 0.85, 1.45, 0.62)      # USB-A
    port(-1, 7.0, 0.85, 1.05, 0.38)       # USB-C
    for c in cut:
        md = base.modifiers.new('port', 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = c
        md.solver = 'EXACT'
    # jack casque (cylindre noir dans le flanc gauche) : simple disque sombre proud de 0.02
    bpy.ops.mesh.primitive_cylinder_add(radius=cm(0.28), depth=cm(0.04), vertices=24, location=pt(-W / 2 - 0.0, 11.2, 0.85), rotation=(0, math.pi / 2, 0))
    jack = bpy.context.object
    jack.name = 'jack'
    jack.data.materials.append(m_port)
    # pieds en caoutchouc
    for (px, py) in ((-13, 2.5), (13, 2.5), (-13, D - 2.5), (13, D - 2.5)):
        bpy.ops.mesh.primitive_cylinder_add(radius=cm(1.0), depth=cm(0.25), vertices=24, location=pt(px, py, 0.0))
        o = bpy.context.object
        o.name = 'pied'
        o.data.materials.append(m_pied)

    # charnière : cylindre sombre sur TOUTE la largeur W (même longueur que la base et l'écran)
    bpy.ops.mesh.primitive_cylinder_add(radius=cm(HR), depth=cm(W), vertices=48, location=pt(0, HY, HZ), rotation=(0, math.pi / 2, 0))
    ch = bpy.context.object
    ch.name = 'charniere'
    ch.data.materials.append(m_char)
    for p in ch.data.polygons:
        p.use_smooth = True
    parts['charniere'] = ch
    # embouts de charnière (colliers plus clairs, même largeur) : anneaux fins aux deux extrémités, sans dépasser W
    for sg in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=cm(HR + 0.06), depth=cm(0.5), vertices=48, location=pt(sg * (W / 2 - 0.25), HY, HZ), rotation=(0, math.pi / 2, 0))
        e = bpy.context.object
        e.name = 'collier'
        e.data.materials.append(m_alu2)
        for p in e.data.polygons:
            p.use_smooth = True

    # écran : coque anthracite (largeur W) + vitre noire + dalle émissive ; le tout sous un parent pivoté de (180-110)° autour de l'axe de charnière
    piv = bpy.data.objects.new('pivot_ecran', None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = pt(0, HY, HZ)
    piv.rotation_euler = Euler((OUV, 0, 0))
    # repère local : y = le long de l'écran (depuis la charnière), z = vers l'utilisateur (face écran en z = 0), arrière en z = -LID_T
    zc = LID_T * 0.5
    coque = boite('ecran_coque', -W / 2, W / 2, 0.45, LID_L, -LID_T, 0.0, m_alu, CHAMF, 1, piv)
    parts['coque'] = coque
    vitre = boite('ecran_vitre', -W / 2 + 0.30, W / 2 - 0.30, 0.75, LID_L - 0.30, -0.03, 0.06, m_noir, 0.10, 2, piv)
    parts['vitre'] = vitre
    bez_s, bez_h, bez_b = 0.85, 0.95, 1.45
    dal = bpy.data.meshes.new('dalle')
    x0, x1 = -W / 2 + 0.30 + bez_s, W / 2 - 0.30 - bez_s
    y0, y1 = 0.75 + bez_b, LID_L - 0.30 - bez_h
    vv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    dal.from_pydata([(cm(x), cm(y), cm(0.065)) for (x, y) in vv], [], [(0, 1, 2, 3)])
    uv = dal.uv_layers.new(name='UVMap')
    for i, l in enumerate(dal.loops):
        uv.data[l.index].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    dalle = objet('ecran_dalle', dal, m_ecr, piv)
    parts['dalle'] = dalle
    return parts, piv


def bureau(mat_b):
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0.11, -0.0015))
    p = bpy.context.object
    p.name = 'bureau'
    p.data.materials.append(mat_b)
    return p


def lumieres(cible):
    def aire(nom, loc, taille, watts, couleur, cible_pt):
        d = bpy.data.lights.new(nom, 'AREA')
        d.shape = 'RECTANGLE'
        d.size, d.size_y = taille
        d.energy = watts
        d.color = couleur
        o = bpy.data.objects.new(nom, d)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        dirv = Vector(cible_pt) - Vector(loc)
        o.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
        return o
    c = cible
    # clé : grande source douce haut-gauche arrière (balayage sur l'écran et les arêtes gauche)
    aire('cle', (-0.85, 0.75, 0.70), (0.9, 0.6), 16, (1.0, 0.93, 0.84), c)
    # contre-jour froid à droite-arrière : arête de la coque et du flanc droit
    aire('contre', (0.95, 0.55, 0.28), (0.5, 0.9), 75, (0.55, 0.70, 1.0), c)
    # faible remplissage chaud à l'avant-gauche, très bas (crée le reflet sur le bureau)
    aire('remplissage', (-0.7, -0.75, 0.30), (0.8, 0.5), 5, (1.0, 0.85, 0.70), c)
    # liseré du clavier : tache douce au-dessus
    aire('dessus', (0.0, 0.15, 0.85), (0.5, 0.35), 4, (0.95, 0.95, 1.0), c)


def arriere_plan():
    """Lueurs floues lointaines (bokeh) : écran allumé d'un moniteur à droite, lampe à gauche. Rien d'identifiable."""
    for (loc, taille, col, f) in (((0.85, 1.35, 0.42), (0.55, 0.32), (0.25, 0.45, 0.85), 4.0),
                                  ((-1.05, 1.5, 0.25), (0.10, 0.10), (1.0, 0.65, 0.30), 18.0),
                                  ((-0.55, 1.6, 0.6), (0.06, 0.06), (0.9, 0.75, 0.55), 12.0)):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=(math.pi / 2, 0, 0))
        p = bpy.context.object
        p.scale = (taille[0], taille[1], 1)
        m = bpy.data.materials.new('lueur')
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (*col, 1)
        em.inputs['Strength'].default_value = f
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
        p.data.materials.append(m)


def camera(az=34.0, el=21.0, dist=0.66, cible=(0.0, 0.105, 0.078), focale=35.0, ortho=None):
    cam = bpy.data.cameras.new('cam')
    co = bpy.data.objects.new('cam', cam)
    bpy.context.scene.collection.objects.link(co)
    bpy.context.scene.camera = co
    t = Vector(cible)
    if ortho is None:
        cam.lens = focale
        cam.sensor_width = 36.0
        a, e = math.radians(az), math.radians(el)
        co.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.dof.use_dof = True
        cam.dof.focus_distance = (co.location - Vector((0.03, 0.11, 0.07))).length
        cam.dof.aperture_fstop = 5.6
    else:
        cam.type = 'ORTHO'
        cam.ortho_scale = ortho['echelle']
        co.location = Vector(ortho['pos'])
    dirv = t - co.location if ortho is None else Vector(ortho['regard']) - co.location
    co.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    return co


def reglages(sortie, samples, pct, w=1280, h=720, moteur='CYCLES'):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = pct
    sc.render.filepath = sortie
    sc.render.image_settings.file_format = 'PNG'
    if moteur == 'CYCLES':
        sc.render.engine = 'CYCLES'
        cy = sc.cycles
        cy.device = 'CPU'
        cy.samples = samples
        cy.use_denoising = True
        try:
            cy.denoiser = 'OPENIMAGEDENOISE'
        except Exception:
            pass
        cy.max_bounces = 6
        cy.glossy_bounces = 5
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        cy.sample_clamp_indirect = 8
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = 2
        sc.view_settings.view_transform = 'AgX'
        try:
            sc.view_settings.look = 'AgX - Punchy'
        except Exception:
            pass
        sc.view_settings.exposure = 0.0
    w_ = bpy.data.worlds.new('monde')
    w_.use_nodes = True
    bg = w_.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.004, 0.005, 0.008, 1)
    bg.inputs['Strength'].default_value = 1.0
    sc.world = w_


def scene_complete(papier):
    reset()
    parts, piv = construire(papier)
    bureau(mat_bureau())
    lumieres((0.0, 0.11, 0.07))
    arriere_plan()
    return parts, piv


def aplats(parts, piv):
    """Aplats de couleur par pièce (rendu Workbench) pour la mesure orthogonale ; retourne {nom: couleur 0-255}."""
    cols = {'base': (255, 0, 0), 'charniere': (0, 255, 0), 'coque': (0, 0, 255), 'vitre': (255, 255, 0), 'dalle': (255, 0, 255)}
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            ob.hide_render = ob.name in ('bureau',) or ob.name.startswith('cut_') or ob.name.startswith('lueur') or ob.data.name.startswith('Plane')
    def emi(c):
        m = bpy.data.materials.new('aplat')
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (c[0] / 255, c[1] / 255, c[2] / 255, 1)
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
        return m
    autres = emi((128, 128, 128))
    inv = {id(o): n for n, o in parts.items()}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and not ob.hide_render:
            ob.data.materials.clear()
            ob.data.materials.append(emi(cols['charniere']) if ob.name.startswith('collier') else emi(cols[inv[id(ob)]]) if id(ob) in inv and inv[id(ob)] in cols else autres)
    return cols


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['rendu', 'ortho', 'sauve'])
    ap.add_argument('--out', default='laptop_gabarit.png')
    ap.add_argument('--samples', type=int, default=48)
    ap.add_argument('--pct', type=int, default=100)
    ap.add_argument('--vue', default='face', choices=['face', 'haut', 'cote'])
    ap.add_argument('--az', type=float, default=34.0)
    ap.add_argument('--el', type=float, default=20.0)
    ap.add_argument('--dist', type=float, default=0.71)
    ap.add_argument('--tx', type=float, default=0.0)
    ap.add_argument('--ty', type=float, default=0.105)
    ap.add_argument('--tz', type=float, default=0.075)
    ap.add_argument('--blend', default='')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    tmp = os.environ.get('TMPDIR', '/dev/shm')
    papier = os.path.join(tmp, 'laptop_fond_ecran.png')
    fond_ecran(papier)
    parts, piv = scene_complete(papier)
    if a.mode == 'rendu':
        camera(a.az, a.el, a.dist, (a.tx, a.ty, a.tz))
        reglages(os.path.abspath(a.out), a.samples, a.pct)
        if a.blend:
            bpy.ops.wm.save_as_mainfile(filepath=a.blend)
        bpy.ops.render.render(write_still=True)
    elif a.mode == 'ortho':
        cols = aplats(parts, piv)
        # caméra orthogonale : face (regarde +y, on voit la largeur), dessus, côté
        c = (0.0, 0.11, 0.17)
        if a.vue == 'face':
            camera(ortho=dict(echelle=0.5, pos=(0, -2.0, 0.12), regard=(0, 0, 0.12)))
        elif a.vue == 'haut':
            camera(ortho=dict(echelle=0.5, pos=(0, 0.11, 2.0), regard=(0, 0.11, 0)))
        else:
            camera(ortho=dict(echelle=0.5, pos=(2.0, 0.11, 0.12), regard=(0, 0.11, 0.12)))
        sc = bpy.context.scene
        reglages(os.path.abspath(a.out), 1, 100, w=1600, h=1000)
        cy = sc.cycles
        cy.use_denoising = False
        cy.samples = 1
        cy.filter_width = 0.01
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        sc.render.film_transparent = True
        for l in list(bpy.data.lights):
            bpy.data.lights.remove(l)
        bpy.ops.render.render(write_still=True)
        json.dump(dict(echelle_m=0.5, w=1600, h=1000, couleurs=cols), open(os.path.abspath(a.out) + '.json', 'w'))
    elif a.mode == 'sauve':
        bpy.ops.wm.save_as_mainfile(filepath=a.blend or 'laptop.blend')


main()
