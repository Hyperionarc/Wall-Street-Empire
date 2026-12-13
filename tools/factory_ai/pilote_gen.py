#!/usr/bin/env python3
"""Étape génération du pilote aligné : gabarit (scenes_pilote) -> FLUX.2 klein en mode édition/référence -> brut.
    /root/imggen/venv/bin/python pilote_gen.py fpig_6x6:42 fpig_6x6:143 usine_petite_f1:42 ...
Sortie : travail/pilote/<nom>_gabarit.png, <nom>_zones.json, <nom>_brut_<seed>.png, temps dans travail/pilote/temps.json."""
import json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from PIL import Image
import scenes_pilote as SP
from prompts_pilote import PROMPTS
T = os.path.join(ICI, 'travail', 'pilote'); os.makedirs(T, exist_ok=True)


def main(args):
    cfg = json.load(open(os.path.join(ICI, 'config.json')))
    jobs = [(a.split(':')[0], int(a.split(':')[1])) for a in args]
    from moteur_diffusers import Producteur
    P = Producteur(cfg)
    gab = {}
    for nom, _ in jobs:
        if nom in gab: continue
        s, meta = SP.SCENES[nom]()
        im = s.rendu(); im.convert('RGB').save(os.path.join(T, nom + '_gabarit.png'))
        gab[nom] = im.convert('RGB')
    P.embeddings([PROMPTS[n] for n, _ in jobs])
    temps = json.load(open(os.path.join(T, 'temps.json'))) if os.path.exists(os.path.join(T, 'temps.json')) else {}
    for nom, seed in jobs:
        t0 = time.time(); im = gab[nom]
        out = P.generer(PROMPTS[nom], seed, im.width, im.height, image=im)
        sec = round(time.time() - t0)
        out.save(os.path.join(T, f'{nom}_brut_{seed}.png'))
        temps[f'{nom}_{seed}'] = dict(secondes=sec, taille=list(im.size), pic_ram_mo=P.pic)
        json.dump(temps, open(os.path.join(T, 'temps.json'), 'w'), indent=1)
        print(f'OK {nom} seed {seed} : {sec} s', flush=True)
    print('FIN', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
