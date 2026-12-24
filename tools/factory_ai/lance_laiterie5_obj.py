"""Dépose les jobs FLUX des ouvriers en action v5/v6 : PRIO=360 python3 lance_laiterie5_obj.py nom:seed ... (sorties travail/v5/out/<nom>_<seed>.png)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import prompts_laiterie3 as P, scenes_objets_laiterie5 as O
T = os.path.join(ICI, 'travail', 'v5')
if __name__ == '__main__':
    prio = int(os.environ.get('PRIO', '360')); os.makedirs(os.path.join(T, 'gab_obj'), exist_ok=True); os.makedirs(os.path.join(T, 'out'), exist_ok=True)
    for it in sys.argv[1:]:
        nom, sd = it.split(':'); g = O.gabarit_objet(nom).rendu(avec_sol=False).convert('RGB'); gp = os.path.join(T, 'gab_obj', nom + '.png'); g.save(gp)
        depose(prio, f'laiterie_v5_obj_{nom}_{sd}', P.PROMPTS_OBJ[nom], int(sd), g.width, g.height, os.path.join(T, 'out', f'{nom}_{sd}.png'), [gp]); prio += 1
