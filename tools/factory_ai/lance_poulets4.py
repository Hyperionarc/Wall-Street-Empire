"""Dépose les jobs FLUX de l'extérieur poulets v4 : python3 lance_poulets4.py prio seed..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_poulets4 import PROMPT_EXT4 as PROMPT_EXT
import scenes_poulets4 as S2
T = os.path.join(ICI, 'travail', 'v2')
if __name__ == '__main__':
    s, m = S2.exterieur_poulets4(); g = s.rendu().convert('RGB'); os.makedirs(os.path.join(T, 'gab'), exist_ok=True)
    gp = os.path.join(T, 'gab', 'poulets_v4_ext.png'); g.save(gp); prio = int(sys.argv[1])
    for sd in sys.argv[2:]:
        depose(prio, f'poulets_v4_ext_{sd}', PROMPT_EXT, int(sd), g.width, g.height, os.path.join(T, 'out', f'poulets_v4_ext_{sd}.png'), [gp]); prio += 1
