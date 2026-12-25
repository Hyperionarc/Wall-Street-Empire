#!/usr/bin/env python3
"""Import du modele 3D des vaches v4 dans une scene Blender existante (par exemple les scenes de laiterie en coupe) : la bete est instanciee directement en 3D,
sans passer par les sprites. Le modele est celui de blender_vaches_v4.py (peau unique remaillee + squelette + cinematique inverse des pattes, couleurs de robe par sommet,
oeil et mufle brillants). Toutes les poses des sprites sont disponibles (debout, mange, boit, rumine, couchee, marche, recule, traite, leche ; veau : debout, tete_levee, tete_biberon, couche, marche).

Usage dans Blender (Python console ou script de scene) :
    import sys; sys.path.insert(0, '<repo>/tools/factory_ai')
    import vaches_v4_import as VI
    c = VI.ajouter_vache(robe='r01', pose='debout', frame=0, loc=(2.0, 3.0, 0.0), yaw_deg=90)     # vache Holstein r01 (gabarit g2), orientee, posee sur le sol z = 0
    VI.animer(c, 'marche', fps_scene=24, vitesse=True)                                              # animation en boucle (handler frame_change_pre) ; la vache avance le long de son axe
    v = VI.ajouter_vache(espece='veau', robe='r04', pose='tete_biberon', loc=(3, 3, 0))

Hors Blender interactif :  blender -b scene.blend --python mon_script.py   (bpy 4.x / 5.x, Cycles ; aucune dependance externe en plus de numpy).
Le fichier vache_v4_modele.blend (assets/vaches_v4/) contient les 12 robes debout sur un pre ; on peut en faire un `bpy.ops.wm.append` d'objets (empties racines `vache_<robe>`).
Les materiaux utilisent les attributs de sommets `alb` (albedo) et `mat` (rugosite / reflet / sheen) : ils survivent a la sauvegarde / l'ajout (append) du .blend."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import blender_vaches_v4 as BV

POSES_VACHE = BV.COW_POSES
_ANIMS = []


def _robe(rid):
    for R in BV.ROBES:
        if R['id'] == rid: return R
    raise KeyError(rid)


def ajouter_vache(espece='vache', robe='r01', pose='debout', frame=0, loc=(0.0, 0.0, 0.0), yaw_deg=0.0, nom=None):
    """Cree une bete (vache : corps du gabarit de la robe ; veau : profil veau) dans la scene courante, posee a la frame `frame` de la pose, et renvoie l'objet Cow (c.root = empty racine)."""
    R = _robe(robe)
    if espece == 'vache':
        rang = [q['id'] for q in BV.ROBES if q['gab'] == R['gab']].index(robe); c = BV.Cow(BV.profil_robe(R, rang), robe=R); table = BV.COW_POSES
    else:
        c = BV.Cow('veau', robe=R); table = BV.VEAU_POSES
    nfr, fn = table[pose][0], table[pose][1]; c.pose(fn(frame % nfr, nfr, {}))
    c.root.name = nom or ('%s_%s' % (espece, robe)); c.root.location = loc; c.root.rotation_euler = (0, 0, math.radians(yaw_deg)); return c


def animer(c, pose, fps_scene=24, vitesse=True, espece='vache', loop=True):
    """Anime la bete en continu : la frame de la pose suit la frame de la scene (fps de la pose -> fps_scene) ; marche / recule : la racine avance de `avance_par_frame_m` par frame de pose."""
    table = BV.COW_POSES if espece == 'vache' else BV.VEAU_POSES; nfr, fn, dirs, fps, dep = table[pose][:5]; base = [c.root.location.copy(), c.root.rotation_euler.z]
    ax = (math.cos(base[1] + math.pi / 2), math.sin(base[1] + math.pi / 2))      # axe avant de la bete (+y local) dans le monde
    def h(scene, *_):
        t = scene.frame_current / fps_scene * fps; fi = int(math.floor(t)) % nfr
        c.pose(fn(fi, nfr, {}))
        if vitesse and dep: d = dep * t * (c.prof.get('sy', 1.0)); c.root.location = (base[0].x + ax[0] * d, base[0].y + ax[1] * d, base[0].z)
    bpy.app.handlers.frame_change_pre.append(h); _ANIMS.append(h); return h


def arreter_animations():
    for h in _ANIMS:
        if h in bpy.app.handlers.frame_change_pre: bpy.app.handlers.frame_change_pre.remove(h)
    _ANIMS.clear()


def construire_blend(chemin, robes=None):
    """Construit un .blend de demonstration : les 12 robes debout (une bete par robe), plus un veau, sur un pre ; sauvegarde en `chemin`."""
    bpy.ops.wm.read_factory_settings(use_empty=True); BV._MAT.clear()
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.context.active_object; g.name = 'pre'
    m = bpy.data.materials.new('pre'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.20, 0.30, 0.10, 1); g.data.materials.append(m)
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 4.0; so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))
    wd = bpy.data.worlds.new('ciel'); wd.use_nodes = True; sc.world = wd
    for i, R in enumerate(BV.ROBES):
        if robes and R['id'] not in robes: continue
        ajouter_vache('vache', R['id'], 'debout', 0, loc=((i % 4) * 3.2 - 5.0, (i // 4) * 3.6 - 3.6, 0.0), yaw_deg=90, nom='vache_' + R['id'])
    ajouter_vache('veau', 'r01', 'debout', 0, loc=(-5.0, 6.0, 0.0), yaw_deg=90, nom='veau_r01')
    bpy.ops.wm.save_as_mainfile(filepath=chemin); return chemin


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(BV.SORTIE, 'vache_v4_modele.blend'); print(construire_blend(out))
