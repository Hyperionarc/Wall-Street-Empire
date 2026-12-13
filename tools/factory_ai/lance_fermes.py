"""Prépare les gabarits et dépose les jobs FLUX des fermes. python3 lance_fermes.py cochons [ext|int] seeds..."""
import os, sys, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_fermes import PROMPTS
import scenes_fermes as SF
T = os.path.join(ICI, 'travail', 'v2')
def go(cle, vue, graines, prio):
    os.makedirs(os.path.join(T, 'gab'), exist_ok=True)
    s, m = (SF.exterieur(cle, sans_porcs=(vue == 'ext_vide')) if vue.startswith('ext') else SF.interieur(cle)); g = s.rendu().convert('RGB')
    gp = os.path.join(T, 'gab', f'{cle}_{vue}.png'); g.save(gp)
    refs = [gp] if vue == 'ext' else [gp, os.path.join(T, 'choisi', f'{cle}_ext.png')]
    for sd in graines:
        depose(prio, f'{cle}_{vue}_{sd}', PROMPTS[f'{cle}_{vue}'], sd, g.width, g.height, os.path.join(T, 'out', f'{cle}_{vue}_{sd}.png'), refs); prio += 1
if __name__ == '__main__':
    go(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[4:]], int(sys.argv[3]))
