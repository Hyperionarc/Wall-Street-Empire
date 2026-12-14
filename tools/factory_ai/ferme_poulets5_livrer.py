#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v5 : copie travail/v2/cand/poulets_v5 vers assets/phase2_hd_cloud/pilote/ (ferme_poulets_ext_v5.png + _meta), refait tous les contrôles (v4 + F16) sur le fichier livré, écrit le tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets5_livrer.py"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, verifier_poulets4 as V4, verifier_poulets5 as V5
T = FP.T; PIL_D = FP.PIL_D; NOM = 'ferme_poulets_ext_v5'


def main():
    src = os.path.join(T, 'cand', 'poulets_v5'); os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True)
    shutil.copy(os.path.join(src, NOM + '.png'), os.path.join(PIL_D, NOM + '.png'))
    shutil.copy(os.path.join(src, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    shutil.copy(os.path.join(src, NOM + '_sans_poules.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_poules.png'))
    M = json.load(open(os.path.join(PIL_D, '_meta', NOM + '.json')))
    Rg, L, _, tem = V5.verifier(NOM, PIL_D, {'camion_betail': V4.PLEIN}, M.get('sol_couleur'), temoin=os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v4_sans_poules.png'))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    json.dump(dict(geom=Rg, contenu=L, temoin_v4=tem), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v5.json'), 'w'), indent=1, ensure_ascii=False)
    md = ['### Ferme de poulets v5 (extérieur) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (v4 dont mangeoires/abreuvoirs/auges sont redessinés nets ; pas de FLUX). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée.', '',
          '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in Rg + L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x.get('statut', 'VÉRIFIÉE')} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v5.md'), 'w').write('\n'.join(md) + '\n')
    for x in Rg + L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
    return all(x['ok'] for x in Rg + L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
