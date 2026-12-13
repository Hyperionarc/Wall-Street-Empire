"""Dépose un job dans la file FLUX : python3 file_job.py prio nom prompt_fichier seed w h sortie [images...]"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
def depose(prio, nom, prompt, seed, w, h, out, images=()):
    q = os.path.join(ICI, 'travail', 'v2', 'queue'); os.makedirs(q, exist_ok=True)
    json.dump(dict(prompt=prompt, seed=seed, w=w, h=h, out=out, images=list(images)), open(os.path.join(q, f'{prio:03d}_{nom}.json'), 'w'))
