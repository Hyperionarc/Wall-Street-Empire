#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v2 : rendu final (2 passes : retire les poules cachées derrière un volume), copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v2.png (+ _meta), contrôles I1-I20, tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets_int2_livrer.py"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int2 as SI, verifier_poulets_int2 as VI
NOM = 'ferme_poulets_int_v2'; PIL_D = FP.PIL_D


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int2'); sc = SI.rendre(); SI.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = SI.rendre(ignore=cachees); SI.finaliser(sc, out)
    os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    L = VI.verifier(PIL_D, NOM); os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    json.dump(dict(controles=L, poules_retirees=len(cachees)), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v2.json'), 'w'), indent=1, ensure_ascii=False)
    md = ['### Ferme de poulets, intérieur v2 : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600, rendu procédural + sprites isolés, sans FLUX). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée.', '',
          '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v2.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
