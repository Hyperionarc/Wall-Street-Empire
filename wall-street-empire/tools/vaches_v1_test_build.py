#!/usr/bin/env python3
"""Fabrique une COPIE de test de city.html où lvCow() dessine les vaches 3D de assets/vaches_v1 (le jeu par défaut n'est pas modifié).
Usage : python3 wall-street-empire/tools/vaches_v1_test_build.py [sortie.html]   (défaut : /tmp/city_vaches_v1_test.html)
Le rendu par défaut reste celui de city.html ; ici `function lvCow` devient un aiguilleur : sprite 3D si disponible, sinon l'ancienne vache vectorielle (lvCow_v1)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'city.html'), encoding='utf-8').read()
idx = json.load(open(os.path.join(ROOT, 'assets', 'vaches_v1', 'index.json'), encoding='utf-8'))
patch = open(os.path.join(ROOT, 'tools', 'vaches_v1_patch.js'), encoding='utf-8').read()
for e in idx['entrees']:
    for k in ('bbox_alpha_2x', 'pieds_px_2x', 'bouche_px_2x'): e.pop(k, None)          # allège l'index injecté
patch = patch.replace('%%BASE%%', 'file://' + os.path.join(ROOT, 'assets', 'vaches_v1') + '/').replace('%%INDEX%%', json.dumps({'robes': idx['robes'], 'echelle': idx['echelle'], 'entrees': idx['entrees']}))
old = 'function lvCow(g, x, y, m, o) {'
assert src.count(old) == 1, 'lvCow() introuvable'
new = 'function lvCow(g, x, y, m, o) { if (window.__V1 && window.__V1.draw(g, x, y, m, o)) return; return lvCow_v1(g, x, y, m, o); }\nwindow.__lvCow = lvCow; window.__lvCow_v1 = lvCow_v1;\nfunction lvCow_v1(g, x, y, m, o) {'
out = src.replace(old, new).replace('</head>', '<script>' + patch + '</script></head>', 1)
dst = sys.argv[1] if len(sys.argv) > 1 else '/tmp/city_vaches_v1_test.html'
open(dst, 'w', encoding='utf-8').write(out); print(dst, round(len(out) / 1e6, 1), 'Mo')
