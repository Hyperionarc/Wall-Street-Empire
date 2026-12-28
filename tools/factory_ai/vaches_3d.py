"""vaches_3d.py : les vaches et les veaux sont des OBJETS 3D dans la scène Blender du jeu (même caméra, même soleil, mêmes ombres, même occlusion que les bâtiments).
Plus aucun sprite agrandi : la résolution est celle du rendu de la scène (pct 200 -> 40 px/m).

Utilise le modèle d'un module producteur (blender_vaches_v3 aujourd'hui ; blender_vaches_v4 quand il sera livré : variable d'environnement WSE_VACHES_MODULE).
Le module doit exposer : Cow, profil_robe, albedo_robe, ROBES, COW_POSES, VEAU_POSES, mat_kind (comme v3). Si une fonction manque, une erreur claire est levée.

Principe
  1. une bête « source » (Cow) par robe (et une pour le veau), construite une fois (maillage remaillé, poids de peau) ;
  2. pour chaque (robe, pose, image) réellement utilisée : on pose la source, on COPIE ses maillages (sol de la pose figé), on y écrit la couleur de robe aux sommets (albedo_robe sur les coordonnées de repos) ;
  3. chaque vache placée = un empty (position, cap) + des objets qui PARTAGENT ces maillages (instances : peu de mémoire).
Cap : le modèle regarde +Y local ; la direction de marche (u, v) du plan est (cos th, sin th) en (u, v) donc (cos th, -sin th) en (X, Y) Blender : rotation z = -th - 90 degres.
"""
import math, os, random, importlib
import numpy as np
import bpy

MODULE = os.environ.get('WSE_VACHES_MODULE', 'blender_vaches_v3')
VOXEL = float(os.environ.get('WSE_VACHES_VOXEL', '0.012'))
POIL = os.environ.get('WSE_POIL', None)            # v6 : 'cartes' = poil cuit en mèches (géométrie partagée entre instances, aucune particule) ; '' = peau seule (comme v42) ; None = valeur par défaut du module (POIL_DEFAUT, v8 : cartes)

# poses du plan -> (table, nom dans la table du producteur)
POSES = {'mange': ('vache', 'mange'), 'rumine': ('vache', 'rumine'), 'couchee': ('vache', 'couchee'), 'marche': ('vache', 'marche'), 'recule': ('vache', 'recule'),
         'traite': ('vache', 'traite'), 'boit': ('vache', 'boit'), 'debout': ('vache', 'debout'), 'leche': ('vache', 'leche'),
         'veau': ('veau', 'debout'), 'veau_leve': ('veau', 'tete_levee'), 'veau_couche': ('veau', 'couche'), 'veau_marche': ('veau', 'marche'), 'paire': ('veau', 'tete_biberon')}
CYCLE_ROBES = ['r01', 'r06', 'r02', 'r07', 'r03', 'r08', 'r11', 'r04', 'r09', 'r12', 'r05', 'r10', 'r01', 'r06', 'r08', 'r02', 'r07', 'r09', 'r03', 'r11']
PAIRE_COTE = {'ext': 'pres', 'int': 'loin'}
NB_IMAGES = {'marche': 3, 'recule': 2, 'mange': 3, 'rumine': 3, 'couchee': 2, 'traite': 2, 'boit': 2, 'debout': 2, 'leche': 2}      # images différentes par (robe, pose) : variété sans exploser la mémoire


def _prop_biberon_lisible(BH, a, kw):
    """Biberon agrandi (~1,7x) pour rester lisible à 300 % : corps crème opaque, étiquette bleue, bague bleue large, tétine orange allongée, fond gris. Même repère que le modèle du producteur (c = prise, dir = fond -> tétine)."""
    V3 = BH.V3; g = BH.prop_group(a, 'biberon'); c = V3(kw['c']); d = V3(kw['dir']).normalized()
    bot = c - d * 0.27; top = c + d * 0.17; neck = c + d * 0.24; tip = c + d * (0.24 + kw.get('tetine', 0.075) * 2.0)
    BH.path_tube('biberon', [bot, bot + d * 0.04, top - d * 0.04, top], 0.074, BH.M('#fbf6e8', 0.35, spec=0.5), g, sides=20)
    BH.path_tube('etiquette', [c - d * 0.11, c + d * 0.04], 0.0775, BH.M('#2f5fb5', 0.5), g, sides=20)
    BH.path_tube('bague', [top, neck], 0.060, BH.M('#2f5fb5', 0.45), g, sides=16, r_end=0.044)
    BH.path_tube('tetine', [neck, neck + d * 0.06, tip], 0.040, BH.M('#e8822a', 0.4, spec=0.5), g, sides=14, r_end=0.016)
    BH.path_tube('fond', [bot - d * 0.02, bot + d * 0.006], 0.068, BH.M('#b9bdc2', 0.5), g, sides=16)
    return g


class Vaches3D:
    def __init__(s, module=None, voxel=None, collection_nom='vaches3d'):
        s.m = importlib.import_module(module or MODULE); s.voxel = voxel or VOXEL
        global POIL
        if POIL is None: POIL = getattr(s.m, 'POIL_DEFAUT', '')
        for nom in ('Cow', 'profil_robe', 'albedo_robe', 'ROBES', 'COW_POSES', 'VEAU_POSES', 'mat_kind'):
            if not hasattr(s.m, nom): raise RuntimeError('module %s : %s absent' % (s.m.__name__, nom))
        s.robes = {R['id']: R for R in s.m.ROBES}; s.rang = {}
        for R in s.m.ROBES: s.rang[R['id']] = [q['id'] for q in s.m.ROBES if q['gab'] == R['gab']].index(R['id'])
        import inspect
        s.kw = dict(poil=POIL) if POIL and 'poil' in inspect.signature(s.m.Cow.__init__).parameters else {}
        s.src = {}; s.mail = {}; s.alb = {}; s.mat_robe = None; s.n_inst = 0; s.rnd_robe = 0
        s.col = bpy.data.collections.new(collection_nom); bpy.context.scene.collection.children.link(s.col)
        s.stock = bpy.data.collections.new(collection_nom + '_sources'); bpy.context.scene.collection.children.link(s.stock)
        bpy.context.view_layer.layer_collection.children[s.stock.name].exclude = True      # les sources ne sont ni rendues ni calculées

    # ------------------------------------------------------------------ sources
    def _source(s, cle):
        if cle in s.src: return s.src[cle]
        if cle.startswith('veau'):
            rv = cle.split(':')[1] if ':' in cle else 'r01'
            try: c = s.m.Cow('veau', voxel=s.voxel, robe=s.robes[rv], **s.kw)
            except TypeError: c = s.m.Cow('veau', voxel=s.voxel)
        else:
            prof = s.m.profil_robe(s.robes[cle], s.rang[cle])
            try: c = s.m.Cow(prof, voxel=s.voxel, robe=s.robes[cle], **s.kw)           # v4 et suivants : la robe est portée par les sommets de la bête
            except TypeError: c = s.m.Cow(prof, voxel=s.voxel)                   # v3 : robe calculée ici
        for ob in c.objects() + [c.root]:
            for col in list(ob.users_collection): col.objects.unlink(ob)
            s.stock.objects.link(ob)
        c._look = 'W'; s.src[cle] = c; return c

    def _materiau_robe(s):
        if s.mat_robe: return s.mat_robe
        m = bpy.data.materials.new('robe3d'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 0.60
        if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.28
        if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.35; b.inputs['Sheen Roughness'].default_value = 0.45
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'alb'; at.attribute_type = 'GEOMETRY'; nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
        ar = nt.nodes.new('ShaderNodeAttribute'); ar.attribute_name = 'rest'; ar.attribute_type = 'GEOMETRY'
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (90, 90, 90); nt.links.new(ar.outputs['Vector'], mp.inputs['Vector'])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 4.0; nz.inputs['Roughness'].default_value = 0.6; nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.18; bp.inputs['Distance'].default_value = 0.004; nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        s.mat_robe = m; return m

    # ------------------------------------------------------------------ images posées (maillages figés)
    def _fn(s, pose):
        tab, nom = POSES[pose]; T = s.m.COW_POSES if tab == 'vache' else s.m.VEAU_POSES; return T[nom]

    def images(s, pose):
        """Indices d'images à utiliser pour la pose : pour les allures, les images dont les pattes sont le plus près du sol (jamais une foulée figée en l'air)."""
        nfr, fn = s._fn(pose)[:2]; k = min(NB_IMAGES.get(pose, 2), nfr)
        if pose in ('marche', 'recule', 'veau_marche'):
            sc = []
            for i in range(nfr):
                P = fn(i, nfr, {}); sc.append((sum(abs(f[2]) for f in P['feet'].values()), i))
            sc.sort(); return [i for (_, i) in sc[:max(k, 3)]]
        return [int(round(j * nfr / k)) % nfr for j in range(k)]

    def maillages(s, robe, pose, i):
        cle = (robe, pose, i)
        if cle in s.mail: return s.mail[cle]
        c = s._source(('veau:' + robe) if (pose.startswith('veau') or pose == 'paire') else robe); nfr, fn = s._fn(pose)[:2]
        c.pose(fn(i, nfr, {})); out = []
        for ob in c.objects():
            me = ob.data.copy(); kind = ob['kind']
            if kind == 'robe' and 'alb' in me.attributes:                        # le producteur a déjà écrit la couleur de robe (v4) : on garde SON matériau
                mat = s.m.mat_kind(kind, None)
            elif kind == 'robe':
                a = np.empty(len(me.vertices) * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', a); a = a.reshape(-1, 3)
                k2 = (robe, ob.name, len(a))
                if k2 not in s.alb:
                    R = s.robes[robe] if robe in s.robes else s.robes['r01']; s.alb[k2] = s.m.albedo_robe(R, a[:, 0], a[:, 1], a[:, 2]).astype(np.float32)
                al = s.alb[k2]; at = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT'); rgba = np.concatenate([al, np.ones((len(al), 1), np.float32)], 1); at.data.foreach_set('color', rgba.reshape(-1))
                mat = s._materiau_robe()
            else: mat = s.m.mat_kind(kind, None)
            me.materials.clear(); me.materials.append(mat); out.append(me)
        s.mail[cle] = out; return out

    # ------------------------------------------------------------------ placement
    def robe_suivante(s):
        r = CYCLE_ROBES[s.rnd_robe % len(CYCLE_ROBES)]; s.rnd_robe += 1; return r

    def placer(s, u, v, th, pose, z0=0.0, rnd=None, robe=None):
        rnd = rnd or random.Random(int(u * 100) * 1000003 + int(v * 100) * 7919)
        robe = robe or (s.robe_suivante() if not pose.startswith('veau') and pose != 'paire' else 'r06')
        imgs = s.images(pose); i = imgs[rnd.randrange(len(imgs))]
        root = bpy.data.objects.new('v3d_%s' % pose, None); s.col.objects.link(root)
        root.location = (u, -v, z0); root.rotation_euler = (0, 0, -th - math.pi / 2)
        for k, me in enumerate(s.maillages(robe, pose, i)):
            ob = bpy.data.objects.new('v3d_%s_%d' % (pose, k), me); s.col.objects.link(ob); ob.parent = root
            if me.name.startswith('poil_cartes'): ob.visible_shadow = False            # v8 : les mèches ne projettent pas d'ombre (grain parasite) ; l'ombre vient de la peau
        s.n_inst += 1; return root

    def _source_neuf_veau(s, robe):
        try: return s.m.Cow('veau', voxel=s.voxel, robe=s.robes[robe], **s.kw)
        except TypeError: return s.m.Cow('veau', voxel=s.voxel)

    def placer_paire(s, u, v, th, z0=0.0, cote='loin', image=1, robe='r06'):
        """Paire veau + éleveur au biberon (modèle du producteur : install_humains / pose_paire / placer_eleveur). Objets vivants dans la scène (une seule paire par image).
        cote : 'loin' = éleveur du côté le plus éloigné de l'écran (règle de la bibliothèque) ; 'pres' = côté le plus proche (visible, hors d'un obstacle situé derrière)."""
        from mathutils import Vector
        from bpy_extras.object_utils import world_to_camera_view
        m = s.m
        for nom in ('install_humains', 'pose_paire', 'placer_eleveur', 'VEAU_POSES'):
            if not hasattr(m, nom): raise RuntimeError('module %s : %s absent (paire impossible)' % (m.__name__, nom))
        m.prop_biberon = _prop_biberon_lisible                                           # v19 : biberon lisible à 300 % (volume, bague bleue, tétine orange, lait crème)
        BH = m.install_humains(); sc = bpy.context.scene
        c = s._source_neuf_veau(robe); c.root.location = (u, -v, z0); c.root.rotation_euler = (0, 0, -th - math.pi / 2)
        hum = BH.Actor(BH.PERSOS['eleveur_biberon']); hum.root.parent = c.root
        m.pose_paire('tete_biberon')(image, 3, c, hum, None); c._look = 'W'
        res = (sc.render.resolution_x, sc.render.resolution_y)
        class _St:
            @staticmethod
            def project(pt):
                q = world_to_camera_view(sc, sc.camera, Vector(pt)); return q.x * res[0], (1 - q.y) * res[1]
        bpy.context.view_layer.update()
        if cote == 'loin': m.placer_eleveur(c, hum, _St, None)
        else:                                                                           # côté proche : on garde le candidat dont l'éleveur est le plus BAS à l'écran
            best = None
            for side in (1, -1):
                f = np.array([-m.HUM_COTE * side, -m.HUM_AVANT]); f /= np.linalg.norm(f); r = np.array([f[1], -f[0]]); mb = c._paire['mb']
                root = mb[:2] - f * 0.50 - r * 0.08; hum.root.location = (float(root[0]), float(root[1]), 0.0); hum.root.rotation_euler = (0, 0, math.atan2(-f[0], f[1])); bpy.context.view_layer.update()
                y = _St.project(hum.root.matrix_world.translation)[1]
                if best is None or y > best[0]: best = (y, root, f)
            y, root, f = best; hum.root.location = (float(root[0]), float(root[1]), 0.0); hum.root.rotation_euler = (0, 0, math.atan2(-f[0], f[1]))
        bpy.context.view_layer.update()
        # couleur de robe du veau : albédo de sommets + matériau commun
        for ob in c.objects():
            if ob['kind'] == 'robe':
                me = ob.data
                if 'alb' not in me.attributes:
                    a = np.empty(len(me.vertices) * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', a); a = a.reshape(-1, 3)
                    al = m.albedo_robe(s.robes[robe], a[:, 0], a[:, 1], a[:, 2]).astype(np.float32); at = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT')
                    at.data.foreach_set('color', np.concatenate([al, np.ones((len(al), 1), np.float32)], 1).reshape(-1))
                    me.materials.clear(); me.materials.append(s._materiau_robe())
        s.n_inst += 1; return c, hum

    # ------------------------------------------------------------------ choix des robes du troupeau (consignes d'audit v42)
    PALETTE = {'r04': 3.8, 'r06': 3.8, 'r01': 2.8, 'r09': 1.0, 'r11': 1.0, 'r12': 0.8, 'r02': 0.6, 'r03': 0.4, 'r07': 0.3, 'r10': 0.2}      # r05 (uni saumon) et r08 (oeil ténu) : jamais
    GROUPES_PROCHES = [{'r01', 'r04', 'r02'}, {'r10', 'r11'}, {'r09', 'r12', 'r07'}]                                                       # robes qu'on ne met pas côte à côte (auditeur : distances couleur < 25)

    def choisir_robes(s, cows, rayon=4.2):
        """Une robe par vache : jamais la même (ni une robe proche) qu'une voisine à moins de `rayon` m ; r01 évitée au premier plan face à la caméra ; répartition proche de PALETTE."""
        rnd = random.Random(2026); sel = {}; compte = {k: 0 for k in s.PALETTE}
        adultes = [(i, c) for i, c in enumerate(cows) if not (c[3].startswith('veau') or c[3] == 'paire')]
        prof = sorted((c[0] + c[1]) for _, c in adultes) or [0.0]
        for (i, (u, v, th, pose, z0)) in adultes:
            rang = prof.index(u + v) / max(1, len(prof) - 1); face = math.cos(th) + math.sin(th)
            d2 = lambda j: (cows[j][0] - u) ** 2 + (cows[j][1] - v) ** 2
            voisines = [sel[j] for j in sel if d2(j) < rayon ** 2]; proches = [sel[j] for j in sel if d2(j) < 2.0 ** 2]
            interdit = set(voisines)
            for g in s.GROUPES_PROCHES:
                if any(r in g for r in proches): interdit |= g
            cand = [r for r in s.PALETTE if r not in interdit] or [r for r in s.PALETTE if r not in set(proches)] or list(s.PALETTE)
            def poids(r):
                w = s.PALETTE[r] / (1.0 + 0.35 * compte[r])
                if r == 'r01' and rang > 0.55 and face > 0.5: w *= 0.05                      # r01 : oeil ténu, pas au premier plan face caméra
                return w
            ws = [poids(r) for r in cand]; r = rnd.choices(cand, ws)[0]; sel[i] = r; compte[r] += 1
        return sel

    def peupler(s, cows):
        s.sel = s.choisir_robes(cows); self_veau = ['r06', 'r09', 'r12']; kv = 0
        for ii, (u, v, th, pose, z0) in enumerate(cows):
            if pose.startswith('veau') and pose != 'paire':
                s.placer(u, v, th, pose, z0, robe=self_veau[kv % 3]); kv += 1; continue
            if pose != 'paire' and ii in s.sel: s.placer(u, v, th, pose, z0, robe=s.sel[ii]); continue
            if pose == 'paire': s.placer_paire(u, v, th, z0, cote=PAIRE_COTE.get(os.environ.get('WSE_MODE', ''), 'loin')); continue
            s.placer(u, v, th, pose, z0)
        return s.stats()

    def stats(s):
        nv = sum(len(me.vertices) for L in s.mail.values() for me in L)
        return dict(instances=s.n_inst, maillages_uniques=len(s.mail), sommets_uniques=nv, module=s.m.__name__, voxel=s.voxel)
