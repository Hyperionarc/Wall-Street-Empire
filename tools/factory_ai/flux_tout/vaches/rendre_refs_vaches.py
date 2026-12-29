#!/usr/bin/env python3
"""Rendu Blender des RÉFÉRENCES (gabarits de géométrie) de la vache laitière, pour FLUX.2 klein en mode édition.
Réutilise blender_vaches_v8 (anatomie par champ de distance, 12 robes) : même caméra orthographique 60° / 45°, même soleil (0,80 ; 0,35 ; -0,70) que le jeu.
Fond gris clair uni (205), AUCUNE ombre portée au sol, PNG 1024 x 768 (multiple de 16, comme le cochon héros), vache en grand (~65 % de la largeur).

    nice -n 10 env TMPDIR=/dev/shm python3 rendre_refs_vaches.py --sortie refs                       # tout : 4 poses x 8 directions, robe r01 (Holstein)
    nice -n 10 env TMPDIR=/dev/shm python3 rendre_refs_vaches.py --sortie refs --poses debout --dirs SE --samples 12 --apercu   # essai rapide
    ... --robes r01,r03,r07,r10   # robes simples (une pose debout SE par robe sert de gabarit de couleur)
Un rendu à la fois, reprise automatique (un PNG présent est sauté), écriture atomique. Écrit <sortie>/index.json (ancre, boîte, miroir)."""
import argparse, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); FA = os.path.normpath(os.path.join(ICI, '..', '..')); sys.path.insert(0, FA)
os.environ.setdefault('TMPDIR', '/dev/shm' if os.path.isdir('/dev/shm') else '/tmp')
import numpy as np
from PIL import Image
GRIS = (205, 205, 205)
W, H = 1024, 768
ECH = 30                                                   # f = ECH/6 = 5 : cellule (204,8 x 153,6) "@2x" -> 1024 x 768 px ; vache de 2,4 m = 134 x 5 = 670 px
ANCRE_CELL = (102.4, 117.0)                                # ancre au sol (cellule @2x) : 107 px de corps au-dessus, 30 en dessous, <= 83 de chaque côté
# pose : (nom dans COW_POSES de v8, frames retenues). Marche : deux phases opposées (pas gauche / pas droit) ; broute : tête au sol (frame 0).
POSES = {'debout': ('debout', [0]), 'broute': ('mange', [0]), 'couchee': ('couchee', [0]), 'marche': ('marche', [0, 6])}
DIRS = ['SE', 'NE', 'E', 'S', 'N', 'SO', 'NO', 'O']       # les 5 premières sont les « vraies » (FLUX), SO/NO/O = miroirs de SE/NE/E (ou rendues pour lumière correcte)
MIROIR = {'SO': 'SE', 'NO': 'NE', 'O': 'E'}


def nom(pose, fi, d, robe):
    return f"gab_{pose}{'' if len(POSES[pose][1]) == 1 else 'f%d' % fi}_{d}_{robe}.png"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sortie', default=os.path.join(ICI, 'refs')); ap.add_argument('--poses', default=','.join(POSES)); ap.add_argument('--dirs', default=','.join(DIRS))
    ap.add_argument('--robes', default='r01'); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--voxel', type=float, default=0.012)
    ap.add_argument('--apercu', action='store_true', help='échantillons réduits, pour essai'); ap.add_argument('--refaire', action='store_true')
    ap.add_argument('--bosse', type=float, default=None, help='remplace le paramètre « bosse » du profil (0 = sans bosse de hanche)'); ap.add_argument('--profil', default='vache_g2', help='gabarit de corpulence de blender_vaches_v8 (vache_g1..g4 ou vache)')
    a = ap.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    import blender_vaches_v8 as V
    V.PROFILS['vache_g5'] = dict(sx=1.06, sy=1.15, sz=1.07, tete=0.98, oreille=0.97, pis=True, bosse=0.0, queue_ax=-4, queue_lift=-2, oreilles=(-2, 2), label='robuste (tonneau profond, 2,5 m x 1,5 m) : audit 29/12 corpulence')
    if a.bosse is not None: V.PROFILS[a.profil]['bosse'] = a.bosse
    poses = a.poses.split(','); dirs = a.dirs.split(','); robes = a.robes.split(',')
    idx_f = os.path.join(a.sortie, 'index.json'); idx = json.load(open(idx_f)) if os.path.exists(idx_f) else {}
    a_faire = [(r, p, fi, d) for r in robes for p in poses for fi in POSES[p][1] for d in dirs
               if a.refaire or not (os.path.exists(os.path.join(a.sortie, nom(p, fi, d, r))) and os.path.exists(os.path.join(a.sortie, nom(p, fi, d, r).replace('.png', '_alpha.png'))))]
    if not a_faire:
        print('rien à rendre (tout existe)'); return
    st = V.Studio(ech=ECH, cell=(W * 6 / ECH, H * 6 / ECH), anc=ANCRE_CELL, samples=(10 if a.apercu else a.samples), threads=4)
    assert (st.W, st.H) == (W, H), (st.W, st.H)
    tmp = os.path.join(os.environ['TMPDIR'], 'flux_tout_vaches'); os.makedirs(tmp, exist_ok=True)
    vus = {}
    for r in robes:
        rb = next(x for x in V.ROBES if x['id'] == r)
        # un seul modèle par robe ; la robe est portée par les sommets
        c = V.Cow(a.profil, voxel=a.voxel, robe=rb); st.actors = [c]
        for p in poses:
            nfr, fn, _d, _f, _dep = V.COW_POSES[POSES[p][0]]
            for fi in POSES[p][1]:
                P = fn(fi, nfr, {}); P['extras'] = []                  # sans foin, langue ni gouttes : ces fils fins (brins verts) troublent FLUX ; l'herbe est demandée par le prompt
                c.pose(P)
                for d in dirs:
                    sortie = os.path.join(a.sortie, nom(p, fi, d, r))
                    alpha_f = sortie.replace('.png', '_alpha.png')
                    if os.path.exists(sortie) and os.path.exists(alpha_f) and not a.refaire: continue
                    t0 = time.time(); st.set_dir(c.root, d)
                    L = st.layers([c], tmp, samples=(10 if a.apercu else a.samples), shadow=False)           # pas d'ombre au sol
                    rgba = V.compose(L, rb); al = rgba[..., 3:4].astype(float) / 255.0
                    rgb = (rgba[..., :3] * al + np.array(GRIS) * (1 - al)).round().astype(np.uint8)
                    ys, xs = np.nonzero(rgba[..., 3] > 127)
                    tmpf = sortie + '.tmp.png'; Image.fromarray(rgb, 'RGB').save(tmpf, optimize=True); os.replace(tmpf, sortie)
                    tmpf = alpha_f + '.tmp.png'; Image.fromarray(np.dstack([rgba[..., :3], rgba[..., 3]]), 'RGBA').save(tmpf, optimize=True); os.replace(tmpf, alpha_f)     # gabarit RGBA : silhouette exacte pour le contrôle et le détourage
                    idx[os.path.basename(sortie)] = dict(pose=p, frame=fi, dir=d, robe=r, taille=[W, H], ancre_px=[round(st.ax, 1), round(st.ay, 1)],
                                                         boite=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], px_par_m_sol=round(st.ppm4, 2), px_par_m_vertical=round(st.ppm_v4, 2),
                                                         miroir_de=MIROIR.get(d), flux=d in ('SE', 'NE', 'E', 'S', 'N'), profil=a.profil, secondes=round(time.time() - t0, 1))
                    json.dump(idx, open(idx_f + '.tmp', 'w'), indent=1); os.replace(idx_f + '.tmp', idx_f)
                    print('OK', os.path.basename(sortie), round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    main()
