#!/usr/bin/env python3
"""Livraison laiterie v4 dans assets/phase2_hd_cloud/pilote/ (fichiers _v4 nouveaux ; v3 intacts ; seule l'entrée ferme_bovins_ext_v4.png est ajoutée à ancres.json). livre_laiterie4.py SEED_EXT SEED_INT"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.normpath(os.path.join(ICI, '..', '..')); PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote'); T4 = os.path.join(ICI, 'travail', 'v4', 'cand')
se, si = sys.argv[1], sys.argv[2]; de = os.path.join(T4, f'laiterie_v4_{se}'); di = os.path.join(T4, f'laiterie_v4_int_{si}')
for sub in ('_meta', '_apercus'): os.makedirs(os.path.join(PIL_D, sub), exist_ok=True)
for d, n in ((de, 'ferme_bovins_ext_v4'), (di, 'ferme_bovins_int_v4')):
    shutil.copy(os.path.join(d, n + '.png'), PIL_D); shutil.copy(os.path.join(d, '_meta', n + '.json'), os.path.join(PIL_D, '_meta')); shutil.copy(os.path.join(d, n + '_sans_vivants.png'), os.path.join(PIL_D, '_meta', n + '_sans_vivants.png'))
shutil.copy(os.path.join(de, 'controles.md'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_v4.md')); shutil.copy(os.path.join(de, 'controles.json'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_v4.json'))
shutil.copy(os.path.join(di, 'controles_int.md'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v4.md')); shutil.copy(os.path.join(di, 'controles_int.json'), os.path.join(PIL_D, '_apercus', 'regles_ferme_bovins_int_v4.json'))
af = os.path.join(PIL_D, 'ancres.json'); A = json.load(open(af)); an = json.load(open(os.path.join(de, 'ancres.json'))); k = [x for x in an if x.endswith('_v4.png')][0]
A[k] = an[k]; json.dump(A, open(af, 'w'), indent=1, ensure_ascii=False); open(af, 'a').write('\n'); print('livré')
