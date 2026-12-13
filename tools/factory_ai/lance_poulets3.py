"""Dépose les jobs FLUX de l'extérieur poulets v2 : python3 lance_poulets3.py prio seed..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_poulets3 import PROMPT_EXT3 as PROMPT_EXT
import scenes_poulets3 as S2
T = os.path.join(ICI, 'travail', 'v2')
if __name__ == '__main__':
    s, m = S2.exterieur_poulets3(); g = s.rendu().convert('RGB'); os.makedirs(os.path.join(T, 'gab'), exist_ok=True)
    gp = os.path.join(T, 'gab', 'poulets_v3_ext.png'); g.save(gp); prio = int(sys.argv[1])
    for sd in sys.argv[2:]:
        depose(prio, f'poulets_v3_ext_{sd}', PROMPT_EXT, int(sd), g.width, g.height, os.path.join(T, 'out', f'poulets_v3_ext_{sd}.png'), [gp]); prio += 1
