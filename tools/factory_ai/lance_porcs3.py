"""Dépose les jobs FLUX du site porcin v3 : python3 lance_porcs3.py ext 201 202 ... | obj nom:seed ...   (le travailleur flux_file.py les exécute dans l'ordre)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import prompts_porcs3 as P
T3 = os.path.join(ICI, 'travail', 'v3')
if __name__ == '__main__':
    mode = sys.argv[1]; prio = int(os.environ.get('PRIO', '300'))
    if mode == 'ext':
        import scenes_porcs3 as S
        s, m = S.exterieur_porcs3(); g = s.rendu().convert('RGB'); os.makedirs(os.path.join(T3, 'gab'), exist_ok=True); gp = os.path.join(T3, 'gab', 'porcs_v3_ext.png'); g.save(gp)
        for sd in sys.argv[2:]:
            depose(prio, f'porcs_v3_ext_{sd}', P.PROMPT_EXT3, int(sd), g.width, g.height, os.path.join(T3, 'out', f'porcs_v3_ext_{sd}.png'), [gp]); prio += 1
    else:
        import scenes_objets_v3 as O
        for it in sys.argv[2:]:
            nom, sd = it.split(':'); gab = {'voiture_a': 'voiture', 'voiture_b': 'voiture', 'voiture_c': 'voiture', 'ouvrier_orange': 'ouvrier'}.get(nom, nom)
            g = O.gabarit_objet3(gab).rendu(avec_sol=False).convert('RGB'); gp = os.path.join(T3, 'gab', gab + '.png'); g.save(gp)
            depose(prio, f'porcs_v3_obj_{nom}_{sd}', P.PROMPTS_OBJ[nom], int(sd), g.width, g.height, os.path.join(T3, 'out', f'{nom}_{sd}.png'), [gp]); prio += 1
