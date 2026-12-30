#!/usr/bin/env python3
"""Photo produit « laptop » : FLUX.2 klein 4B en mode ÉDITION avec le rendu Blender (blender_laptop_gabarit.py) comme référence de géométrie.
    nice -n 10 /root/imggen/venv/bin/python flux_tout/laptop_edit.py --gab <gabarit.png> --out-dir <dossier> --seeds 11,22,33 [--w 1280 --h 720]
Sorties : <out-dir>/laptop_g<i>.jpg (1280x720, qualité 93). Garde-fou RAM du Producteur (13 Go). Un seul job lourd à la fois : arrêter le lot avant."""
import argparse, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); FA = os.path.normpath(os.path.join(ICI, '..'))
sys.path.insert(0, FA)
from moteur_diffusers import relance_jemalloc
relance_jemalloc()
from moteur_diffusers import Producteur
from PIL import Image

PROMPT = ("photographie de produit photoréaliste, même géométrie, mêmes proportions, aucun logo ni texte, touches vides. "
          "Photorealistic product photograph of this exact laptop: keep exactly the same shape, the same camera angle and the same proportions, "
          "the screen and the base have exactly the same width, a dark cylindrical hinge runs across the full width between them, thick anthracite aluminium body with slightly chamfered edges, "
          "blank keycaps with no characters and no symbols, plain trackpad, ports on the side, no logo, no text, no brand mark, no notch, "
          "abstract colourful gradient wallpaper on the screen, dark desk, dark cinematic soft lighting, shallow depth of field, high-end advertising photo.")

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--gab', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--seeds', default='11,22,33')
    ap.add_argument('--w', type=int, default=1280)
    ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--prefix', default='laptop_g')
    ap.add_argument('--echelle', type=float, default=1.0)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(FA, 'config.json')))
    P = Producteur(cfg)
    P.embeddings([PROMPT])
    ref = Image.open(a.gab).convert('RGB')
    os.makedirs(a.out_dir, exist_ok=True)
    for i, s in enumerate([int(x) for x in a.seeds.split(',')], 1):
        t0 = time.time()
        img = P.generer(PROMPT, s, a.w, a.h, image=ref, echelle=a.echelle)
        if img.size != (a.w, a.h):
            img = img.resize((a.w, a.h), Image.LANCZOS)
        p = os.path.join(a.out_dir, f'{a.prefix}{i}.jpg')
        img.save(p, quality=93)
        print(f'seed {s} -> {p} en {time.time() - t0:.0f} s (pic RAM {P.pic} Mo)', flush=True)
    # le cache d'embeddings de CE prompt est supprimé (7,9 Mo)
    try:
        os.remove(P._chemin_emb(PROMPT))
    except OSError:
        pass
