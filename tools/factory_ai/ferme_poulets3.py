#!/usr/bin/env python3
"""Chaîne de l'extérieur poulets v3 (quai surélevé, mangeoires et abreuvoirs ronds, aucun accessoire inutile) : candidats FLUX (travail/v2/out/poulets_v3_ext_<seed>.png) -> détourage géométrique (pilote_final) + calage du sol + accès + porte de quai
-> contrôle de l'image brute (poules peintes par FLUX ?) -> POSE des poules (sprites) -> camion une cabine (sprite) -> contrôles. Sortie : travail/v2/cand/poulets_v3_<seed>/ferme_poulets_ext_v3.png
    /root/imggen/venv/bin/python ferme_poulets3.py [seed ...]"""
import glob, json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, pilote_final as PF, scenes_pilote as SP, scenes_poulets2 as S2, scenes_poulets3 as S3, poules_lib as PL, verifier_poulets2 as V2, verifier_poulets3 as V3
from dossiers_fermes import DOSSIERS
T = FP.T; NOM = 'ferme_poulets_ext_v3'; D = DOSSIERS['poulets_v3']


def _scene():
    s, m = S3.exterieur_poulets3(); mur = D['bat']['mur']
    meta = dict(type=D['nom'], emprise=D['emprise'], face_l=list(mur), face_r=[round(c * 0.72) for c in mur], hauteur_max_m=m['hauteur_max_m'], zones={}, objets={}, ferme='poulets_v3', vehicules=m['vehicules'],
                acces=m.get('acces'), cour=m.get('cour'), animaux=[], porte_quai=m.get('porte_quai'), occulteurs=m.get('occulteurs'), _m=m)
    return s, meta


SP.SCENES[NOM] = _scene


def nettoie_hors_losange(im, sc, m_occ):
    """Hors du losange (au-dessus des arêtes hautes) ne restent que les volumes du gabarit (silo, clôture, bâtiment) : le fond gris entre les lisses de la clôture et l'herbe floue que FLUX peint au-delà du bord sont rendus transparents."""
    a = np.asarray(im.convert('RGBA')).copy(); cam = sc.cam
    dia = V2.ndi.binary_dilation(np.asarray(sc.masque_losange()) > 0, iterations=3)                          # le liseré antialiassé du losange est gardé tel quel
    vol = np.asarray(sc.masque_volumes()) > 40
    rgb = a[..., :3].astype(int); lum = rgb @ np.array([0.299, 0.587, 0.114]); sat = (rgb.max(axis=2) - rgb.min(axis=2)) / np.maximum(rgb.max(axis=2), 1)
    sombre = (lum < 135) & ~((rgb[..., 1] > rgb[..., 0] + 6) & (rgb[..., 1] > rgb[..., 2] + 12))           # lisses et poteaux de clôture : sombres, pas verts
    garde = V2.ndi.binary_dilation(vol, iterations=3) | (V2.ndi.binary_dilation(vol, iterations=9) & sombre)
    clair = (lum > 140) & (sat < 0.22)                                                                          # fond gris visible entre les lisses de la clôture
    gros = S2.masque_occulteurs(cam, [o for o in m_occ if o['nom'] in ('silo', 'batiment', 'cuve')], marge=6)         # le silo et le bâtiment, eux, sont gris clair : à garder
    retire = ~dia & (a[..., 3] > 0) & (~garde | (clair & ~gros))
    a[retire, 3] = 0
    return Image.fromarray(a, 'RGBA'), int(retire.sum())


def retire_grillage_clair(im, sc, m_occ):
    """Clôtures du fond (haut du parc) : FLUX les peint en grillage translucide dont le fond gris du gabarit est visible entre les lisses (bandes gris clair). Dans la bande de 9 m le long des bords u = 0 et v = 0 du parc,
    les pixels gris clair peu saturés (lisses et poteaux sont bruns) sont remplacés par l'herbe voisine."""
    a = np.asarray(im.convert('RGBA')).copy(); cam = sc.cam; H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    s_ = (yy - cam.oy) / cam.ky; d_ = (xx - cam.ox) / cam.kx; u = (s_ + d_) / 2; v = (s_ - d_) / 2
    rgb = a[..., :3].astype(int); lum = rgb @ np.array([0.299, 0.587, 0.114]); sat = (rgb.max(axis=2) - rgb.min(axis=2)) / np.maximum(rgb.max(axis=2), 1)
    gros = S2.masque_occulteurs(cam, [o for o in m_occ if o['nom'] in ('batiment', 'silo', 'cuve', 'balles', 'palettes')], marge=10)
    bande = ((u < 9) | (v < 9)) & (u > -3) & (v > -3) & (a[..., 3] > 0) & ~gros & (v < 33)
    m = V2.ndi.binary_dilation(bande & (lum > 160) & (sat < 0.14), iterations=1) & bande
    bon = ~V2.ndi.binary_dilation(m, iterations=2) & (a[..., 3] > 200)
    idx = V2.ndi.distance_transform_edt(~bon, return_indices=True)[1]
    for c in range(3): a[..., c] = np.where(m, a[idx[0], idx[1], c], a[..., c])
    return Image.fromarray(a, 'RGBA'), int(m.sum())


def finaliser(sd, graine_poules=13):
    os.makedirs(os.path.join(T, 'cand', f'poulets_v3_{sd}'), exist_ok=True)
    brut = os.path.join(T, 'out', f'poulets_v3_ext_{sd}.png'); sortie = os.path.join(T, 'cand', f'poulets_v3_{sd}'); mes = {}; poules = []; vehl = []
    vehs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    def post(im, sc, meta):
        im = FP.corrige_sol(im, sc, mes)
        if meta.get('acces'): im = FP.forcer_acces(im, sc, meta)
        if meta.get('porte_quai'): im = FP.peindre_porte_quai(im, sc.cam, meta['porte_quai'])
        a = np.asarray(im.convert('RGBA')); cam = sc.cam; m = meta['_m']
        pz = V2.poly_masque(cam, m['parc'], a.shape[:2]); ex = S2.masque_occulteurs(cam, m['occulteurs'], marge=3)
        pz6 = V2.ndi.binary_erosion(pz, iterations=6); ex8 = S2.masque_occulteurs(cam, m['occulteurs'], marge=8)
        rgb2, n_eff, n_rest = a[..., :3].copy(), 0, 0
        for _tour in range(3):
            rgb2, n1, n_rest = V2.nettoie_poules_brutes(rgb2, pz6, ex8, metal=True); n_eff += n1
            if n_rest == 0: break                       # animaux peints par FLUX : effacés (doublons des poules posées)
        mes.update(poules_brutes_effacees=n_eff, poules_brutes_restantes=n_rest)
        im = Image.fromarray(np.dstack([rgb2, a[..., 3]]), 'RGBA'); im, mes['px_hors_losange_retires'] = nettoie_hors_losange(im, sc, m['occulteurs']); im, mes['px_grillage_retires'] = retire_grillage_clair(im, sc, m['occulteurs']); im.save(os.path.join(sortie, NOM + '_sans_poules.png'))
        po = PL.placer(cam, m, D['E_poule'], D['n_ext'], graine=graine_poules, par_poste=7); poules.extend(po)
        im = PL.poser(im, cam, po, D['E_poule'])
        vl = [dict(v) for v in meta['vehicules']]; im = FP.pose_vehicules(im, sc, vl, vehs); vehl.extend(vl)
        return im
    fich, m = PF.finalise(NOM, sd, sortie=sortie, brut=brut, post=post, palette=False)
    mj = os.path.join(sortie, '_meta', NOM + '.json'); M = json.load(open(mj)); M.update(sol_couleur=mes, poules=poules, vehicules_poses=vehl, poules_dans_brut=mes.get('poules_dans_brut'), E_poule=D['E_poule'], graine_poules=graine_poules)
    json.dump(M, open(mj, 'w'), indent=1)
    Rg, L = V3.verifier(NOM, sortie, vehs, mes)
    ko = [x['code'] for x in Rg + L if not x['ok']]
    json.dump(dict(geom=Rg, contenu=L, ko=ko), open(os.path.join(sortie, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
    return fich, ko, Rg, L


if __name__ == '__main__':
    seeds = [int(x) for x in sys.argv[1:]] or sorted(int(os.path.basename(f)[:-4].split('_')[-1]) for f in glob.glob(os.path.join(T, 'out', 'poulets_v3_ext_*.png')))
    for sd in seeds:
        fich, ko, Rg, L = finaliser(sd); print('seed', sd, 'OK' if not ko else 'KO', ko, flush=True)
