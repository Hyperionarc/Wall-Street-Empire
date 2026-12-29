#!/usr/bin/env python3
"""Mode « générer seulement » : produit les rendus FLUX BRUTS (aucun contrôle, aucun détourage, aucun état) dans U2_RENDUS/sorties/brut/<id>_s<graine>.png.
Le contrôle se fait ensuite au conteneur : `orchestrateur.py importer <dossier>` (voir MAC_README.md). Reprenable : un rendu déjà écrit est sauté.
    generer_seul.py --ids a,b,c | @fichier   [--graine-idx 0]   # idx 0 = graine 42, 1 = 143, 2 = 777 (2e passe pour les rejets du contrôle)"""
import argparse, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); FT = os.path.normpath(os.path.join(ICI, '..')); FA = os.path.normpath(os.path.join(FT, '..'))
sys.path.insert(0, FT); sys.path.insert(0, FA)
import orchestrateur as O

ap = argparse.ArgumentParser(); ap.add_argument('--ids', required=True); ap.add_argument('--graine-idx', type=int, default=0); ap.add_argument('--sortie')
a = ap.parse_args()
ids = [x.split('#')[0].strip() for x in open(a.ids[1:])] if a.ids.startswith('@') else a.ids.split(',')
ids = [x for x in ids if x]; rendus = os.environ.get('U2_RENDUS', os.path.expanduser('~/Documents/u2-rendus')); sortie = a.sortie or os.path.join(rendus, 'sorties', 'brut'); os.makedirs(sortie, exist_ok=True)
jobs = {j['id']: j for j in O.construire_jobs()}          # reconstruit depuis le manifeste : prompts à jour
todo = []
for i in ids:
    j = jobs.get(i)
    if not j or not O.resolu(j): print('IGNORÉ (job ou gabarit absent) :', i); continue
    seed = j['seeds'][a.graine_idx]; f = os.path.join(sortie, f'{i}_s{seed}.png')
    if not os.path.exists(f): todo.append((j, seed, f))
print(len(todo), 'rendu(s) à produire sur', len(ids), flush=True)
if todo:
    from PIL import Image
    from moteur_diffusers import Producteur
    P = Producteur(json.load(open(os.path.join(FA, 'config.json'))))
    prompts = [O.prompt_final(j) for j, _, _ in todo]; P.embeddings(prompts)
    for (j, seed, f), prompt in zip(todo, prompts):
        if os.path.exists(os.path.join(O.T, 'STOP')): print('STOP demandé'); break
        meta = O.preparer(j); g, _ = O.gab_paths(j); W, H = meta['taille']; t0 = time.time()
        img = P.generer(prompt, seed, W, H, image=Image.open(g)); img.save(f + '.tmp.png'); os.replace(f + '.tmp.png', f)
        print(f"[{time.strftime('%H:%M:%S')}] {j['id']} s{seed} {W}x{H} : {time.time() - t0:.0f} s", flush=True)
