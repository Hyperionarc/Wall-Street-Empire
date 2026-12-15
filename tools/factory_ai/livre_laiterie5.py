#!/usr/bin/env python3
"""Livraison laiterie v5 (intérieur seulement) dans assets/phase2_hd_cloud/pilote/ : fichiers _v5 nouveaux ; v3 et v4 intacts ; ancres.json inchangé. livre_laiterie5.py SEED_INT"""
import os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
di = os.path.join(ICI, 'travail', 'v4', 'cand', f'laiterie_v5_int_{sys.argv[1]}'); n = 'ferme_bovins_int_v5'
for sub in ('_meta', '_apercus'): os.makedirs(os.path.join(PIL_D, sub), exist_ok=True)
shutil.copy(os.path.join(di, n + '.png'), PIL_D); shutil.copy(os.path.join(di, '_meta', n + '.json'), os.path.join(PIL_D, '_meta')); shutil.copy(os.path.join(di, n + '_sans_vivants.png'), os.path.join(PIL_D, '_meta'))
shutil.copy(os.path.join(di, 'controles_int.md'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v5.md')); shutil.copy(os.path.join(di, 'controles_int.json'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v5.json'))
print('livré')
