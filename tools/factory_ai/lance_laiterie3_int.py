"""Dépose les jobs FLUX de l'INTÉRIEUR laiterie v3 (2 références : gabarit intérieur + extérieur retenu) : PRIO=360 python3 lance_laiterie3_int.py CHEMIN_EXT.png seed ..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_laiterie3 import PROMPT_INT3, PROMPT_INT3B
PR = PROMPT_INT3B if os.environ.get('PROMPT') == 'B' else PROMPT_INT3
import scenes_laiterie3_int as SI
T4 = os.path.join(ICI, 'travail', 'v4')
if __name__ == '__main__':
    ext = sys.argv[1]; prio = int(os.environ.get('PRIO', '360')); s, m = SI.interieur_laiterie3(); g = s.rendu().convert('RGB')
    os.makedirs(os.path.join(T4, 'out'), exist_ok=True); gp = os.path.join(T4, 'gab_laiterie3_int.png'); g.save(gp)
    for sd in sys.argv[2:]:
        depose(prio, f'laiterie_v3_int_{sd}', PR, int(sd), g.width, g.height, os.path.join(T4, 'out', f'laiterie_v3_int_{sd}.png'), [gp, ext]); prio += 1
