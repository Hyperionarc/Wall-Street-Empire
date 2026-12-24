#!/usr/bin/env python3
"""Emballe les rendus du chantier naval v2 (chantier.js : chantier_naval_v2, chantier_remorqueur_v2) pour le jeu.

Usage (noms _v2 ou _v3) : python3 wall-street-empire/tools/sprites_procedural/pack_chantier_v2.py <dossier de rendu render.js --out ...> [noms...]
 - recadre les rangées transparentes en haut de l'image (la boîte englobante du rendu laisse du vide au-dessus des volumes bas) ; le losange de la dalle et l'ancre suivent ;
 - écrit assets/phase2_hd/<nom>.png (jamais sur un nom existant : seuls les noms *_v2 sont acceptés) ;
 - écrit wall-street-empire/tools/sprites_procedural/chantier_v2_meta.json et affiche l'entrée P2DIM [w, h, x0, y0, x1, y1, xg, xd, yc, 1.0, -1, -1] à coller dans CN2_DIM (game.template.html), calculée comme tools/build.py.
"""
import json, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
src = sys.argv[1]; names = sys.argv[2:] or ['chantier_naval_v2', 'chantier_remorqueur_v2']
meta_in = json.load(open(os.path.join(src, 'meta.json'))); mf = os.path.join(HERE, 'chantier_v2_meta.json'); meta = json.load(open(mf)) if os.path.exists(mf) else {}
for n in names:
    assert n.endswith(('_v2', '_v3')), 'seuls les noms _v2 et _v3 sont écrits (ASSETS_VERROUILLES.md)'
    im = Image.open(os.path.join(src, n + '.png')).convert('RGBA'); m = meta_in[n]
    top = (im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, im.width, im.height))[1]
    top = max(0, min(top - 6, int(min(p[1] for p in m['dia']) - 6)))   # garde 6 px de marge, jamais au-dessus du losange
    im = im.crop((0, top, im.width, im.height)); dia = [[p[0], round(p[1] - top, 1)] for p in m['dia']]
    out = os.path.join(REPO, 'assets', 'phase2_hd', n + '.png'); im.save(out, optimize=True)
    bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    dim = [im.width, im.height] + list(bb) + [dia[3][0], dia[1][0], round((dia[0][1] + dia[2][1]) / 2, 1), 1.0, -1, -1]
    meta[n] = {'w': im.width, 'h': im.height, 'cases': m['cases'], 'dia': dia, 'dim': dim, 'recadre_haut_px': top}
    print(n, im.size, 'recadré de', top, 'px en haut ->', out); print('  CN2_DIM', n, json.dumps(dim))
json.dump(meta, open(mf, 'w'), indent=1); open(mf, 'a').write('\n')
