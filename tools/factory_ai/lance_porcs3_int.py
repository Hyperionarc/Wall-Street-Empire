"""Dépose les jobs FLUX de l'INTERIEUR cochons v3 : PRIO=320 python3 lance_porcs3_int.py seed ..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import prompts_porcs3 as P, scenes_porcs3_int as SI
T3 = os.path.join(ICI, 'travail', 'v3')
if __name__ == '__main__':
    prio = int(os.environ.get('PRIO', '320')); s, m = SI.interieur_porcs3(); g = s.rendu().convert('RGB')
    gp = os.path.join(T3, 'gab', 'porcs_v3_int.png'); g.save(gp)
    for sd in sys.argv[1:]:
        depose(prio, f'porcs_v3_int_{sd}', P.PROMPT_INT3, int(sd), g.width, g.height, os.path.join(T3, 'out', f'porcs_v3_int_{sd}.png'), [gp]); prio += 1
