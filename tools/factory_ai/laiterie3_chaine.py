#!/usr/bin/env python3
"""Chaîne de l'EXTÉRIEUR de la laiterie v3 : brut FLUX (travail/v2/out/laiterie_v3_ext_<seed>.png) -> détourage géométrique (pilote_final) + calage du sol + nettoyage -> POSE des vaches (sprites isolés, debout ou broutant),
des ouvriers (sprites d'action) et des véhicules (camion-citerne collé au mur de la laiterie, tracteur + remorque devant les silos) -> contrôles (verifier_laiterie3).
Sortie : travail/v4/cand/laiterie_v3_<seed>/ferme_bovins_ext_v3.png (+ _meta).     /root/imggen/venv/bin/python laiterie3_chaine.py [--brut chemin] seed [...]"""
import glob, json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, pilote_final as PF, scenes_pilote as SP, scenes_poulets2 as S2, verifier_poulets2 as V2
import ferme_poulets4 as FP4
import scenes_laiterie3 as S3, vaches_v3_lib as VL, interieur_compose as IC
T = FP.T; T4 = os.path.join(ICI, 'travail', 'v4'); NOM = 'ferme_bovins_ext_v3'; D = S3.D
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
VEH = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'vehicules')
VEHS = {'camion_citerne': os.path.join(VEH, 'camion_citerne.png'), 'tracteur': os.path.join(VEH, 'tracteur.png'), 'remorque_balles': os.path.join(VEH, 'remorque_balles.png')}
HUM_EXT = [('ouvrier_tablette', 21.6, 47.4), ('ouvrier_marche', 19.8, 43.0), ('ouvrier_marche', 36.6, 31.0)]       # chauffeur au camion, ouvrier au tracteur, ouvrier à l'aire d'attente
CHOIX_OBJ = {}                                                                                                     # rempli par choisir_sprites(): nom -> [fichiers sélectionnés]


def _scene():
    s, m = S3.exterieur_laiterie3(); mur = S3.MUR
    meta = dict(type=D['nom'], emprise=D['emprise'], face_l=list(mur), face_r=[round(c * 0.72) for c in mur], hauteur_max_m=D['stab']['faite'], zones={}, objets={}, ferme='laiterie_v3', vehicules=m['vehicules'],
                animaux=[], occulteurs=m['occulteurs'], _m=m)
    m['abreuvoirs'] = D['abreuvoirs']; m['rateliers'] = D['rateliers']
    return s, meta


SP.SCENES[NOM] = _scene


def renomme(occ):
    """Les fonctions de nettoyage de la chaîne poulets connaissent les noms 'batiment' / 'silo' : on y traduit les nôtres."""
    out = []
    for o in occ:
        o = dict(o); o['nom'] = 'batiment' if o['nom'] in ('stabulation', 'traite', 'laiterie', 'hangar') else ('silo' if o['nom'] == 'silo_couloir' else o['nom']); out.append(o)
    return out


def finaliser(sd, brut=None, sortie=None, graine_vaches=13, gen=None, n_pre=34, n_attente=0):
    sortie = sortie or os.path.join(T4, 'cand', f'laiterie_v3_{sd}'); os.makedirs(sortie, exist_ok=True); brut = brut or os.path.join(T, 'out', f'laiterie_v3_ext_{sd}.png')
    mes = {}; vaches = []; vehl = []; hums = []; gen = gen if gen is not None else IC.charge_generes(CHOIX_OBJ)
    def post(im, sc, meta):
        cam = sc.cam; m = meta['_m']; occ = renomme(m['occulteurs'])
        im = FP.corrige_sol(im, sc, mes)
        im, mes['px_hors_losange_retires'] = FP4.nettoie_hors_losange(im, sc, occ); im, mes['px_grillage_retires'] = FP4.retire_grillage_clair(im, sc, occ)
        im, mes['px_toit_repares'] = FP4.repare_toit(im, sc, occ, np.asarray(Image.open(brut).convert('RGB').resize((cam.W, cam.H))))
        im.save(os.path.join(sortie, NOM + '_sans_vivants.png'))
        W, H = im.size; mv = S2.masque_occulteurs(cam, m['occulteurs'], marge=8)
        pre = VL.placer(cam, m, D['E_vache'], n_pre, graine=graine_vaches, mv=mv, shape=(H, W), recul=1.6, dist_min=18); vaches.extend(pre)
        pm = dict(m); pm['parc'] = m['aire_attente']
        att = VL.placer(cam, pm, D['E_vache'], n_attente, graine=graine_vaches + 5, mv=mv, shape=(H, W), recul=0.9, centres_actifs=False, deja=pre, dist_min=15); vaches.extend(att)
        im = VL.poser(im, cam, vaches, D['E_vache'])
        vl = [dict(v) for v in meta['vehicules']]; im = FP.pose_vehicules(im, sc, vl, VEHS); vehl.extend(vl)
        im, hl = poser_humains(im, cam, gen); hums.extend(hl)
        return im
    fich, m = PF.finalise(NOM, sd, sortie=sortie, brut=brut, post=post, palette=False)
    mj = os.path.join(sortie, '_meta', NOM + '.json'); M = json.load(open(mj)); M.update(sol_couleur=mes, vaches=vaches, vehicules_poses=vehl, humains=hums, E_vache=D['E_vache'], graine_vaches=graine_vaches)
    json.dump(M, open(mj, 'w'), indent=1)
    return fich, M


def poser_humains(im, cam, gen, E=None):
    """Ouvriers (sprites d'action) : chauffeur au camion, ouvrier au tracteur, ouvrier à l'aire d'attente. Ombre au sol, ordre de profondeur."""
    from PIL import ImageDraw, ImageFilter
    E = E or D['E_ouvrier']; out = []; im = im.convert('RGBA'); sh = Image.new('L', im.size, 0); cl = Image.new('RGBA', im.size, (0, 0, 0, 0)); liste = []
    for (nom, u, v) in HUM_EXT:
        r = IC.sprite_humain(cam, E, nom, gen, flip=False)
        if not r: continue
        spr, anc = r; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, nom, u, v))
    for (_, spr, pos, x, y, nom, u, v) in liste: ImageDraw.Draw(sh).ellipse([x - spr.width * 0.35 + 2, y - 2, x + spr.width * 0.5 + 3, y + 3], fill=140)
    a = np.asarray(im).astype(float); sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.0))).astype(float) / 255; a[..., :3] *= (1 - 0.4 * (sm * (a[..., 3] > 200))[..., None]); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    for (_, spr, pos, x, y, nom, u, v) in sorted(liste):
        cl.alpha_composite(spr, pos); out.append(dict(nom=nom, u=u, v=v, bbox=[pos[0], pos[1], spr.width, spr.height]))
    im.alpha_composite(cl); return im, out


if __name__ == '__main__':
    args = sys.argv[1:]; brut = None
    if args and args[0] == '--brut': brut = args[1]; args = args[2:]
    for sd in args:
        fich, M = finaliser(int(sd), brut=brut); print('seed', sd, fich, 'vaches', len(M['vaches']), 'véhicules', [v['nom'] for v in M['vehicules_poses']], 'humains', len(M['humains']), flush=True)
