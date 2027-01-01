"""Laiterie v20 / v16 sans aucune vache + profondeur + place de chaque bete (pour poser ensuite la vache unique).  python etable_vide.py <int|ext> <sortie.png> [pct]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); FA = os.path.dirname(ICI); sys.path.insert(0, FA); os.chdir(FA)
os.environ['WSE_VACHES'] = 'lib'; mode, out = sys.argv[1], os.path.abspath(sys.argv[2]); pct = sys.argv[3] if len(sys.argv) > 3 else '200'
import json, numpy as np
import vaches_sprites as VS, blender_laiterie_axe as AX
def composer(img, depth, cows, proj, ppm, **k):          # a la place de la pose des sprites : on enregistre tout
    np.savez_compressed(out.replace('.png', '_prof.npz'), d=depth.astype(np.float32))
    L = [dict(u=u, v=v, th=th, pose=p, z=z, px=proj(u, v, z)[0], py=proj(u, v, z)[1], da=proj(u, v, z)[2]) for (u, v, th, p, z) in cows]
    json.dump(dict(ppm=ppm, vaches=L), open(out.replace('.png', '_places.json'), 'w')); return img
VS.composer = composer; r0 = AX.BC.rendre
def rendre(sc, *a, **k): sc.render.threads = 4; return r0(sc, *a, **k)
AX.BC.rendre = rendre
sys.argv = ['x', '--', mode, '--samples', '28', '--pct', pct, '--sun', '1.3', '--sky', '0.06', '--out', out] + (['--intmod', 'blender_laiterie_int_v19'] if mode == 'int' else [])
AX.principal()
