#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v2 : copie le candidat retenu dans assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v2.png (+ _meta, ancres), garde les autres candidats CONFORMES dans candidats/,
refait tous les contrôles sur le fichier livré et écrit le tableau (md + json).   /root/imggen/venv/bin/python ferme_poulets2_livrer.py 301 [seed_B ...]"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, verifier_poulets2 as V2
T = FP.T; PIL_D = FP.PIL_D; NOM = 'ferme_poulets_ext_v2'


def main(sd, autres):
    src = os.path.join(T, 'cand', f'poulets_v2_{sd}'); os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); os.makedirs(os.path.join(PIL_D, 'candidats'), exist_ok=True)
    shutil.copy(os.path.join(src, NOM + '.png'), os.path.join(PIL_D, NOM + '.png'))
    shutil.copy(os.path.join(src, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    shutil.copy(os.path.join(src, NOM + '_sans_poules.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_poules.png'))
    an = json.load(open(os.path.join(PIL_D, 'ancres.json'))); an.update(json.load(open(os.path.join(src, 'ancres.json')))); json.dump(an, open(os.path.join(PIL_D, 'ancres.json'), 'w'), indent=1, ensure_ascii=False)
    for k, o in enumerate(autres):
        so = os.path.join(T, 'cand', f'poulets_v2_{o}'); shutil.copy(os.path.join(so, NOM + '.png'), os.path.join(PIL_D, 'candidats', f'{NOM}_candidat_{"BCD"[k]}.png'))
    vs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    Rg, L = V2.verifier(NOM, PIL_D, vs, json.load(open(os.path.join(PIL_D, '_meta', NOM + '.json'))).get('sol_couleur'))
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    json.dump(dict(seed=sd, geom=Rg, contenu=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v2.json'), 'w'), indent=1, ensure_ascii=False)
    md = ['### Ferme de poulets v2 (extérieur) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (graine FLUX {sd}). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée ou non mesurable.', '',
          '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in Rg + L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x.get('statut', 'VÉRIFIÉE')} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v2.md'), 'w').write('\n'.join(md) + '\n')
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:80]}")
    return all(x['ok'] for x in Rg + L)


if __name__ == '__main__':
    ok = main(int(sys.argv[1]), [int(x) for x in sys.argv[2:]]); print('TOUT OK' if ok else 'ECHEC')
