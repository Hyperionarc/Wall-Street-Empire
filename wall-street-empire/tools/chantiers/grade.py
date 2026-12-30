#!/usr/bin/env python3
"""Étalonnage chaud des sites de chantier (palette plus riche, cible Anno) : saturation +30 %, légère courbe de contraste, teinte chaude.
Retouche uniquement les couleurs (le canal alpha et la géométrie, donc la pente 0,500 et le losange du méta, restent identiques).
Usage : python3 wall-street-empire/tools/chantiers/grade.py   (idempotent : le méta retient `grade` ; relancer après un nouveau rendu Blender du même nom)"""
import json, os, sys
from PIL import Image, ImageEnhance
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
META = os.path.join(RACINE, 'wall-street-empire', 'tools', 'chantiers', 'meta_chantiers.json')
meta = json.load(open(META))
n = 0
for nom, m in meta.items():
    if m.get('kind') != 'site' or m.get('grade') == 1: continue
    p = os.path.join(RACINE, 'assets', 'phase2_hd', nom + '.png')
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGBA'); r, g, b, a = im.split(); rgb = Image.merge('RGB', (r, g, b))
    rgb = ImageEnhance.Color(rgb).enhance(1.32); rgb = ImageEnhance.Contrast(rgb).enhance(1.10)
    r, g, b = rgb.split(); r = r.point(lambda v: min(255, int(v * 1.035))); b = b.point(lambda v: int(v * 0.95))
    Image.merge('RGBA', (r, g, b, a)).save(p); m['grade'] = 1; n += 1
json.dump(meta, open(META, 'w'), indent=1, ensure_ascii=False)
print(n, 'sites étalonnés')
