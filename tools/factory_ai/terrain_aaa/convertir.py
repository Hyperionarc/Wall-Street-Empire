#!/usr/bin/env python3
"""(Conteneur, avec Pillow) PNG rendus (rendre.py) -> WebP du jeu + manifest.json : python3 convertir.py <dossier_png> <dossier_sortie> [qualite]"""
import os, sys, json
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; q = int(sys.argv[3]) if len(sys.argv) > 3 else 82
os.makedirs(dst, exist_ok=True); man = {}
for f in sorted(os.listdir(src)):
    if not (f.startswith('ta_') and f.endswith('.png')) or 'encours' in f: continue
    n = f[:-4]; Image.open(os.path.join(src, f)).convert('RGBA').save(os.path.join(dst, n + '.webp'), 'WEBP', quality=q, alpha_quality=100, method=6)
for f in sorted(os.listdir(dst)):   # manifeste = tout ce que contient le dossier de sortie (un lot partiel ne l'appauvrit pas)
    if f.startswith('ta_') and f.endswith('.webp'): nom, v = f[3:-5].rsplit('_', 1); man.setdefault(nom, []).append(int(v))
json.dump({k: sorted(v) for k, v in man.items()}, open(os.path.join(dst, 'manifest.json'), 'w')); print(len(man), 'familles')
