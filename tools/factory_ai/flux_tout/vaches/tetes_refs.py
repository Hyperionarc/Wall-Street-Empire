#!/usr/bin/env python3
"""Position de la TÊTE (oeil, nez) de chaque gabarit de vache dans l'image 1024x768 : refs/tetes.json. Projection des parties 3D 'oeil' et 'narine' (sans rendu : ~1 s par vue).
Sert au contrôle d'identité de la tête (tete_vache.py).
    nice -n 10 env TMPDIR=/dev/shm python3 tetes_refs.py --refs refs"""
import argparse, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); FA = os.path.normpath(os.path.join(ICI, '..', '..')); sys.path.insert(0, FA); sys.path.insert(0, ICI)
os.environ.setdefault('TMPDIR', '/dev/shm')
import numpy as np
from PIL import Image
import rendre_refs_vaches as R


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--refs', default=os.path.join(ICI, 'refs')); ap.add_argument('--dirs', default='SE,NE,E,S,N'); a = ap.parse_args()
    import blender_vaches_v8 as V
    SDF = V.SDF; idx = json.load(open(os.path.join(a.refs, 'index.json')))
    st = V.Studio(ech=R.ECH, cell=(R.W * 6 / R.ECH, R.H * 6 / R.ECH), anc=R.ANCRE_CELL, samples=6, threads=4)
    rb = next(x for x in V.ROBES if x['id'] == 'r01'); c = V.Cow('vache_g2', voxel=0.012, robe=rb); st.actors = [c]
    tmp = os.path.join(os.environ['TMPDIR'], 'flux_tout_tetes'); os.makedirs(tmp, exist_ok=True)
    import bpy
    from mathutils import Vector
    def centre(o):
        dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); pts = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
        return sum(pts, Vector()) / max(1, len(pts))
    noms = c.obj.keys(); print('parties:', [k for k in noms if 'oeil' in k or 'narine' in k or 'mach' in k])
    sortie = os.path.join(a.refs, 'tetes.json'); res = json.load(open(sortie)) if os.path.exists(sortie) else {}
    for p, (cle, frames) in R.POSES.items():
        nfr, fn, _d, _f, _dep = V.COW_POSES[cle]
        for fi in frames:
            P = fn(fi, nfr, {}); P['extras'] = []; c.pose(P)
            for d in a.dirs.split(','):
                nm = R.nom(p, fi, d, 'r01'); st.set_dir(c.root, d); bpy.context.view_layer.update()
                oeil = [centre(c.obj[k]) for k in noms if k.startswith('oeil')]; nar = [centre(c.obj[k]) for k in noms if k.startswith('narine')]
                e = sum(oeil, Vector()) / len(oeil); n = sum(nar, Vector()) / len(nar)
                res[nm] = dict(oeil=[round(v, 1) for v in st.project4(e)], nez=[round(v, 1) for v in st.project4(n)])
                print('OK', nm, res[nm], flush=True)
    json.dump(res, open(sortie, 'w'), indent=1)


if __name__ == '__main__':
    main()
