"""Dépose les jobs FLUX des objets : python3 lance_objets.py [nom:graine ...]"""
import os, sys, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_objets import PROMPTS
T = os.path.join(ICI, 'travail', 'v2')
def go(plan):
    os.makedirs(os.path.join(T, 'gab'), exist_ok=True)
    from scenes_objets import gabarit_objet, OBJETS
    prio = 10
    for nom, graines in plan:
        g = gabarit_objet(nom).rendu(avec_sol=False).convert('RGB'); gp = os.path.join(T, 'gab', nom + '.png'); g.save(gp)
        for sd in graines:
            depose(prio, f'obj_{nom}_{sd}', PROMPTS[nom], sd, g.width, g.height, os.path.join(T, 'out', f'{nom}_{sd}.png'), [gp]); prio += 1
if __name__ == '__main__':
    go([('camion_betail', [11, 12, 13]), ('tracteur', [11, 12, 13]), ('camion_citerne', [11, 12]), ('remorque_balles', [11])])
