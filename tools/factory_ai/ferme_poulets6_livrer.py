#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v6 : copie travail/v2/cand/poulets_v6 vers assets/phase2_hd_cloud/pilote/ (ferme_poulets_ext_v6.png + _meta), refait les contrôles (verifier_poulets6.py, témoin v5) sur le fichier livré, écrit le tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets6_livrer.py"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, verifier_poulets6 as V6
T = FP.T; PIL_D = FP.PIL_D; NOM = 'ferme_poulets_ext_v6'


def main():
    src = os.path.join(T, 'cand', 'poulets_v6'); os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True)
    shutil.copy(os.path.join(src, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(src, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    shutil.copy(os.path.join(src, NOM + '_sans_poules.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_poules.png'))
    L, x = V6.verifier(NOM, PIL_D, temoin_v5=os.path.join(PIL_D, 'ferme_poulets_ext_v5.png')); os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v6.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets v6 (extérieur) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280 ; correctif de l\'audit v5 : toit intact, plus d\'auge rectangulaire, poules à l\'échelle et isolées ; pas de FLUX). Statut : VÉRIFIÉE = mesuré ; DÉCLARÉE = par construction.', '',
          '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for r in L: md.append(f"| {r['code']} | {r['enonce']} | {r['seuil']} | {r['mesure']} | {'OUI' if r['ok'] else 'NON'} | {r.get('statut', 'VÉRIFIÉE')} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v6.md'), 'w').write('\n'.join(md) + '\n')
    for r in L:
        if not r['ok']: print('NON', r['code'], r['mesure'])
    return all(r['ok'] for r in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
