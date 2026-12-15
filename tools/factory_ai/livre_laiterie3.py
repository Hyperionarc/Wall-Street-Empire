#!/usr/bin/env python3
"""Livraison de la laiterie v3 dans assets/phase2_hd_cloud/pilote/ (nouveaux noms _v3, rien d'existant n'est modifié sauf l'ajout d'entrées dans ancres.json) :
ferme_bovins_ext_v3.png, ferme_bovins_int_v3.png, _meta/*.json, _meta/*_sans_vivants.png, _apercus/regles_ferme_bovins_v3.{md,json}, _apercus/regles_ferme_bovins_int_v3.{md,json}, laiterie_v3/ (sprites retenus).
    /root/imggen/venv/bin/python livre_laiterie3.py SEED_EXT SEED_INT"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); T4 = os.path.join(ICI, 'travail', 'v4', 'cand')
if __name__ == '__main__':
    se, si = sys.argv[1], sys.argv[2]; de = os.path.join(T4, f'laiterie_v3_{se}'); di = os.path.join(T4, f'laiterie_v3_int_{si}')
    for sub in ('_meta', '_apercus'): os.makedirs(os.path.join(PIL_D, sub), exist_ok=True)
    shutil.copy(os.path.join(de, 'ferme_bovins_ext_v3.png'), PIL_D); shutil.copy(os.path.join(de, '_meta', 'ferme_bovins_ext_v3.json'), os.path.join(PIL_D, '_meta'))
    shutil.copy(os.path.join(de, 'ferme_bovins_ext_v3_sans_vivants.png'), os.path.join(PIL_D, '_meta', 'ferme_bovins_ext_v3_sans_vivants.png'))
    shutil.copy(os.path.join(di, 'ferme_bovins_int_v3.png'), PIL_D); shutil.copy(os.path.join(di, '_meta', 'ferme_bovins_int_v3.json'), os.path.join(PIL_D, '_meta'))
    shutil.copy(os.path.join(di, 'ferme_bovins_int_v3_sans_vivants.png'), os.path.join(PIL_D, '_meta', 'ferme_bovins_int_v3_sans_vivants.png'))
    shutil.copy(os.path.join(de, 'controles.md'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_v3.md')); shutil.copy(os.path.join(de, 'controles.json'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_v3.json'))
    shutil.copy(os.path.join(di, 'controles_int.md'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v3.md')); shutil.copy(os.path.join(di, 'controles_int.json'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v3.json'))
    af = os.path.join(PIL_D, 'ancres.json'); A = json.load(open(af)); an = json.load(open(os.path.join(de, 'ancres.json')))
    A['ferme_bovins_ext_v3.png'] = an['ferme_bovins_ext_v3.png']; json.dump(A, open(af, 'w'), indent=1, ensure_ascii=False)
    print('livré')
