#!/usr/bin/env python3
"""Livraison d'une ferme : choisit (contrôles automatiques) la meilleure vue extérieure et la meilleure coupe, garde la 2e de chaque en candidat,
copie dans assets/phase2_hd_cloud/pilote/ (ne remplace AUCUN sprite existant), écrit le tableau pass/fail.   /root/imggen/venv/bin/python ferme_livrer.py cochons"""
import glob, json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ferme_final as FF, fermes_post as FP, verifier_regles as VR, verifier_fermes as VF
from dossiers_fermes import DOSSIERS
T = FP.T; PIL_D = FP.PIL_D; CAND = os.path.join(PIL_D, 'candidats')


def livrer(cle, graine_ext=None, ext_seul=False, graine_int=None):
    D = DOSSIERS[cle]; nom_e = f'ferme_{cle}_ext'; nom_i = f'ferme_{cle}_int'
    vehs, rv = FF.choisir_vehicules(cle)
    ext = FF.finaliser_ext(cle, vehs)
    if graine_ext: ext.sort(key=lambda r: (r['n_ko'] > 0, r['seed'] != graine_ext, r['n_ko'], r['seed']))      # choix visuel du patron/agent parmi les candidats conformes
    ints = [] if ext_seul else FF.finaliser_int(cle)          # ext_seul : la coupe livrée est VERROUILLÉE (ni régénérée ni modifiée)
    os.makedirs(CAND, exist_ok=True); os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); os.makedirs(FP.VEH_D, exist_ok=True)
    # véhicules retenus -> pilote/vehicules/
    for n, f in vehs.items():
        shutil.copy(f, os.path.join(FP.VEH_D, n + '.png')); shutil.copy(f[:-4] + '.json', os.path.join(FP.VEH_D, n + '.json'))
    # intérieur : score = écart de teinte des murs (F9) contre la meilleure vue extérieure
    best_ext = ext[0]; d_ext = os.path.dirname(best_ext['fichier'])
    for it in ints:
        shutil.copy(it['fichier'], os.path.join(d_ext, nom_i + '.png'))
        L = VF.verifier_ferme(cle, nom_e, nom_i, vehs, d=d_ext); it['tests'] = [x for x in L if x['code'].startswith('F9')]
        de = [x['mesure'] for x in it['tests'] if x['code'] == 'F9']; it['de_murs'] = de[0] if de else 99
        it['ok'] = it['ok'] and all(x['ok'] for x in it['tests'])
    ints.sort(key=lambda r: (not r['ok'], r['de_murs']))
    if graine_int: ints.sort(key=lambda r: r['seed'] != graine_int)          # choix visuel (la teinte des murs F9 est un simple proxy)
    out = dict(ext=[], int=[])
    for rang, r in enumerate(ext[:2]):
        suf = '' if rang == 0 else '_candidat_B'
        shutil.copy(r['fichier'], os.path.join(PIL_D if rang == 0 else CAND, nom_e + suf + '.png'))
        if rang == 0:
            d = os.path.dirname(r['fichier']); shutil.copy(os.path.join(d, '_meta', nom_e + '.json'), os.path.join(PIL_D, '_meta', nom_e + '.json'))
            an = json.load(open(os.path.join(PIL_D, 'ancres.json'))) if os.path.exists(os.path.join(PIL_D, 'ancres.json')) else {}
            an.update(json.load(open(os.path.join(d, 'ancres.json')))); json.dump(an, open(os.path.join(PIL_D, 'ancres.json'), 'w'), indent=1)
        out['ext'].append(dict(seed=r['seed'], ko=r['ko'], rang='retenue' if rang == 0 else 'candidate B'))
    for rang, r in enumerate(ints[:2]):
        shutil.copy(r['fichier'], os.path.join(PIL_D if rang == 0 else CAND, nom_i + ('' if rang == 0 else '_candidat_B') + '.png'))
        out['int'].append(dict(seed=r['seed'], de_murs=r['de_murs'], ok=r['ok'], rang='retenue' if rang == 0 else 'candidate B'))
    # tableau final sur les fichiers livrés
    _, Rg = VR.regles(os.path.join(PIL_D, nom_e + '.png'))
    Rc = VF.verifier_ferme(cle, nom_e, nom_i, vehs, d=PIL_D)
    rap = dict(cle=cle, geom=Rg, contenu=Rc, non_mesurables=VF.NON_MESURABLES, choix=out, vehicules={n: os.path.basename(f) for n, f in vehs.items()})
    json.dump(rap, open(os.path.join(PIL_D, '_apercus', f'regles_ferme_{cle}.json'), 'w'), indent=1, ensure_ascii=False)
    md = [f'### Ferme {cle} : règles mesurées', '', '| # | Règle | Seuil | Mesure | Verdict | Source |', '|---|---|---|---|---|---|']
    for x in Rg: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | sprite final |")
    for x in Rc: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['source']} |")
    md += ['', 'Non mesurables automatiquement (candidats à montrer au patron) :'] + [f'- {a} : {b}' for a, b in VF.NON_MESURABLES]
    open(os.path.join(PIL_D, '_apercus', f'regles_ferme_{cle}.md'), 'w').write('\n'.join(md) + '\n')
    return rap


if __name__ == '__main__':
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    rap = livrer(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else None, ext_seul='--ext-seul' in sys.argv, graine_int=int(sys.argv[sys.argv.index('--int') + 1]) if '--int' in sys.argv else None)
    for x in rap['geom'] + rap['contenu']: print(f"{x['code']:12s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:60]}")
    print(rap['choix'])
