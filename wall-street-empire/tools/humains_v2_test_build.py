#!/usr/bin/env python3
"""Fabrique une COPIE de test de city.html où person() dessine les acteurs 3D de assets/humains_v2 (le jeu par défaut n'est pas modifié).
Usage : python3 wall-street-empire/tools/humains_v2_test_build.py [sortie.html]   (défaut : /tmp/city_humains_v2_test.html)
Le rendu par défaut reste celui de city.html ; ici `function person` devient un aiguilleur : sprite 3D si disponible, sinon l'ancienne poupée (person_v1)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'city.html'), encoding='utf-8').read()
idx = json.load(open(os.path.join(ROOT, 'assets', 'humains_v2', 'index.json'), encoding='utf-8'))
patch = open(os.path.join(ROOT, 'tools', 'humains_v2_patch.js'), encoding='utf-8').read()
for e in idx['entrees']: e.pop('bbox_alpha_2x', None)          # allège l'index injecté
patch = patch.replace('%%BASE%%', 'file://' + os.path.join(ROOT, 'assets', 'humains_v2') + '/').replace('%%INDEX%%', json.dumps({'directions': idx['directions'], 'entrees': idx['entrees']}))
old = 'function person(g, x, y, o) {'
assert src.count(old) == 1, 'person() introuvable'
new = 'function person(g, x, y, o) { if (window.__H2) { const r = window.__H2.draw(g, x, y, o); if (r) return r; } return person_v1(g, x, y, o); }\nwindow.__person = person; window.__person_v1 = person_v1;\nfunction person_v1(g, x, y, o) {'
out = src.replace(old, new).replace('</head>', '<script>' + patch + '</script></head>', 1)
dst = sys.argv[1] if len(sys.argv) > 1 else '/tmp/city_humains_v2_test.html'
open(dst, 'w', encoding='utf-8').write(out); print(dst, round(len(out) / 1e6, 1), 'Mo')
