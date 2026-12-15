"""Dépose les jobs FLUX de l'extérieur laiterie v3 dans la file partagée : python3 lance_laiterie3.py prio seed..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
import prompts_laiterie3 as PP
PROMPT_EXT3 = getattr(PP, os.environ.get('PROMPT', 'PROMPT_EXT3'))
import scenes_laiterie3 as S3
T = os.path.join(ICI, 'travail', 'v2')
if __name__ == '__main__':
    s, m = S3.exterieur_laiterie3(); g = s.rendu().convert('RGB'); os.makedirs(os.path.join(T, 'gab'), exist_ok=True)
    gp = os.path.join(T, 'gab', 'laiterie_v3_ext.png'); g.save(gp); prio = int(sys.argv[1])
    for sd in sys.argv[2:]:
        depose(prio, f'laiterie_v3_ext_{sd}', PROMPT_EXT3, int(sd), g.width, g.height, os.path.join(T, 'out', f'laiterie_v3_ext_{sd}.png'), [gp]); prio += 1
