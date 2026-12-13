#!/usr/bin/env python3
"""Choix automatique du meilleur candidat : chaque seed est finalisé dans un dossier temporaire et passé à verifier_regles ; on ne garde que les CONFORMES,
le gagnant = IoU le plus haut puis flanc brut le plus bas. Seul le gagnant est écrit dans assets/phase2_hd_cloud/pilote/ (un rejeté n'est jamais livré).
    /root/imggen/venv/bin/python pilote_choisir.py usine_petite_f1 42 143"""
import json, os, shutil, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import pilote_final as PF
import verifier_regles as V


def main(nom, seeds, suffixe=''):
    res = []
    for sd in seeds:
        if not os.path.exists(os.path.join(PF.T, f'{nom}_brut_{sd}.png')): continue
        tmp = tempfile.mkdtemp(dir=PF.T)
        f, m = PF.finalise(nom, sd, sortie=tmp)
        _, R = V.regles(f)
        iou = next((x['mesure'] for x in R if x['code'] == 'R10'), 0); fl = m['flanc_brut_px'] / max(1, m['fg_brut_px'])
        res.append(dict(seed=sd, conforme=all(x['ok'] for x in R), echecs=[x['code'] for x in R if not x['ok']], iou=iou, flanc_brut=fl, tmp=tmp))
        print(nom, sd, 'CONFORME' if res[-1]['conforme'] else 'REJETÉ ' + ','.join(res[-1]['echecs']), 'IoU', iou, 'flanc brut %.2f %%' % (100 * fl))
    bons = sorted([r for r in res if r['conforme']], key=lambda r: (-r['iou'], r['flanc_brut']))
    if not bons:
        print('AUCUN candidat conforme : rien n\'est livré'); return None
    w = bons[0]; print('retenu : seed', w['seed'])
    PF.finalise(nom, w['seed'], suffixe=suffixe)
    for r in res: shutil.rmtree(r['tmp'], ignore_errors=True)
    return w['seed']


if __name__ == '__main__':
    main(sys.argv[1], [int(x) for x in sys.argv[2:]])
