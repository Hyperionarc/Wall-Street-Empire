#!/usr/bin/env python3
"""Chaîne INTÉRIEUR v5 = v4 + correctifs de l'audit indépendant n°2 (N1 rangées face à face lisibles, N3 carrousel propre, indicateurs de remplissage des cuves).
Même brut FLUX que v3/v4 ; le décor vide est retouché (barres bleues FLUX effacées, 2 panneaux gris au sol effacés, 3 jauges de niveau dessinées) puis les vivants sont recomposés depuis des sprites isolés.
  GI=11 /root/imggen/venv/bin/python laiterie5_int.py [--brut chemin] 704"""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import cv2
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie3_int as SI, interieur_compose as IC, laiterie3_int as L3, vaches_v3_lib as VL, fermes_post as FP
SI.V4 = True; IC.BROUTE_FOND = False; IC.TH_PROFIL = 0.8; L3.NOM = 'ferme_bovins_int_v5'
PANNEAUX = [[(532, 403), (568, 418), (568, 446), (532, 430)], [(437, 458), (470, 466), (470, 493), (432, 478), (432, 462)]]        # 2 cloisons grises sans fonction posées au sol
ZONE_CARR = (265, 285, 640, 535)
FLUX_CARR = os.environ.get('FLUX_CARR', os.path.join(ICI, 'travail', 'v5', 'carr_501.png'))


def inpaint(rgb, mask, rayon=6):
    return cv2.inpaint(np.ascontiguousarray(rgb), mask.astype('uint8') * 255, rayon, cv2.INPAINT_TELEA)


CARR_C = (34, 40, 0.5)


BOITE_FLUX = (260, 285, 580, 485)


def efface_barres_bleues(vide, cam, flux=None):
    """Les ~16 bras bleus peints par FLUX sur le carrousel ne sont rattachés à rien. Le carrousel (plateforme, rambardes, moyeu) est repris d'une ÉDITION FLUX du même recadrage (« supprime tout le bleu ») :
    on ne recolle que l'intérieur de l'enveloppe du carrousel (fondu 3 px), le reste du décor reste celui de la v4. Les griffes bleues sont ensuite dessinées sous les pis des vaches de dos."""
    a = np.asarray(vide).copy(); H, W = a.shape[:2]
    if flux is not None:
        f = Image.open(flux).convert('RGB').resize((BOITE_FLUX[2] - BOITE_FLUX[0], BOITE_FLUX[3] - BOITE_FLUX[1]), Image.LANCZOS)
        pts = []
        for t in np.linspace(0, 2 * math.pi, 120, endpoint=False):
            for zz in (0.0, 0.6, 1.4): pts.append(cam.p(CARR_C[0] + 5.5 * math.cos(t), CARR_C[1] + 5.5 * math.sin(t), zz))
        hull = cv2.convexHull(np.array(pts, dtype=np.float32)).astype(np.int32)
        mk = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mk, hull, 255); mkf = ndi.gaussian_filter(ndi.binary_erosion(mk > 0, iterations=3).astype(float), 2.0)[..., None]
        full = a[..., :3].astype(float).copy(); x0, y0, x1, y1 = BOITE_FLUX; full[y0:y1, x0:x1] = np.asarray(f).astype(float)
        bx = np.zeros((H, W, 1)); bx[y0:y1, x0:x1] = 1; mkf = mkf * bx
        a[..., :3] = np.clip(a[..., :3] * (1 - mkf) + full * mkf, 0, 255).astype('uint8')
    hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV).astype(int); h, sat = hsv[..., 0] * 2, hsv[..., 1]
    x0, y0, x1, y1 = ZONE_CARR; z = np.zeros((H, W), bool); z[y0:y1, x0:x1] = True
    m0 = (h > 190) & (h < 255) & (sat > 70) & (a[..., 3] > 0) & z; m = ndi.binary_dilation(m0, iterations=2) & z
    if m.any(): a[..., :3] = np.where(m[..., None], cv2.inpaint(np.ascontiguousarray(a[..., :3]), m.astype('uint8') * 255, 3, cv2.INPAINT_TELEA), a[..., :3])
    return Image.fromarray(a, 'RGBA'), int(m0.sum())


def efface_panneaux(vide):
    """Sol : remplissage par les pixels clairs du pourtour (les pixels sombres voisins — ombre, auge, carrousel — sont déclarés inconnus donc ignorés) + grain."""
    a = np.asarray(vide).copy(); H, W = a.shape[:2]; rng = np.random.default_rng(9)
    lum = a[..., :3] @ np.array([0.299, 0.587, 0.114]); res = a.copy()
    for p in PANNEAUX:
        mp = Image.new('L', (W, H), 0); ImageDraw.Draw(mp).polygon(p, fill=255); mp = ndi.binary_dilation(np.asarray(mp) > 0, iterations=2)
        proche = ndi.binary_dilation(mp, iterations=14); med = np.median(lum[ndi.binary_dilation(mp, iterations=6) & ~mp])
        inconnu = mp | (proche & ((lum < med - 9) | (lum > med + 16)))
        rgb = inpaint(a[..., :3], inconnu, 9)
        mm = ndi.gaussian_filter(mp.astype(float), 1.0)[..., None]
        res[..., :3] = np.clip(res[..., :3] * (1 - mm) + (rgb + rng.normal(0, 1.1, (H, W))[..., None]) * mm, 0, 255).astype('uint8')
    return Image.fromarray(res, 'RGBA')


JAUGES = [(173, 329, 350, 0.78), (261, 318, 340, 0.62), (316, 298, 321, 0.5)]            # (x, haut, bas, niveau de lait 0..1) sur les 3 cuves


def jauges_cuves(vide):
    """Tube de niveau (regard en verre + lait) collé sur la face de chaque cuve : on lit le remplissage. Dessin 6x sur-échantillonné."""
    S = 6; W, H = vide.size; cl = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(cl)
    for (x, y0, y1, niv) in JAUGES:
        X = x * S; Y0 = y0 * S; Y1 = y1 * S; w = 1.7 * S
        d.rounded_rectangle([X - w - S, Y0 - 1.5 * S, X + w + S, Y1 + 1.5 * S], radius=S, fill=(96, 100, 106, 255), outline=(52, 56, 62, 255), width=S // 2)     # monture inox
        d.rectangle([X - w * 0.6, Y0, X + w * 0.6, Y1], fill=(168, 186, 198, 255))                                                                         # verre
        yn = Y1 - (Y1 - Y0) * niv; d.rectangle([X - w * 0.6, yn, X + w * 0.6, Y1], fill=(238, 234, 222, 255))                                              # lait
        d.line([(X - w * 0.6, yn), (X + w * 0.6, yn)], fill=(205, 200, 185, 255), width=S // 2)
        d.line([(X - w * 0.25, Y0), (X - w * 0.25, yn - S)], fill=(255, 255, 255, 200), width=S // 2)                                                       # reflet
        for yy in (Y0 - 1.5 * S, Y1 + 1.5 * S): d.ellipse([X - w - 2 * S, yy - 1.2 * S, X + w + 2 * S, yy + 1.2 * S], fill=(95, 100, 108, 255))
    cl = cl.resize((W, H), Image.LANCZOS); im = vide.copy(); im.alpha_composite(cl)
    return im


def rang_fn_v5(cam, E, u, v, th, r0):
    """Rangée du fond (cap +u, vers l'allée) : vache 3/4 face tête basse (vache_3) = la tête est du côté du foin ; rangée proche : on garde le profil (tête vers le haut-gauche = vers l'allée)."""
    if not (abs(th) < 1e-6 and u < 49): return None
    rnd = random.Random(int(v * 1000) + 17); robe = rnd.choice(['holstein'] * 12 + ['pie_rousse'])
    a = VL.ANC['vache_3.png']; im = VL.nettoie(VL.recolore(Image.open(os.path.join(VL.SPR, 'vache_3.png')).convert('RGBA'), robe)); im = VL.variante(im, rnd.randint(1, 10 ** 6))
    k = ECH3 * E * cam.kx / a['echelle_px_par_m']
    im, anc = IC.prepare(im, a['ancre_x'], a['ancre_y'], k, k * cam.kz / cam.kx, 0.0, False)
    return im, anc, 'trois_quarts_tete_basse'


ECH3 = float(os.environ.get('ECH3', '1.0'))


def finaliser(sd, brut, sortie, graine=11):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    s, m = SI.interieur_laiterie3(); cam = s.cam_int
    raw = Image.open(brut).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    vide = FP.detoure_interieur(raw, L3.AvecSols(s)); vide.save(os.path.join(sortie, '_sans_retouche.png'), compress_level=3)
    vide = efface_panneaux(vide); vide, nb = efface_barres_bleues(vide, cam, FLUX_CARR); vide = jauges_cuves(vide)
    vide.save(os.path.join(sortie, L3.NOM + '_sans_vivants.png'), compress_level=3)
    from choix_laiterie3 import CHOIX; gen = IC.charge_generes(CHOIX)
    im, log = IC.composer(vide, cam, (m['rangees'], m['carrousel'], m['humains']), gen, carr=SI.CARRE, graine=graine, rang_fn=rang_fn_v5)
    f = os.path.join(sortie, L3.NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=L3.NOM, seed=sd, canvas=[cam.W, cam.H], kx=cam.kx, log=log, pixels_bleus_effaces=nb, jauges=JAUGES, panneaux_effaces=PANNEAUX, carrousel=SI.CARRE, barrieres=SI.BARR_U, tanks=SI.TANKS),
              open(os.path.join(sortie, '_meta', L3.NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, log


if __name__ == '__main__':
    a = sys.argv[1:]; brut = os.path.join(L3.T4, 'out', 'laiterie_v3_int_704.png')
    if a and a[0] == '--brut': brut = a[1]; a = a[2:]
    for sd in a:
        sortie = os.path.join(L3.T4, 'cand', f'laiterie_v5_int_{sd}'); f, log = finaliser(int(sd), brut, sortie, graine=int(os.environ.get('GI', '11')))
        print(sd, f, 'éléments', len(log), 'visibilité min', min(l.get('visible', 1) for l in log))
