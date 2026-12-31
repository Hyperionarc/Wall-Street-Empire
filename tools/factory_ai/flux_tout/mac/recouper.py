#!/usr/bin/env python3
"""Recoupe avec detourage_fin.py les images déjà peintes et retenues (journal : ok), sans rien repeindre. Sortie : un .webp par bâtiment.
    python3 recouper.py <dossier travail> <dossier sortie>"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from multiprocessing import Pool
from PIL import Image
import detourage_fin as DF


def un(a):
    ident, brut, T, S = a
    try:
        g = Image.open(f'{T}/gabarits/{ident}_gab_alpha.png').convert('RGBA'); b = Image.open(f'{T}/{brut}'); m = json.load(open(f'{T}/gabarits/{ident}_gab.json'))
        if b.size != g.size: return f'{ident} tailles différentes {b.size} {g.size}'
        im, _ = DF.detourer(b, g); ox, oy = m['decalage']; w, h = [round(v * m['echelle']) for v in m['taille_source']]
        haut = min(oy, 70); im = im.crop((ox, oy - haut, ox + w, oy + h))                     # place au-dessus du cadre d'origine pour les antennes ; « haut » est noté pour garder l'ancrage au sol
        im.save(f'{S}/{ident}.webp', quality=95, method=5); return dict(id=ident, haut=haut, taille=im.size, source=m['taille_source'], echelle=m['echelle'])
    except Exception as e: return f'{ident} {type(e).__name__} {e}'


if __name__ == '__main__':
    T, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True); bons = {}
    for l in open(f'{T}/journal.jsonl'):
        try: e = json.loads(l)
        except ValueError: continue
        if e.get('evt') == 'essai' and e.get('ok') and str(e['job']).startswith('aaa_'): bons[e['job']] = e['brut']
    with Pool(3) as p: r = p.map(un, [(k, v, T, S) for k, v in sorted(bons.items())])
    json.dump([x for x in r if isinstance(x, dict)], open(f'{S}/recoupe.json', 'w'), indent=0)
    print(len(bons), 'retenues,', sum(isinstance(x, dict) for x in r), 'recoupées'); [print(' ', x) for x in r if not isinstance(x, dict)]
