#!/usr/bin/env python3
"""Livraison de l'intérieur poulets v3 : rendu final (2 passes : retire les poules cachées derrière un volume), copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_int_v3.png (+ _meta), contrôles I1-I25 (témoin v2), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets_int3_livrer.py"""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as SI, verifier_poulets_int3 as VI
NOM = 'ferme_poulets_int_v3'; PIL_D = FP.PIL_D


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_int3'); sc = SI.rendre(); SI.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = SI.rendre(ignore=cachees); SI.finaliser(sc, out)
    os.makedirs(os.path.join(PIL_D, '_meta'), exist_ok=True); shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    shutil.copy(os.path.join(out, '_meta', NOM + '_sans_grain.png'), os.path.join(PIL_D, '_meta', NOM + '_sans_grain.png'))
    m2 = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_int_v2.json'))); m2['modules'] = [dict(nom=f'{n}{k + 1}', u0=u0, u1=u1, vb=vb) for n, vb in (('A', 1.0), ('B', 5.2)) for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)])]
    tmp = os.path.join(out, '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    L = VI.verifier(PIL_D, NOM, temoin=(os.path.join(PIL_D, 'ferme_poulets_int_v2.png'), tmp)); os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True)
    json.dump(dict(controles=L, poules_retirees=len(cachees)), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v3.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, intérieur v3 : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2560 x 1600, rendu procédural + sprites isolés + grain de matière, sans FLUX). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée.', '',
          '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_int_v3.md'), 'w').write('\n'.join(md) + '\n')
    for x in L:
        if not x['ok']: print('NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
