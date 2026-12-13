#!/usr/bin/env python3
"""Travailleur FLUX en file d'attente : un processus long (modèle chargé une fois) qui exécute les jobs déposés dans travail/v2/queue/*.json
dans l'ordre alphabétique (préfixe = priorité). Job : {"prompt","seed","w","h","images":[chemins],"out":chemin.png,"steps":4}.
Texte manquant en cache -> embeddings de TOUS les jobs en attente d'un coup (le transformeur est libéré le temps de l'encodeur : RAM 15 Go).
Arrêt propre : créer travail/v2/STOP.   Lancer : /root/imggen/venv/bin/python flux_file.py"""
import glob, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from PIL import Image
from moteur_diffusers import Producteur
Q = os.path.join(ICI, 'travail', 'v2', 'queue'); STOP = os.path.join(ICI, 'travail', 'v2', 'STOP')
LOG = os.path.join(ICI, 'travail', 'v2', 'temps.json')


def en_attente():
    return [f for f in sorted(glob.glob(os.path.join(Q, '*.json')))]


def main():
    cfg = json.load(open(os.path.join(ICI, 'config.json')))
    P = Producteur(cfg)
    temps = json.load(open(LOG)) if os.path.exists(LOG) else {}
    while not os.path.exists(STOP):
        fl = en_attente()
        if not fl:
            time.sleep(4); continue
        jobs = [json.load(open(f)) for f in fl]
        manq = [j['prompt'] for j in jobs if not os.path.exists(P._chemin_emb(j['prompt']))]
        if manq:
            P.decharge_modele(); P.embeddings([j['prompt'] for j in jobs])
        prets = [(f_, j_) for f_, j_ in zip(fl, jobs) if all(os.path.exists(x) for x in j_.get('images', []))]
        if not prets:
            time.sleep(8); continue
        f, j = prets[0]
        t0 = time.time()
        try:
            imgs = [Image.open(x) for x in j.get('images', [])] or None
            out = P.generer(j['prompt'], j['seed'], j['w'], j['h'], image=imgs, steps=j.get('steps'))
            os.makedirs(os.path.dirname(j['out']), exist_ok=True); out.save(j['out'])
            temps[os.path.basename(j['out'])] = dict(secondes=round(time.time() - t0), taille=[j['w'], j['h']], refs=len(imgs or []))
            json.dump(temps, open(LOG, 'w'), indent=1)
            print(f"OK {os.path.basename(j['out'])} {round(time.time() - t0)} s", flush=True)
        except Exception as e:
            print('ERREUR', f, repr(e), flush=True)
        try: os.replace(f, f + '.fait')
        except FileNotFoundError: pass
    print('FIN', flush=True)


if __name__ == '__main__':
    main()
