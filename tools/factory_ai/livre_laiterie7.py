#!/usr/bin/env python3
"""Livraison laiterie : EXT v6 + INT v7 dans assets/phase2_hd_cloud/pilote/ (fichiers nouveaux ; v3/v4/int v5 intacts ; seule l'entrée ferme_bovins_ext_v6.png est ajoutée à ancres.json).  livre_laiterie6.py SEED_EXT SEED_INT"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); T4 = os.path.join(ICI, 'travail', 'v4', 'cand')
se, si = sys.argv[1], sys.argv[2]; de = os.path.join(T4, f'laiterie_v6_{se}'); di = os.path.join(T4, f'laiterie_v7_int_{si}')
for sub in ('_meta', '_apercus'): os.makedirs(os.path.join(PIL_D, sub), exist_ok=True)
for d, n in ((de, 'ferme_bovins_ext_v6'), (di, 'ferme_bovins_int_v7')):
    shutil.copy(os.path.join(d, n + '.png'), PIL_D); shutil.copy(os.path.join(d, n + '_sans_vivants.png'), os.path.join(PIL_D, '_meta', n + '_sans_vivants.png'))
    if os.path.exists(os.path.join(d, '_meta', n + '.json')): shutil.copy(os.path.join(d, '_meta', n + '.json'), os.path.join(PIL_D, '_meta'))
for src, dst in (('controles.md', 'regles_ferme_bovins_ext_v6.md'), ('controles.json', 'regles_ferme_bovins_ext_v6.json')): shutil.copy(os.path.join(de, src), os.path.join(PIL_D, '_apercus', dst))
for src, dst in (('controles_int.md', 'regles_ferme_bovins_int_v7.md'), ('controles_int.json', 'regles_ferme_bovins_int_v7.json')): shutil.copy(os.path.join(di, src), os.path.join(PIL_D, '_apercus', dst))
af = os.path.join(PIL_D, 'ancres.json'); A = json.load(open(af)); an = json.load(open(os.path.join(de, 'ancres.json'))); k = 'ferme_bovins_ext_v6.png'
A[k] = an[k]; json.dump(A, open(af, 'w'), indent=1, ensure_ascii=False); open(af, 'a').write('\n'); print('livré')
