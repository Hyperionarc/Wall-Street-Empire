#!/usr/bin/env python3
"""Laiterie (ext v16 / int v20) repeinte en réaliste par morceaux : FLUX.2 klein 4B (Apache 2.0) en mode édition, le rendu Blender sert de référence (plan, angle et positions inchangés).
    /root/imggen/venv/bin/python flux_laiterie.py <dossier> <image référence>:<int|ext>:<graine> ..."""
import json, os, sys, time
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ICI)
from moteur_diffusers import relance_jemalloc
relance_jemalloc()
from moteur_diffusers import Producteur
from PIL import Image
GARDE = (' Keep exactly the same isometric camera angle, the same layout, the same walls, gates, posts and fences, and every animal at the same place, in the same pose, facing the same way and with the same coat colour as in the reference image. '
         'Real adult dairy cows with natural anatomy: four legs, one udder, real short hair with soft sheen, defined hips, ribs, hocks, ears and muzzle. Not a toy, not plastic, not a 3D render: photograph, sharp fine detail, soft natural daylight. No text, no logo.')
SC = {'int': 'Photorealistic aerial photograph of the inside of a modern European dairy barn: brushed concrete floor with damp patches, dark slatted manure channels, loose golden straw bedding made of individual stalks, chopped green silage along the feed barrier, galvanised steel tubes, green painted steel gates, clear glass panels, real farm workers.',
      'ext': 'Photorealistic aerial photograph of a modern European dairy farm: cream rendered walls, grey corrugated fibre cement roof with skylights, green doors, trampled earth paddock with hoof marks, real grass, white calf hutches, galvanised fences, a tractor with round hay bales.'}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); P = Producteur(json.load(open(os.path.join(ICI, 'config.json')))); J = [a.split(':') for a in sys.argv[2:]]
    P.embeddings([SC[k] + GARDE for k in dict.fromkeys(k for _, k, _ in J)])
    for f, k, s in J:
        t0 = time.time(); ref = Image.open(f).convert('RGB'); W, H = ref.width // 16 * 16, ref.height // 16 * 16; ref = ref.crop((0, 0, W, H)); r = P.generer(SC[k] + GARDE, int(s), W, H, image=ref)
        n = os.path.splitext(os.path.basename(f))[0]; r.save(os.path.join(out, f'{n}_{s}.png')); print(n, s, r.size, round(time.time() - t0), 's', flush=True)
