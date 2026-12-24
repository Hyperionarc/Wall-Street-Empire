"""Dépose les jobs FLUX ext v8 / int v9 (plan dans l'axe).  python3 lance_laiterie_axe.py ext seed... ; python3 lance_laiterie_axe.py int CHEMIN_EXT.png seed..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import scenes_laiterie_axe as SA
from prompts_laiterie_axe import PROMPT_EXT_AXE, PROMPT_INT_AXE
T8 = os.path.join(ICI, 'travail', 'v8'); os.makedirs(os.path.join(T8, 'out'), exist_ok=True)
if __name__ == '__main__':
    mode = sys.argv[1]; prio = int(os.environ.get('PRIO', '360'))
    if mode == 'ext':
        s, m = SA.exterieur_laiterie7(); g = s.rendu().convert('RGB'); gp = os.path.join(T8, 'gab_axe_ext.png'); g.save(gp)
        for sd in sys.argv[2:]: depose(prio, f'laiterie_v8_ext_{sd}', PROMPT_EXT_AXE, int(sd), g.width, g.height, os.path.join(T8, 'out', f'laiterie_v8_ext_{sd}.png'), [gp]); prio += 1
    else:
        ext = sys.argv[2]; s, m = SA.interieur_laiterie7(); g = s.rendu().convert('RGB'); gp = os.path.join(T8, 'gab_axe_int.png'); g.save(gp)
        for sd in sys.argv[3:]: depose(prio, f'laiterie_v9_int_{sd}', PROMPT_INT_AXE, int(sd), g.width, g.height, os.path.join(T8, 'out', f'laiterie_v9_int_{sd}.png'), [gp, ext]); prio += 1
