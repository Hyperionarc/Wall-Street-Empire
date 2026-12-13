#!/usr/bin/env python3
"""Chaîne complète d'une ferme : candidats FLUX (travail/v2/out) -> finalisation géométrique (pilote_final) + calage du sol + pose des véhicules -> contrôles
(verifier_regles R1..R15 + verifier_fermes F*) -> choix des 2 meilleurs.    /root/imggen/venv/bin/python ferme_final.py cochons
Vues intérieures : pas de géométrie du jeu (fiche 16:10) ; contrôles F9/F9b/OCR, 2 candidats gardés."""
import glob, json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, pilote_final as PF, verifier_regles as VR, verifier_fermes as VF
from dossiers_fermes import DOSSIERS
T = FP.T; PIL_D = FP.PIL_D


def choisir_vehicules(cle, seeds_par_nom=None):
    """Détoure chaque candidat de véhicule, applique F2/F3 (une cabine, pas de texte), garde le premier conforme ; renvoie {nom: chemin}."""
    out = {}; rap = {}
    for (nom, *_r) in DOSSIERS[cle]['vehicules']:
        if nom in out: continue
        cands = sorted(glob.glob(os.path.join(T, 'out', nom + '_*.png')))
        for f in cands:
            sd = int(os.path.basename(f)[len(nom) + 1:-4]); d = os.path.join(T, 'veh', f'{nom}_{sd}.png')
            r = FP.finalise_objet(nom, sd, brut=f, sortie=d)
            if r is None: continue
            R = VF.Rapport(); VF.f_vehicule(R, nom, d)
            rap.setdefault(nom, []).append(dict(seed=sd, tests=R.L, ok=all(x['ok'] for x in R.L)))
            if all(x['ok'] for x in R.L) and nom not in out: out[nom] = d
    return out, rap


def finaliser_ext(cle, vehs):
    nom = f'ferme_{cle}_ext'; D = DOSSIERS[cle]; res = []
    for f in sorted(glob.glob(os.path.join(T, 'out', f'{cle}_ext_vide_*.png' if cle == 'cochons' else f'{cle}_ext_*.png'))):
        sd = int(f[:-4].split('_')[-1]); sortie = os.path.join(T, 'cand', f'{cle}_ext_{sd}'); mes = {}
        def post(im, sc, meta):
            im = FP.corrige_sol(im, sc, mes)
            if meta.get('acces'): im = FP.forcer_acces(im, sc, meta)
            if meta.get('porte_quai'): im = FP.peindre_porte_quai(im, sc.cam, meta['porte_quai'])
            if cle == 'cochons':
                import porcs_lib as PL
                im = PL.poser(im, sc.cam, meta['animaux'], D['E_porc_ext'], occ=meta.get('occulteurs'))          # porcs = sprites du héros, uniquement dans les courettes
            vl = [dict(v) for v in meta['vehicules']]
            im = FP.pose_vehicules(im, sc, vl, vehs); meta['vehicules_poses'] = vl
            return im
        fich, m = PF.finalise(nom, sd, sortie=sortie, brut=f, post=post, palette=False)
        mj = os.path.join(sortie, '_meta', nom + '.json'); M = json.load(open(mj)); M['sol_couleur'] = mes; json.dump(M, open(mj, 'w'), indent=1)
        _, Rg = VR.regles(fich); Rc = VF.verifier_ferme(cle, nom, None, vehs, d=sortie)
        # les vues intérieures ne sont pas encore là : F9 sera recalculé à la sélection
        ok = all(x['ok'] for x in Rg) and all(x['ok'] for x in Rc); n_ko = sum(not x['ok'] for x in Rg + Rc)
        res.append(dict(seed=sd, fichier=fich, geom=Rg, contenu=Rc, ok=ok, n_ko=n_ko, ko=[x['code'] for x in Rg + Rc if not x['ok']]))
    res.sort(key=lambda r: (r['n_ko'], r['seed']))
    return res


def finaliser_int(cle):
    res = []
    for f in sorted(glob.glob(os.path.join(T, 'out', f'{cle}_int_*.png'))):
        sd = int(f[:-4].split('_')[-1]); im = Image.open(f).convert('RGB')
        d = os.path.join(T, 'cand', f'{cle}_int_{sd}'); os.makedirs(d, exist_ok=True)
        im = im.resize((1280, 800), Image.LANCZOS)
        import scenes_fermes as SF
        sc_i, _ = SF.interieur(cle); ima = FP.detoure_interieur(im, sc_i)          # fond transparent, sans ombre portée de la scène
        ima.save(os.path.join(d, f'ferme_{cle}_int.png'), compress_level=3)
        txt = [t for t in VF.ocr(im) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
        res.append(dict(seed=sd, fichier=os.path.join(d, f'ferme_{cle}_int.png'), texte=txt, ok=not txt))
    return res


if __name__ == '__main__':
    cle = sys.argv[1]
    vehs, rv = choisir_vehicules(cle)
    print('véhicules choisis :', {k: os.path.basename(v) for k, v in vehs.items()})
    ext = finaliser_ext(cle, vehs)
    for r in ext: print('ext seed', r['seed'], 'OK' if r['ok'] else 'KO', r['ko'])
    it = finaliser_int(cle)
    for r in it: print('int seed', r['seed'], 'OK' if r['ok'] else 'KO', r['texte'])
    json.dump(dict(vehicules=rv, ext=[{k: v for k, v in r.items() if k not in ('geom', 'contenu')} for r in ext], int=it), open(os.path.join(T, f'bilan_{cle}.json'), 'w'), indent=1, ensure_ascii=False)
