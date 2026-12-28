#!/usr/bin/env python3
"""PNG rendus (produire.py --png) -> WebP du jeu + manifest.json : python3 convertir.py <dossier_png> <dossier_sortie> [qualite]"""
import os, sys, json
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; q = int(sys.argv[3]) if len(sys.argv) > 3 else 84
os.makedirs(dst, exist_ok=True); man = {}
for f in sorted(os.listdir(src)):
    if not f.endswith('.png'): continue
    n = f[:-4]; Image.open(os.path.join(src, f)).convert('RGBA').save(os.path.join(dst, n + '.webp'), 'WEBP', quality=q, alpha_quality=100, method=6)
    nom, v = n[3:].rsplit('_', 1); man.setdefault(nom, []).append(int(v))
json.dump({k: sorted(v) for k, v in man.items()}, open(os.path.join(dst, 'manifest.json'), 'w')); print(len(man), 'familles')
