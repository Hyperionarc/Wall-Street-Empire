#!/usr/bin/env python3
"""Chaîne de l'extérieur poulets v4 (poulailler élargi, route, camion à l'entrée, silo à grains + tracteur, mangeoires jaunes) : candidats FLUX (travail/v2/out/poulets_v4_ext_<seed>.png) -> détourage géométrique (pilote_final) + calage du sol + accès + porte de quai
-> contrôle de l'image brute (poules peintes par FLUX ?) -> POSE des poules (sprites) -> camion une cabine (sprite) -> contrôles. Sortie : travail/v2/cand/poulets_v4_<seed>/ferme_poulets_ext_v4.png
    /root/imggen/venv/bin/python ferme_poulets4.py [seed ...]"""
import glob, json, os, shutil, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, pilote_final as PF, scenes_pilote as SP, scenes_poulets2 as S2, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets2 as V2, verifier_poulets4 as V4
from dossiers_fermes import DOSSIERS
T = FP.T; NOM = 'ferme_poulets_ext_v4'; D = DOSSIERS['poulets_v4']


def _scene():
    s, m = S4.exterieur_poulets4(); mur = D['bat']['mur']
    meta = dict(type=D['nom'], emprise=D['emprise'], face_l=list(mur), face_r=[round(c * 0.72) for c in mur], hauteur_max_m=m['hauteur_max_m'], zones={}, objets={}, ferme='poulets_v4', vehicules=m['vehicules'],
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
    gros = S2.masque_occulteurs(cam, [o for o in m_occ if o['nom'] in ('silo', 'batiment', 'cuve')], marge=26)         # le silo et le bâtiment, eux, sont gris clair : à garder
    retire = ~dia & (a[..., 3] > 0) & (~garde | (clair & ~gros))
    a[retire, 3] = 0
    return Image.fromarray(a, 'RGBA'), int(retire.sum())


def repare_toit(im, sc, m_occ, brut_rgb):
    """Le détourage prend les tôles claires du toit (qui dépasse du gabarit de 15 à 20 px, hors du losange) pour du fond gris et y laisse des trous en pointillé. Dans l'enveloppe du bâtiment et du silo (+ 24 px), les pixels transparents dont la couleur brute n'est PAS le fond plat
    (écart > 9 du gris du fond, plus 1 px de marge) sont rendus à l'image brute et opaques."""
    a = np.asarray(im.convert('RGBA')).copy(); cam = sc.cam; raw = brut_rgb.astype(float)
    bord = np.concatenate([brut_rgb[:6].reshape(-1, 3), brut_rgb[-6:].reshape(-1, 3), brut_rgb[:, :6].reshape(-1, 3), brut_rgb[:, -6:].reshape(-1, 3)]); fondc = np.median(bord, axis=0)
    lm = raw.mean(axis=2); sd = np.sqrt(np.maximum(V2.ndi.uniform_filter(lm ** 2, 5) - V2.ndi.uniform_filter(lm, 5) ** 2, 0))
    plat = V2.ndi.binary_dilation(np.abs(raw - fondc).max(axis=2) <= 9, iterations=1)
    zone = S4.masque_occulteurs(cam, [o for o in m_occ if o['nom'] in ('silo', 'batiment')], marge=24)
    trous = zone & (a[..., 3] < 255) & ~plat
    trous = V2.ndi.binary_closing(trous, iterations=1) & zone & ~plat
    a[trous, :3] = brut_rgb[trous]; a[trous, 3] = 255
    m0 = a[..., 3] > 128; reste = V2.ndi.binary_closing(np.pad(m0, 6), iterations=4)[6:-6, 6:-6] & zone & ~m0      # points isolés qui restent sur l'arête du toit
    a[reste, :3] = brut_rgb[reste]; a[reste, 3] = 255; trous = trous | reste
    return Image.fromarray(a, 'RGBA'), int(trous.sum())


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
    os.makedirs(os.path.join(T, 'cand', f'poulets_v4_{sd}'), exist_ok=True)
    brut = os.path.join(T, 'out', f'poulets_v4_ext_{sd}.png'); sortie = os.path.join(T, 'cand', f'poulets_v4_{sd}'); mes = {}; poules = []; vehl = []
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}       # camion réparé (toit de benne et face avant pleins) ; tracteur d'origine
    def post(im, sc, meta):
        im = FP.corrige_sol(im, sc, mes)
        if meta.get('acces'): im = FP.forcer_acces(im, sc, meta, decalage_m=-14.0)      # texture de la route copiée de 14 m en arrière (la v2/v3 copiait vers l'avant : fond gris hors losange)
        if meta.get('porte_quai'): im = FP.peindre_porte_quai(im, sc.cam, meta['porte_quai'])
        a = np.asarray(im.convert('RGBA')); cam = sc.cam; m = meta['_m']
        pz = V2.poly_masque(cam, m['parc'], a.shape[:2]); ex = S2.masque_occulteurs(cam, m['occulteurs'], marge=3)
        pz6 = V2.ndi.binary_erosion(pz, iterations=6); ex8 = S2.masque_occulteurs(cam, m['occulteurs'], marge=8)
        rgb2, n_eff, n_rest = a[..., :3].copy(), 0, 0
        for _tour in range(3):
            rgb2, n1, n_rest = V2.nettoie_poules_brutes(rgb2, pz6, ex8, metal=True); n_eff += n1
            if n_rest == 0: break                       # animaux peints par FLUX : effacés (doublons des poules posées)
        mes.update(poules_brutes_effacees=n_eff, poules_brutes_restantes=n_rest)
        im = Image.fromarray(np.dstack([rgb2, a[..., 3]]), 'RGBA'); im, mes['px_hors_losange_retires'] = nettoie_hors_losange(im, sc, m['occulteurs']); im, mes['px_grillage_retires'] = retire_grillage_clair(im, sc, m['occulteurs']); im, mes['px_toit_repares'] = repare_toit(im, sc, m['occulteurs'], np.asarray(Image.open(brut).convert('RGB'))); im.save(os.path.join(sortie, NOM + '_sans_poules.png'))
        po = PL.placer(cam, m, D['E_poule'], D['n_ext'], graine=graine_poules, par_poste=7); poules.extend(po)
        im = PL.poser(im, cam, po, D['E_poule'])
        vl = [dict(v) for v in meta['vehicules']] + [dict(m['tracteur'])]; im = FP.pose_vehicules(im, sc, vl, vehs); vehl.extend(vl)
        return im
    fich, m = PF.finalise(NOM, sd, sortie=sortie, brut=brut, post=post, palette=False)
    mj = os.path.join(sortie, '_meta', NOM + '.json'); M = json.load(open(mj)); M.update(sol_couleur=mes, poules=poules, vehicules_poses=vehl, poules_dans_brut=mes.get('poules_dans_brut'), E_poule=D['E_poule'], graine_poules=graine_poules)
    json.dump(M, open(mj, 'w'), indent=1)
    Rg, L = V4.verifier(NOM, sortie, {'camion_betail': V4.PLEIN}, mes)
    ko = [x['code'] for x in Rg + L if not x['ok']]
    json.dump(dict(geom=Rg, contenu=L, ko=ko), open(os.path.join(sortie, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
    return fich, ko, Rg, L


if __name__ == '__main__':
    seeds = [int(x) for x in sys.argv[1:]] or sorted(int(os.path.basename(f)[:-4].split('_')[-1]) for f in glob.glob(os.path.join(T, 'out', 'poulets_v4_ext_*.png')))
    for sd in seeds:
        fich, ko, Rg, L = finaliser(sd); print('seed', sd, 'OK' if not ko else 'KO', ko, flush=True)
