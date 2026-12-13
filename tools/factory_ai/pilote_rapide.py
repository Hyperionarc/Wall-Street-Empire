#!/usr/bin/env python3
"""Pilote aligné RAPIDE : candidats à échelle réduite, filtrage automatique par les contrôles mesurables, rendu pleine qualité du SEUL gagnant.

    /root/imggen/venv/bin/python pilote_rapide.py usine_petite_f1 [--seeds 42,143,244,345] [--echelle 0.5] [--max-final 2] [--sortie DOSSIER] [--suffixe _x]

Pourquoi : un rendu de référence 1024 coûte 100 à 220 s, un rendu à l'échelle 0,5 coûte environ le quart ; les contrôles (finalise + verifier_regles : IoU
de silhouette, flanc, losange, centrage...) sont des mesures géométriques qui se font aussi sur l'aperçu agrandi. Seuls les aperçus CONFORMES méritent un
rendu final. Le rendu final est un rendu ordinaire pleine taille de la même seed (même chaîne, même qualité que pilote_gen.py) ; il repasse les contrôles
complets, et s'il est rejeté on passe à l'aperçu conforme suivant. Un sprite n'est donc livré que s'il a passé les contrôles en pleine taille.

Limite assumée (mesurée dans VITESSE.md) : à seed égale, l'aperçu et le rendu final ne sont pas la même image (le bruit initial dépend de la taille) ; le filtrage
écarte les mauvaises compositions mais ne garantit pas que le final de la seed gagnante sera conforme (d'où `--max-final`).
Reprise : les aperçus et rendus déjà présents dans travail/pilote/ sont réutilisés."""
import argparse, json, os, shutil, sys, tempfile, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import moteur_diffusers as MD
if __name__ == '__main__':
    MD.relance_jemalloc()
from PIL import Image
import pilote_final as PF
import verifier_regles as V
import scenes_pilote as SP
from prompts_pilote import PROMPTS

T = PF.T


def seeds_par_defaut(n=4):
    return [42 + 101 * k for k in range(n)]


def mesure_apercu(nom, sd, chemin_apercu):
    """Finalise l'aperçu agrandi dans un dossier temporaire (détourage géométrique, pas de réseau) et applique TOUTES les règles. Renvoie un dict de mesures."""
    tmp = tempfile.mkdtemp(dir=T)
    try:
        f, m = PF.finalise(nom, sd, sortie=tmp, brut=chemin_apercu)
        _, R = V.regles(f)
    finally:
        pass
    iou = next((x['mesure'] for x in R if x['code'] == 'R10'), 0)
    res = dict(seed=sd, conforme=all(x['ok'] for x in R), echecs=[x['code'] for x in R if not x['ok']], iou=iou,
               flanc_brut=m['flanc_brut_px'] / max(1, m['fg_brut_px']))
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def main(nom, seeds, echelle=0.5, max_final=2, sortie=PF.SORTIE, suffixe='', cfg=None):
    cfg = cfg or json.load(open(os.path.join(ICI, 'config.json')))
    t_tot = time.time(); chrono = {}
    sc, meta = SP.SCENES[nom]()
    gab = sc.rendu().convert('RGB'); gab.save(os.path.join(T, nom + '_gabarit.png'))
    wc, hc = (max(128, round(gab.width * echelle / 16) * 16), max(128, round(gab.height * echelle / 16) * 16))
    gab_c = gab.resize((wc, hc), Image.LANCZOS)
    P = MD.Producteur(cfg)
    P.embeddings([PROMPTS[nom]])
    ap = {}
    # 1) aperçus à échelle réduite + mesure géométrique
    t0 = time.time()
    for sd in seeds:
        fa = os.path.join(T, f'{nom}_apercu{wc}_{sd}.png')
        if not os.path.exists(fa):
            t1 = time.time(); P.generer(PROMPTS[nom], sd, wc, hc, image=gab_c).save(fa); print(f'   aperçu {wc}x{hc} seed {sd} : {time.time() - t1:.0f} s', flush=True)
        up = os.path.join(T, f'{nom}_apercu{wc}_{sd}_x.png')
        Image.open(fa).convert('RGB').resize(gab.size, Image.LANCZOS).save(up)
        ap[sd] = mesure_apercu(nom, sd, up)
        print(f'   aperçu seed {sd} : ' + ('CONFORME' if ap[sd]['conforme'] else 'REJETÉ ' + ','.join(ap[sd]['echecs'])) + f' IoU {ap[sd]["iou"]} flanc brut {100 * ap[sd]["flanc_brut"]:.2f} %', flush=True)
    chrono['apercus_s'] = round(time.time() - t0)
    bons = sorted([r for r in ap.values() if r['conforme']], key=lambda r: (-r['iou'], r['flanc_brut']))
    print(f'{len(bons)} aperçu(s) conforme(s) sur {len(seeds)}', flush=True)
    # 2) rendu final pleine taille du (ou des) meilleur(s) aperçu(s), jusqu'à un final conforme
    livre = None; finals = []
    t0 = time.time()
    for r in bons[:max_final]:
        sd = r['seed']; fb = os.path.join(T, f'{nom}_brut_{sd}.png')
        if not os.path.exists(fb):
            t1 = time.time(); P.generer(PROMPTS[nom], sd, gab.width, gab.height, image=gab).save(fb); print(f'   rendu final seed {sd} : {time.time() - t1:.0f} s', flush=True)
        m = mesure_apercu(nom, sd, fb)
        finals.append(m)
        print(f'   final seed {sd} : ' + ('CONFORME' if m['conforme'] else 'REJETÉ ' + ','.join(m['echecs'])) + f' IoU {m["iou"]}', flush=True)
        if m['conforme']:
            livre = sd; break
    chrono['finals_s'] = round(time.time() - t0)
    if livre is not None:
        PF.finalise(nom, livre, sortie=sortie, suffixe=suffixe)
    chrono['total_s'] = round(time.time() - t_tot)
    bilan = dict(scene=nom, echelle=echelle, taille_apercu=[wc, hc], apercus=list(ap.values()), finals=finals, livre=livre, chrono=chrono)
    json.dump(bilan, open(os.path.join(T, f'{nom}_rapide.json'), 'w'), indent=1)
    print('LIVRÉ seed', livre, chrono, flush=True)
    return livre


if __name__ == '__main__':
    ap_ = argparse.ArgumentParser()
    ap_.add_argument('scene'); ap_.add_argument('--seeds', default=''); ap_.add_argument('--echelle', type=float, default=0.5)
    ap_.add_argument('--max-final', type=int, default=2); ap_.add_argument('--sortie', default=PF.SORTIE); ap_.add_argument('--suffixe', default='')
    a = ap_.parse_args()
    main(a.scene, [int(x) for x in a.seeds.split(',')] if a.seeds else seeds_par_defaut(), a.echelle, a.max_final, a.sortie, a.suffixe)
