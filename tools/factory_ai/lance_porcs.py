"""Jobs FLUX des porcs : héros (1024x768) en 3 graines ; variantes (référence = héros choisi) ; feuilles d'animation 3x2 (référence = héros choisi). python3 lance_porcs.py"""
import os, sys, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
from prompts_objets import PROMPTS
import scenes_objets as SO
T = os.path.join(ICI, 'travail', 'v2'); os.makedirs(os.path.join(T, 'gab'), exist_ok=True); CH = os.path.join(T, 'choisi', 'porc_adulte.png')
SHEETS = {
 'marche_u': [('walk', i / 6, 0.0) for i in range(6)],
 'marche_v': [('walk', i / 6, math.pi) for i in range(6)],
 'poses_u': [('stand', 0, 0.0), ('eat', 0, 0.0), ('lie', 0, 0.0), ('sleep', 0, 0.0), ('stand', 0, 0.63), ('walk', 0.25, 0.0)],
 'poses_v': [('stand', 0, math.pi), ('eat', 0, math.pi), ('lie', 0, math.pi), ('sleep', 0, math.pi), ('stand', 0, math.pi + 0.63), ('walk', 0.25, math.pi)],
 'demitour': [('stand', 0, a) for a in (0.0, 0.63, 1.26, 1.89, 2.51, 3.14)],
}
def go():
    g = SO.porc_hero('adulte').rendu(avec_sol=False).convert('RGB'); gp = os.path.join(T, 'gab', 'porc_adulte.png'); g.save(gp)
    for sd in (11, 12, 13): depose(70 + sd - 11, f'porc_adulte_{sd}', PROMPTS['porc_adulte'], sd, g.width, g.height, os.path.join(T, 'out', f'porc_adulte_{sd}.png'), [gp])
    for i, (nom, cell) in enumerate(SHEETS.items()):
        im = SO.planche_porcs(cell); gp = os.path.join(T, 'gab', f'porc_feuille_{nom}.png'); im.save(gp)
        depose(80 + i, f'porc_feuille_{nom}', PROMPTS['porc_feuille'], 31, im.width, im.height, os.path.join(T, 'out', f'porc_feuille_{nom}.png'), [gp, CH])
    for i, v in enumerate(('truie', 'porcelet', 'duroc', 'pietrain')):
        g = SO.porc_hero(v, 768, 576).rendu(avec_sol=False).convert('RGB'); gp = os.path.join(T, 'gab', f'porc_{v}.png'); g.save(gp)
        depose(90 + i, f'porc_{v}', PROMPTS[f'porc_{v}'], 21, g.width, g.height, os.path.join(T, 'out', f'porc_{v}.png'), [gp, CH])
if __name__ == '__main__': go()
