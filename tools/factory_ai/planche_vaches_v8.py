#!/usr/bin/env python3
"""Planche « bête seule » : profil, 3/4, face (+ arrière optionnel) d'un module vaches (WSE_VACHES_MODULE ou --mod), caméra perspective libre, soleil + ciel du jeu.
   nice -n 10 TMPDIR=/dev/shm python3 planche_vaches_v8.py --mod blender_vaches_v8 --robe r01 --out /dev/shm/x.png [--espece vache|veau] [--pose debout] [--res 900] [--spp 48]"""
import sys, os, math, argparse, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument('--mod', default='blender_vaches_v8'); ap.add_argument('--robe', default='r01'); ap.add_argument('--out', required=True)
ap.add_argument('--espece', default='vache'); ap.add_argument('--pose', default='debout'); ap.add_argument('--frame', type=int, default=0); ap.add_argument('--res', type=int, default=800); ap.add_argument('--spp', type=int, default=40)
ap.add_argument('--vues', default='profil,trois_quarts,face'); ap.add_argument('--voxel', type=float, default=0.012); ap.add_argument('--zoom', default='')
a = ap.parse_args()
M = importlib.import_module(a.mod)
R = {r['id']: r for r in M.ROBES}[a.robe]
st = M.Studio(ech=6, samples=a.spp, threads=3)           # lumières, monde, sol du studio ; la caméra iso est remplacée
sc = st.sc; rank = [q['id'] for q in M.ROBES if q['gab'] == R['gab']].index(R['id'])
kw = dict(poil=M.POIL_DEFAUT) if getattr(M, 'POIL_DEFAUT', '') else {}
if a.espece == 'vache': c = M.Cow(M.profil_robe(R, rank), voxel=a.voxel, robe=R, **kw); tab = M.COW_POSES
else: c = M.Cow('veau', voxel=a.voxel, robe=R, **kw); tab = M.VEAU_POSES
nfr, fn = tab[a.pose][:2]; c.pose(fn(a.frame, nfr, {})); c._look = 'W'
for ob_ in c.objects():
    if ob_.get('kind') == 'poil': ob_.visible_shadow = False
st.ground.visible_camera = True; st.ground.scale = (0.5, 0.5, 1)
for m in st.ground.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.20, 0.19, 0.16, 1)
cd = bpy.data.cameras.new('c'); cd.type = 'PERSP'; cd.lens = 85; cd.sensor_width = 36; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.color_depth = '8'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = a.res; sc.render.resolution_y = int(a.res * 0.72); sc.render.resolution_percentage = 100
A = c.A; ctr = Vector((0, 0.15 * A[1], 0.80 * A[2])); D = 8.6 * (1.0 if a.espece == 'vache' else 0.55)
VUES = dict(profil=(90, 8, 1.0), trois_quarts=(52, 14, 1.0), face=(0, 6, 0.9), arriere=(180, 8, 0.9), tete=(60, 6, 0.28), tete_profil=(90, 4, 0.26), pattes=(75, 3, 0.55), dos=(60, 40, 0.16))
from PIL import Image
imgs = []
for v in a.vues.split(','):
    az, el, z = VUES[v]; dist = D * z; ctr_v = Vector((0.0, -0.2 * A[1], 1.40 * A[2])) if v == 'dos' else Vector((0, 1.30 * A[1], 1.10 * A[2])) if v.startswith('tete') else (Vector((0, 0.25, 0.50)) if v == 'pattes' else ctr)
    azr = math.radians(az); elr = math.radians(el)
    pos = ctr_v + Vector((math.sin(azr) * math.cos(elr), math.cos(azr) * math.cos(elr), math.sin(elr))) * dist
    co.location = pos; co.rotation_euler = (ctr_v - pos).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(os.environ.get('TMPDIR', '/dev/shm'), 'pl_%s.png' % v); bpy.ops.render.render(write_still=True); imgs.append(Image.open(sc.render.filepath).convert('RGB').copy())
W = sum(i.width for i in imgs); H = max(i.height for i in imgs); sheet = Image.new('RGB', (W, H)); x = 0
for i in imgs: sheet.paste(i, (x, 0)); x += i.width
sheet.save(a.out, quality=92) if a.out.endswith('.jpg') else sheet.save(a.out); print('ok', a.out)
