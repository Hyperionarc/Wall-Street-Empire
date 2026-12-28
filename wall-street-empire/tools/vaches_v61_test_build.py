#!/usr/bin/env python3
"""Fabrique une COPIE de test de city.html où lvCow() dessine les vaches 3D de assets/vaches_v61 (le jeu par défaut n'est pas modifié).
Usage : python3 wall-street-empire/tools/vaches_v61_test_build.py [sortie.html]   (défaut : /tmp/city_vaches_v61_test.html)
Le rendu par défaut reste celui de city.html ; ici `function lvCow` devient un aiguilleur : sprite 3D si disponible, sinon l'ancienne vache vectorielle (lvCow_v1)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'city.html'), encoding='utf-8').read()
idx = json.load(open(os.path.join(ROOT, 'assets', 'vaches_v61', 'index.json'), encoding='utf-8'))
patch = open(os.path.join(ROOT, 'tools', 'vaches_v61_patch.js'), encoding='utf-8').read()
for e in idx['entrees']:
    for k in ('bbox_alpha_2x', 'pieds_px_2x', 'bouche_px_2x', 'machoire_px_2x'): e.pop(k, None)          # allège l'index injecté
patch = patch.replace('%%BASE%%', 'file://' + os.path.join(ROOT, 'assets', 'vaches_v61') + '/').replace('%%INDEX%%', json.dumps({'robes': idx['robes'], 'echelle': idx['echelle'], 'entrees': idx['entrees']}))
old = 'function lvCow(g, x, y, m, o) {'
assert src.count(old) == 1, 'lvCow() introuvable'
new = 'function lvCow(g, x, y, m, o) { if (window.__V611 && window.__V611.draw(g, x, y, m, o)) return; return lvCow_v1(g, x, y, m, o); }\nwindow.__lvCow = lvCow; window.__lvCow_v1 = lvCow_v1;\nfunction lvCow_v1(g, x, y, m, o) {'
# v3 : le sens de marche est injecté dans la COPIE (déplacement en cases u,v) pour orienter les sprites ; city.html n'est pas touché
for a_, b_ in (("a.f = sx >= 0 ? 1 : -1; a.fx = 0.5 + 0.5 * Math.abs(sx) / n;", "a.f = sx >= 0 ? 1 : -1; a.hx = dx; a.hy = dy; a.fx = 0.5 + 0.5 * Math.abs(sx) / n;"),
               ("lvCow(g, q[0], q[1], m, { br: a.br, sd: a.sd, f: a.f, fx: a.fx, ph: a.ph,", "lvCow(g, q[0], q[1], m, { br: a.br, sd: a.sd, f: a.f, fx: a.fx, hx: a.mv ? a.hx : 0, hy: a.mv ? a.hy : 0, ph: a.ph,"),
               ("L.push([s0.y, s0.x, s0.y - bob, s1.x > s0.x, p0[0], p0[1], i, mv > 0.45]);", "L.push([s0.y, s0.x, s0.y - bob, s1.x > s0.x, p0[0], p0[1], i, mv > 0.45, p1[0] - p0[0], p1[1] - p0[1]]);"),
               ("o = { f: q[3] ? 1 : -1, fx: 0.85, ph: T * 6 + i, sd: i + 1 };", "o = { f: q[3] ? 1 : -1, fx: 0.85, ph: T * 6 + i, sd: i + 1, hx: mv ? q[8] : 0, hy: mv ? q[9] : 0 };")):
    assert src.count(a_) == 1, 'point d accroche introuvable : ' + a_[:50]
    src = src.replace(a_, b_)
out = src.replace(old, new).replace('</head>', '<script>' + patch + '</script></head>', 1)
dst = sys.argv[1] if len(sys.argv) > 1 else '/tmp/city_vaches_v61_test.html'
open(dst, 'w', encoding='utf-8').write(out); print(dst, round(len(out) / 1e6, 1), 'Mo')
