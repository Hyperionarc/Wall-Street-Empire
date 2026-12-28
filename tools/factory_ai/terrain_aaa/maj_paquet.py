#!/usr/bin/env python3
"""Régénère le paquet de rendu autonome ../terrain_aaa_paquet/ (pour un Mac ou toute machine avec Blender) : sources dans src/, manifeste.json, pilote et lanceur.
Usage : python3 tools/factory_ai/terrain_aaa/maj_paquet.py"""
import os, sys, json, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(os.path.dirname(ICI), 'terrain_aaa_paquet'); sys.path.insert(0, ICI)
import catalogue
os.makedirs(os.path.join(DST, 'src'), exist_ok=True)
for f in ('champs.py', 'routes.py', 'sols.py', 'herbe.py', 'lieux.py', 'rendu.py', 'catalogue.py'): shutil.copy(os.path.join(ICI, f), os.path.join(DST, 'src', f))
shutil.copy(os.path.join(os.path.dirname(ICI), 'blender_iso_gabarit.py'), os.path.join(DST, 'src', 'blender_iso_gabarit.py'))
shutil.copy(os.path.join(ICI, 'rendre.py'), os.path.join(DST, 'rendre.py'))
rend = [dict(id=i, famille=fa, variante=v, sortie=i + '.png') for (i, fa, v, _) in catalogue.liste()]
json.dump(dict(ppc=1584, samples=256, note='ppc = largeur de la tuile en px (396 = x1 du jeu, 792 = x2, 1584 = x4) ; le jeu cale le losange sur la case', rendus=rend), open(os.path.join(DST, 'manifeste.json'), 'w'), indent=1, ensure_ascii=False)
print(len(rend), 'tuiles ->', DST)
