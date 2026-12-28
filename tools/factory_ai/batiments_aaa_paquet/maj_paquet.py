#!/usr/bin/env python3
"""Régénère le paquet : copie les sources Blender du dépôt dans src/ et écrit manifeste.json depuis le catalogue (blender_bat_gen.py --liste). À relancer après toute modification du catalogue ou des modèles.
    python3 tools/factory_ai/batiments_aaa_paquet/maj_paquet.py [--ppc 396 --samples 64]"""
import argparse, json, os, shutil, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__)); DEP = os.path.dirname(ICI)
SOURCES = ['blender_iso_gabarit.py', 'blender_iso_commun.py', 'blender_bat_lib.py', 'blender_batiments_aaa.py', 'blender_bat_gen.py', 'blender_bat_equip.py', 'blender_bat_equip2.py', 'blender_bat_hab2.py', 'blender_bat_indus.py']
LOTS = [('habitat', ('mai_', 'mdv', 'rap', 'hau', 'res', 'hab_')), ('commerces', ('bou', 'eq_super', 'eq_hyper', 'eq_marche', 'eq_agence', 'eq_mall')), ('bureaux', ('bur', 'eq_banque', 'eq_siege', 'eq_rd')), ('tours', ('tw',)), ('equipements', ('eq_',)), ('speciaux', ('spc_',))]
ORDRE_LOT = ['habitat', 'commerces', 'bureaux', 'tours', 'equipements', 'speciaux']


def lot_de(i):
    if i.startswith('rap4_co'): return 'commerces'
    return next((l for l, pre in LOTS if i.startswith(pre)), 'habitat')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--ppc', type=int, default=792); ap.add_argument('--samples', type=int, default=256); a = ap.parse_args()
    os.makedirs(os.path.join(ICI, 'src'), exist_ok=True)
    for f in SOURCES: shutil.copyfile(os.path.join(DEP, f), os.path.join(ICI, 'src', f))
    txt = subprocess.run([sys.executable, os.path.join(DEP, 'blender_bat_gen.py'), '--liste'], capture_output=True, text=True).stdout
    ent = []; REMPLACES = {'spc_usine1_a', 'spc_usine2_a', 'spc_usine3_a', 'spc_usine4_a', 'spc_fonderie_a', 'spc_plant_a', 'spc_nuclear_a'}   # remplacés par les versions _b/_c de l'audit : plus de rendu Mac inutile
    for l in txt.splitlines():
        p = l.split()
        if len(p) == 4 and p[1].isdigit() and p[0] not in REMPLACES: ent.append({'id': p[0], 'lot': lot_de(p[0]), 'cases': [int(p[2]), int(p[3])], 'etages_visibles': int(p[1]), 'ppc': a.ppc, 'samples': a.samples, 'sortie': 'aaa_%s.png' % p[0]})
    ent.sort(key=lambda e: (ORDRE_LOT.index(e['lot']), e['id']))
    json.dump({'version': 1, 'note': 'ppc 396 = 1x (losange de dalle 396 px) ; 792 = 2x. Soleil, ciel, camera : fixes dans src/blender_iso_commun.py (identiques au jeu).', 'rendus': ent}, open(os.path.join(ICI, 'manifeste.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(ent), 'rendus dans manifeste.json ;', ', '.join('%s %d' % (l, sum(e['lot'] == l for e in ent)) for l in ORDRE_LOT))


if __name__ == '__main__':
    main()
