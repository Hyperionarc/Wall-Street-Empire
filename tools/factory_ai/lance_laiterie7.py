"""Dépose les jobs FLUX ext v7 / int v8. EXT=1 : python3 lance_laiterie7.py ext seed... ; python3 lance_laiterie7.py int CHEMIN_EXT.png seed..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import scenes_laiterie7 as S7
from prompts_laiterie7 import PROMPT_EXT7, PROMPT_INT8
T7 = os.path.join(ICI, 'travail', 'v7'); os.makedirs(os.path.join(T7, 'out'), exist_ok=True)
if __name__ == '__main__':
    mode = sys.argv[1]; prio = int(os.environ.get('PRIO', '360'))
    if mode == 'ext':
        s, m = S7.exterieur_laiterie7(); g = s.rendu().convert('RGB'); gp = os.path.join(T7, 'gab_laiterie7_ext.png'); g.save(gp)
        for sd in sys.argv[2:]: depose(prio, f'laiterie_v7_ext_{sd}', PROMPT_EXT7, int(sd), g.width, g.height, os.path.join(T7, 'out', f'laiterie_v7_ext_{sd}.png'), [gp]); prio += 1
    else:
        ext = sys.argv[2]; s, m = S7.interieur_laiterie7(); g = s.rendu().convert('RGB'); gp = os.path.join(T7, 'gab_laiterie7_int.png'); g.save(gp)
        for sd in sys.argv[3:]: depose(prio, f'laiterie_v8_int_{sd}', PROMPT_INT8, int(sd), g.width, g.height, os.path.join(T7, 'out', f'laiterie_v8_int_{sd}.png'), [gp, ext]); prio += 1
