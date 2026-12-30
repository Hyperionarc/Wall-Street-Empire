#!/usr/bin/env python3
"""Contrôle de géométrie d'UNE image FLUX par rapport à son gabarit Blender : rejet automatique si dérive.
Aucun jugement à l'oeil : chaque mesure a un seuil chiffré par famille (SEUILS) ; le verdict liste les raisons du rejet.

    python3 controle_geometrie.py <gabarit.png> <sortie_flux.png> --famille batiment|vache|terrain|sol_route [--json]
    python3 controle_geometrie.py --calibre                # rejoue le contrôle sur de vrais rendus FLUX du dépôt (usine, éolienne, cochon) et affiche les mesures

Mesures (toutes en pixels du gabarit, ou sans unité) :
  iou                 recouvrement des silhouettes (gabarit / sortie)
  hausdorff95_pct     écart de contour (95e centile de la distance aux contours) en % de la diagonale de la boîte du gabarit
  ancre_dx, ancre_dy  décalage du point le plus bas (pointe basse du losange / pieds) ; haut_dy : décalage du sommet ; hauteur_pct : écart de hauteur de boîte
  hors_pct, manque_pct  part de la sortie hors du gabarit dilaté (objets inventés) / part du gabarit non couverte (éléments supprimés)
  structure_ncc       corrélation de la luminance lissée (positions des grandes masses : toit, murs, rangées de fenêtres, taches)
  deltaE_moy          écart de teinte moyen (CIE76) de la silhouette : les couleurs de base du gabarit doivent rester
  lumiere_ratio       (clair gauche / clair droite) de la sortie divisé par celui du gabarit : la lumière haut-gauche doit rester
  ouvertures_*        fenêtres / portes (taches sombres compactes) INVENTÉES (sans équivalent dans le gabarit) ou PERDUES, en % du nombre d'ouvertures du gabarit
  texte_n             nombre de textes lisibles (OCR rapidocr si installé, sinon heuristique de rangées de petits glyphes) : doit être 0
Seuils : PROVISOIRES, à recaler avec `--calibre` puis sur le pilote (les vrais rendus FLUX du lot pilote donnent la distribution)."""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

GRIS = 205

# seuils par famille : (clé, min, max). None = pas de borne.
SEUILS = {
    # PROVISOIRES : bornes larges tirées des seuls vrais rendus FLUX disponibles (usine, éolienne : scènes posées sur un sol, ombre portée de FLUX comprise). Le pilote de demain les recale (`orchestrateur.py calibrer`).
    'batiment': dict(iou=(0.85, None), hausdorff95_pct=(None, 6.0), ancre_dx=(-12, 12), ancre_dy=(-10, 10), haut_dy=(-10, 10), hauteur_pct=(-4.0, 4.0), hors_pct=(None, 8.0), manque_pct=(None, 5.0),
                     structure_ncc=(0.45, None), deltaE_moy=(None, 22.0), lumiere_ratio=(0.70, 2.00), ouvertures_ratio=(0.55, 1.50), ouvertures_inv_pct=(None, 35.0), ouvertures_perdues_pct=(None, 50.0), ouvertures_rez_perdues_pct=(None, 40.0), texte_n=(None, 0), teinte_conservee=(0.70, None)),
    'vache': dict(iou=(0.82, None), hausdorff95_pct=(None, 7.0), ancre_dx=(-16, 16), ancre_dy=(-12, 12), haut_dy=(-16, 16), hauteur_pct=(-6.0, 6.0), hors_pct=(None, 6.0), manque_pct=(None, 8.0),
                  structure_ncc=(0.45, None), deltaE_moy=(None, 26.0), lumiere_ratio=(0.70, 2.00), texte_n=(None, 0)),
    'terrain': dict(structure_ncc=(0.70, None), deltaE_moy=(None, 14.0), bord_deltaE=(None, 10.0), remplissage_pct=(99.0, None), texte_n=(None, 0)),
    'terrain_tex': dict(structure_ncc=(0.25, None), deltaE_moy=(None, 12.0), remplissage_pct=(99.0, None), texte_n=(None, 0)),      # mode texture : FLUX réinvente les brins, seule la structure grossière et la teinte sont imposées
    'sol_route': dict(structure_ncc=(0.85, None), deltaE_moy=(None, 10.0), bord_deltaE=(None, 7.0), remplissage_pct=(99.0, None), texte_n=(None, 0)),
}

# Tours / bureaux vitrés : « batiment » sans les seuils d'ouvertures (une façade vitrée EST une grille de fenêtres : le détecteur de fenêtres inventées n'y a pas de sens) ; la régularité des travées est vérifiée à l'oeil et par le prompt.
# Poses de vache autres que debout (broute, couchée, marche) : le gabarit Blender est grossier (pattes de « broute » en lames) et FLUX corrige l'anatomie : on borne l'écart, on ne l'interdit pas ; l'identité (robe, tête) et l'échelle sont contrôlées ensuite par vaches/qc_vaches.py contre le héros.
SEUILS['vache_pose'] = dict(iou=(0.66, None), hausdorff95_pct=(None, 18.0), ancre_dx=(-40, 40), ancre_dy=(-70, 70), haut_dy=(-70, 70), hauteur_pct=(-18.0, 18.0), hors_pct=(None, 14.0), manque_pct=(None, 18.0),
                            structure_ncc=(0.20, None), deltaE_moy=(None, 30.0), lumiere_ratio=(0.60, 2.40), texte_n=(None, 0))
SEUILS['batiment']['toit_hors_palette'] = (None, 1.0)
SEUILS['batiment']['solaire_invente_pct'] = (None, 12.0)      # panneaux solaires ajoutés par le modèle sur un toit nu (refus du client)
SEUILS['tour'] = {k: v for k, v in SEUILS['batiment'].items() if not k.startswith('ouvertures')}
SEUILS['tour']['teinte_conservee'] = (0.35, None)          # le verre reflète le ciel : plus clair et moins saturé que le gabarit sombre, c'est physique ; on n'interdit que la perte de teinte franche

_cal = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seuils_calibres.json')
if os.path.exists(_cal):                          # écrit par `orchestrateur.py calibrer` : remplace les seuils provisoires, famille par famille
    for _f, _d in json.load(open(_cal)).items():
        if _f in SEUILS: SEUILS[_f].update({k: tuple(v) for k, v in _d.items()})


# ------------------------------------------------------------------------------------------------------------------------------ entrées
def charge_gabarit(chemin):
    """(rgb uint8, masque bool). RGBA : le canal alpha donne le masque, composé sur le gris 205 ; RGB : fond uni détouré."""
    im = Image.open(chemin)
    if im.mode in ('RGBA', 'LA', 'P') and 'A' in im.convert('RGBA').getbands() and np.asarray(im.convert('RGBA'))[..., 3].min() < 250:
        a = np.asarray(im.convert('RGBA')).astype(float); al = a[..., 3:4] / 255.0
        rgb = (a[..., :3] * al + GRIS * (1 - al)).round().astype(np.uint8)
        return rgb, a[..., 3] > 127
    rgb = np.asarray(im.convert('RGB'))
    return rgb, masque_fond(rgb)


def masque_fond(rgb, tol=6, ombre=False):
    """Silhouette d'un GABARIT sur fond exactement uni (médiane du bord) : tout pixel qui s'écarte du fond de plus de `tol` (6 : un objet gris clair sur gris reste détecté)."""
    bord = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]).astype(float); bg = np.median(bord, axis=0)
    fg = np.abs(rgb.astype(float) - bg).max(axis=2) > tol
    fg = ndi.binary_opening(fg, iterations=1)
    lab, n = ndi.label(fg)
    if n == 0: return fg
    tail = ndi.sum(fg, lab, range(1, n + 1)); garde = np.nonzero(tail >= max(0.01 * tail.max(), 40))[0] + 1
    return ndi.binary_fill_holes(np.isin(lab, garde))


def masque_sortie(rgb, gab_m, tol=20, tol_bas=7):
    """Silhouette d'une SORTIE FLUX guidée par le gabarit : le fond de FLUX n'est pas uni (vignette, dégradé, ombre portée). Le fond local est estimé par lissage normalisé
    des pixels éloignés du gabarit (dilaté de 40 px) ; fg = écart au fond local > tol ; l'ombre portée (gris neutre plus sombre, lisse, hors du gabarit dilaté) est retirée. Hystérésis : seuil bas dans le gabarit, seuil haut au-dehors."""
    f = rgb.astype(float); proche = ndi.binary_dilation(gab_m, iterations=40); poids = (~proche).astype(float)
    if poids.sum() < 0.02 * poids.size: poids = np.ones_like(poids)
    sig = max(20, min(rgb.shape[:2]) // 12); num = np.stack([ndi.gaussian_filter(f[..., c] * poids, sig) for c in range(3)], -1); den = np.maximum(ndi.gaussian_filter(poids, sig), 1e-4)[..., None]
    bg = num / den
    ecart = np.abs(f - bg).max(axis=2)
    fg = (ecart > tol) | ((ecart > tol_bas) & ndi.binary_dilation(gab_m, iterations=3))      # hystérésis : dans le gabarit, seuil bas (toits clairs, dalles pâles proches du fond) ; au-dehors, seuil haut
    rap = f / np.maximum(bg, 1); neutre = (rap.max(axis=2) - rap.min(axis=2)) < 0.30; sombre = (rap.mean(axis=2) > 0.30) & (rap.mean(axis=2) < 1.30)       # l'ombre portée de FLUX est souvent teintée (bleutée) : tolérance de teinte large
    lab = srgb_lab(rgb); chroma = np.hypot(lab[..., 1], lab[..., 2])
    ombre = neutre & sombre & (chroma < 16) & ~ndi.binary_dilation(gab_m, iterations=6)               # ombre portée (grise ou bleutée, peu saturée, plus sombre OU plus claire (tache de soleil) que le fond local) hors du gabarit
    ombre = ndi.binary_dilation(ombre, iterations=2) & ~ndi.binary_dilation(gab_m, iterations=3)
    fg &= ~ombre
    fg = ndi.binary_opening(fg, structure=np.ones((2, 2), bool))               # retire les points isolés, garde les fils (antenne, mât, hampe : 2 px)
    lab, n = ndi.label(fg)
    if n == 0: return fg
    tail = ndi.sum(fg, lab, range(1, n + 1)); garde = np.nonzero(tail >= max(0.005 * tail.max(), 30))[0] + 1
    return ndi.binary_fill_holes(np.isin(lab, garde))


# ------------------------------------------------------------------------------------------------------------------------------ couleurs
def srgb_lab(rgb):
    a = np.asarray(rgb, float) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def lum(rgb):
    return np.asarray(rgb, float) @ np.array([0.2126, 0.7152, 0.0722])


# ------------------------------------------------------------------------------------------------------------------------------ texte
_OCR = None


def texte_ocr(rgb):
    """Liste de (texte, confiance) ≥ 0,45 ; None si rapidocr absent."""
    global _OCR
    try:
        if _OCR is None:
            from rapidocr_onnxruntime import RapidOCR
            _OCR = RapidOCR()
        res, _ = _OCR(np.asarray(rgb)[..., ::-1])
        return [(t, float(c)) for _b, t, c in (res or []) if float(c) >= 0.45 and len(str(t).strip()) >= 2]
    except ImportError:
        return None


def texte_heuristique(rgb, masque):
    """Repli sans OCR : des RANGÉES de petits glyphes sombres/clairs de même hauteur et alignés (≥ 4) = texte probable. Renvoie le nombre de rangées suspectes."""
    g = lum(rgb); loc = g - ndi.gaussian_filter(g, 6)
    car = (np.abs(loc) > 38) & ndi.binary_dilation(masque, iterations=4)
    lab, n = ndi.label(car)
    if n == 0: return 0
    obj = ndi.find_objects(lab); boites = []
    for sl in obj:
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 5 <= h <= 40 and 2 <= w <= 40 and 0.25 <= w / h <= 2.5: boites.append((sl[0].start, sl[0].stop, sl[1].start))
    rangees = 0; boites.sort()
    i = 0
    while i < len(boites):
        j = i; ligne = [boites[i]]
        for k in range(i + 1, len(boites)):
            if abs(boites[k][1] - boites[i][1]) <= 3 and abs((boites[k][1] - boites[k][0]) - (boites[i][1] - boites[i][0])) <= 4: ligne.append(boites[k]); j = k
        xs = sorted(b[2] for b in ligne)
        if len(ligne) >= 6 and (xs[-1] - xs[0]) < 14 * len(ligne): rangees += 1
        i = max(j, i) + 1
    return rangees


# ------------------------------------------------------------------------------------------------------------------------------ géométrie
def contour(m):
    return m & ~ndi.binary_erosion(m)


def hausdorff95(a, b):
    """95e centile de la distance (en px) de chaque point du contour de a au contour de b, et réciproquement (le pire des deux)."""
    ca, cb = contour(a), contour(b)
    if not ca.any() or not cb.any(): return 1e9
    da = ndi.distance_transform_edt(~cb)[ca]; db = ndi.distance_transform_edt(~ca)[cb]
    return float(max(np.percentile(da, 95), np.percentile(db, 95)))


def ancres(m, centroide=False):
    """Point le plus bas (pointe du losange d'un bâtiment) ; pour un animal (pieds multiples) l'abscisse d'ancre est le centroïde de la silhouette."""
    ys, xs = np.nonzero(m)
    if len(ys) == 0: return None
    yb = ys.max(); bas = xs if centroide else xs[ys >= yb - 2]
    return dict(bas_x=float(bas.mean()), bas_y=int(yb), haut_y=int(ys.min()), x0=int(xs.min()), x1=int(xs.max()), h=int(yb - ys.min() + 1), w=int(xs.max() - xs.min() + 1))


def mesure_forme(gab_rgb, gab_m, out_rgb, out_m, animal=False):
    r = {}
    inter = (gab_m & out_m).sum(); union = (gab_m | out_m).sum(); r['iou'] = round(float(inter / max(union, 1)), 4)
    ag, ao = ancres(gab_m, animal), ancres(out_m, animal)
    if ag is None or ao is None: return dict(r, erreur='silhouette vide')
    diag = float(np.hypot(ag['w'], ag['h']))
    r['hausdorff95_pct'] = round(100 * hausdorff95(gab_m, out_m) / diag, 3)
    r['ancre_dx'] = round(ao['bas_x'] - ag['bas_x'], 1); r['ancre_dy'] = int(ao['bas_y'] - ag['bas_y']); r['haut_dy'] = int(ao['haut_y'] - ag['haut_y'])
    r['hauteur_pct'] = round(100 * (ao['h'] - ag['h']) / ag['h'], 2)
    rad = max(6, int(0.012 * diag))
    gd = ndi.binary_dilation(gab_m, iterations=rad); od = ndi.binary_dilation(out_m, iterations=rad)
    r['hors_pct'] = round(100 * float((out_m & ~gd).sum() / max(out_m.sum(), 1)), 3)
    r['manque_pct'] = round(100 * float((gab_m & ~od).sum() / max(gab_m.sum(), 1)), 3)
    zone = ndi.binary_dilation(gab_m | out_m, iterations=2)
    a = ndi.gaussian_filter(lum(gab_rgb), 5)[zone]; b = ndi.gaussian_filter(lum(out_rgb), 5)[zone]
    r['structure_ncc'] = round(float(np.corrcoef(a, b)[0, 1]), 4) if a.std() > 1e-6 and b.std() > 1e-6 else 0.0
    la, lb = srgb_lab(gab_rgb)[gab_m & out_m], srgb_lab(out_rgb)[gab_m & out_m]
    r['deltaE_moy'] = round(float(np.linalg.norm(la.mean(axis=0) - lb.mean(axis=0))), 2) if len(la) else 99.0
    r['lumiere_ratio'] = round(_clair_lr(out_rgb, out_m) / max(_clair_lr(gab_rgb, gab_m), 1e-6), 3)
    r.update(_compare_blobs(gab_rgb, gab_m, out_rgb, out_m))
    return r


def blobs_sombres(rgb, m):
    """Masque des taches sombres compactes de la silhouette (fenêtres, portes, soupiraux, ouvertures) : contraste local < -18 par rapport au voisinage (flou 14 px), surface 0,05 à 3 % de la silhouette."""
    g = lum(rgb); loc = g - ndi.gaussian_filter(g, 14)
    cand = (loc < -18) & m & ndi.binary_erosion(m, iterations=3)
    cand = ndi.binary_opening(cand, structure=np.ones((3, 3), bool)); lab, n = ndi.label(cand)
    aire = m.sum(); out = np.zeros_like(m)
    if n:
        tail = ndi.sum(cand, lab, range(1, n + 1))
        for k in np.nonzero((tail >= 0.0005 * aire) & (tail <= 0.03 * aire))[0]: out |= lab == (k + 1)
    return out


def _compare_blobs(gab_rgb, gab_m, out_rgb, out_m):
    bg_, bo_ = blobs_sombres(gab_rgb, gab_m), blobs_sombres(out_rgb, out_m)
    lg, ng = ndi.label(bg_); lo, no = ndi.label(bo_)
    if ng == 0: return dict(ouvertures_gab=0, ouvertures_inventees=int(no), ouvertures_perdues=0)
    dg = ndi.binary_dilation(bg_, iterations=10); do = ndi.binary_dilation(bo_, iterations=10)
    inv = sum(1 for k in range(1, no + 1) if not (dg & (lo == k)).any()); perdu = sum(1 for k in range(1, ng + 1) if not (do & (lg == k)).any())
    # rez-de-chaussée : vitrines / portes du gabarit dans la bande basse de la silhouette (audit commerces 29/12 : devantures perdues, agences « sans commerce »)
    ys = np.nonzero(gab_m.any(1))[0]; y0, y1 = ys.min(), ys.max(); b0, b1 = y0 + 0.50 * (y1 - y0), y0 + 0.93 * (y1 - y0)
    rez = [k for k in range(1, ng + 1) if b0 <= np.nonzero(lg == k)[0].mean() <= b1]; rez_perdu = sum(1 for k in rez if not (do & (lg == k)).any())
    return dict(ouvertures_gab=int(ng), ouvertures_inventees=int(inv), ouvertures_perdues=int(perdu), ouvertures_ratio=round(no / ng, 3), ouvertures_inv_pct=round(100.0 * inv / ng, 1), ouvertures_perdues_pct=round(100.0 * perdu / ng, 1), ouvertures_rez_gab=len(rez), ouvertures_rez_perdues_pct=round(100.0 * rez_perdu / max(1, len(rez)), 1))


def _clair_lr(rgb, m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return 1.0
    xc = (xs.min() + xs.max()) / 2.0; g = lum(rgb)
    gl = g[m & (np.arange(m.shape[1])[None, :] < xc)]; dr = g[m & (np.arange(m.shape[1])[None, :] >= xc)]
    return float(gl.mean() / max(dr.mean(), 1e-6)) if len(gl) and len(dr) else 1.0


# ------------------------------------------------------------------------------------------------------------------------------ terrain (tuile losange)
def mesure_tuile(gab_rgb, gab_m, out_rgb, bande=6):
    """gab_m = losange du gabarit (alpha). Mesures : structure, teinte, écart de teinte sur la bande de bord (garantit le raccord avec la voisine), remplissage."""
    r = {}
    zone = gab_m
    a = ndi.gaussian_filter(lum(gab_rgb), 3)[zone]; b = ndi.gaussian_filter(lum(out_rgb), 3)[zone]
    r['structure_ncc'] = round(float(np.corrcoef(a, b)[0, 1]), 4) if a.std() > 1e-6 and b.std() > 1e-6 else 0.0
    L0, L1 = srgb_lab(gab_rgb), srgb_lab(out_rgb)
    r['deltaE_moy'] = round(float(np.linalg.norm(L0[zone].mean(axis=0) - L1[zone].mean(axis=0))), 2)
    bord = zone & ~ndi.binary_erosion(zone, iterations=bande)
    # écart de teinte local (moyenne par fenêtres de 16 px le long du bord), pas pixel à pixel : le grain FLUX n'est pas une couture
    f = lambda L: ndi.uniform_filter(L, size=(16, 16, 1))
    r['bord_deltaE'] = round(float(np.linalg.norm(f(L0)[bord] - f(L1)[bord], axis=1).mean()), 2)
    fond = np.abs(out_rgb.astype(int) - GRIS).max(axis=2) <= 6
    cz = ndi.binary_erosion(zone, iterations=3)                                  # les 3 px de l'arête (antialiasing) ne comptent pas
    r['remplissage_pct'] = round(100 * float((~fond & cz).sum() / max(cz.sum(), 1)), 3)
    return r


# ------------------------------------------------------------------------------------------------------------------------------ verdict
def verdict(mesures, famille):
    raisons = []
    for k, (lo, hi) in SEUILS[famille].items():
        if k not in mesures: continue
        v = mesures[k]
        if lo is not None and v < lo: raisons.append(f'{k}={v} < {lo}')
        if hi is not None and v > hi: raisons.append(f'{k}={v} > {hi}')
    if 'erreur' in mesures: raisons.append(mesures['erreur'])
    return not raisons, raisons


def controle(gab_chemin, out_chemin, famille='batiment', ocr=True):
    """Contrôle complet. Renvoie dict(ok, raisons, mesures). La sortie FLUX doit avoir la taille du gabarit (sinon redimensionnée, noté)."""
    gab_rgb, gab_m = charge_gabarit(gab_chemin)
    out = Image.open(out_chemin).convert('RGB'); note = None
    if out.size != (gab_rgb.shape[1], gab_rgb.shape[0]):
        note = f'taille sortie {out.size} != gabarit'; out = out.resize((gab_rgb.shape[1], gab_rgb.shape[0]), Image.LANCZOS)
    out_rgb = np.asarray(out)
    if famille in ('terrain', 'sol_route', 'terrain_tex'):
        m = mesure_tuile(gab_rgb, gab_m, out_rgb); m_txt = gab_m
    else:
        out_m = masque_sortie(out_rgb, gab_m); m = mesure_forme(gab_rgb, gab_m, out_rgb, out_m, animal=famille.startswith('vache')); m_txt = out_m
        if not famille.startswith('vache'):
            tc, det = teinte_conservee(gab_rgb, gab_m, out_rgb)
            if tc is not None: m['teinte_conservee'] = tc; m['teinte_detail'] = det
            m['toit_hors_palette'] = toit_hors_palette(gab_rgb, gab_m, out_rgb)
            si = solaire_invente(gab_rgb, gab_m, out_rgb)
            if si is not None: m['solaire_invente_pct'] = si
    t = texte_ocr(out_rgb) if ocr else None
    if t is None: m['texte_n'] = int(texte_heuristique(out_rgb, m_txt)); m['texte_methode'] = 'heuristique'
    else: m['texte_n'] = len(t); m['texte_methode'] = 'ocr'; m['texte_lu'] = [x[0] for x in t[:5]]
    ok, raisons = verdict(m, famille)
    if note: m['note'] = note
    return dict(ok=ok, raisons=raisons, mesures=m)


def _hsv(rgb):
    x = rgb.astype(float) / 255.0; mx = x.max(-1); mn = x.min(-1); d = mx - mn + 1e-9; r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6.0
    return h % 1.0, np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0), mx


def toit_hors_palette(gab_rgb, gab_m, out_rgb):
    """Couleur de toit fantaisie (retour client : capot menthe / cube turquoise sur eq_banque_a). Zone du toit = 22 % supérieurs de la silhouette, hors pixels sombres du gabarit (vitrages) ; on mesure, en % de cette zone, les pixels vert-menthe / turquoise / vert-de-gris
    (teinte 140-187 degrés, saturés, clairs : menthe, turquoise clair) de la SORTIE qui n'existent pas dans le GABARIT à cet endroit (un toit vert du gabarit reste permis : on ne juge que la dérive). Seuil : <= 1,0 %. Objets de toit isolés : non mesurables de façon fiable (audit visuel, critère K3)."""
    ys = np.where(gab_m.any(1))[0]
    if len(ys) == 0: return None
    y0, y1 = ys[0], ys[0] + int((ys[-1] - ys[0]) * 0.22); zone = np.zeros_like(gab_m); zone[y0:y1 + 1] = gab_m[y0:y1 + 1]
    zone &= (_hsv(gab_rgb)[2] > 0.40)    # hors vitrage sombre du gabarit (le verre reflète le ciel : teinte bleu-vert normale)
    def fant(rgb):
        h, s, v = _hsv(rgb); return (h > 0.39) & (h < 0.52) & (s > 0.20) & (v > 0.55)
    de = fant(out_rgb) & zone & ~fant(gab_rgb); return round(100.0 * de.sum() / max(1, zone.sum()), 3)


def solaire_invente(gab_rgb, gab_m, out_rgb):
    """Part (%) de la membrane grise du toit du gabarit (plus grande zone unie de la moitié haute) devenue bleu nuit : champ de panneaux solaires inventé. None si pas de toit plat."""
    from scipy import ndimage as ndi
    ht, st, vt = _hsv(gab_rgb); ho, so, vo = _hsv(out_rgb); ys = np.nonzero(gab_m.any(1))[0]
    if not len(ys): return None
    z = gab_m & (st < 0.16) & (vt > 0.33) & (vt < 0.66); z[int(ys[0] + 0.5 * (ys[-1] - ys[0])):] = False
    lab, n = ndi.label(ndi.binary_opening(z, structure=np.ones((9, 9))))
    if not n: return None
    t = np.bincount(lab.ravel()); t[0] = 0; r = lab == t.argmax()
    if r.sum() < 0.02 * gab_m.sum(): return None
    return round(100 * float(((ho[r] > 0.52) & (ho[r] < 0.75) & (so[r] > 0.18) & (vo[r] < 0.55)).mean()), 1)


def teinte_conservee(gab_rgb, gab_m, out_rgb):
    """Dérive de PALETTE (audit : tour bleu nuit -> beige, grues bleues -> béton). Pour chaque teinte saturée du gabarit (12 secteurs de 30 degrés, >= 3 % de la silhouette), part des pixels dont la teinte
    reste a +-45 degrés dans la sortie (et non grisée). Renvoie le MIN sur les secteurs (None si aucun) et le détail."""
    from scipy import ndimage as ndi
    ht, st, vt = _hsv(gab_rgb); ho, so, vo = _hsv(out_rgb); sel = ndi.binary_erosion(gab_m, iterations=2) & (st > 0.35) & (vt > 0.25); aire = max(1, gab_m.sum())
    dh = np.abs(((ho - ht + 0.5) % 1.0) - 0.5); ok = (dh < 0.125) & (so > 0.10); res = {}
    for b in range(12):
        if b == 1: continue      # 30-60 degrés = fenêtres allumées et crème au soleil du gabarit : éteintes de jour, ce n'est pas une dérive (faux rejets tw12, eq_rd)
        s = sel & ((ht * 12).astype(int) % 12 == b)
        if s.sum() >= 0.03 * aire: res[b] = round(float(ok[s].mean()), 3)
    return (min(res.values()) if res else None), res


# ------------------------------------------------------------------------------------------------------------------------------ contrôle de l'ALPHA livré (bloquant avant final/)
SEUILS_ALPHA = dict(hors_gab_pct=(None, 0.8), manque_gab_pct=(None, 6.0), panneau_pct=(None, 0.25), halo_pct=(None, 30.0), nettete=(12.0, None), alpha_vide=(None, 0), fragments_pct=(None, 1.5), composantes_grises=(None, 0))


def corpulence(m):
    """Silhouette grêle ? Rapport hauteur de pattes / profondeur du corps (lignes dont la largeur >= 45 % de la largeur max) et profondeur / hauteur totale. Rémy a refusé les vaches « maigres, pattes grêles » : s11, debout_E, marchef0_E donnent 0,80-0,81 ; les validées 0,50-0,80 : le critère ne départage pas finement, seuil large 0,85."""
    ys, xs = np.nonzero(m)
    if len(ys) < 1000: return None
    y0, y1 = ys.min(), ys.max(); H = y1 - y0 + 1; lw = m.sum(1)[y0:y1 + 1]; corps = np.nonzero(lw >= 0.45 * lw.max())[0]; depth = corps.max() - corps.min() + 1
    return round(float((H - 1 - corps.max()) / depth), 2), round(float(depth / H), 2)


def _disque(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r


def queue_visible(al, v):
    """Longueur (rapportée à la diagonale de la silhouette) du plus long élément FIN et SOMBRE (queue noire). Calibré : poses E 0,08-0,15 ; poses SE sans queue 0,004-0,013."""
    from scipy import ndimage as ndi
    ys, xs = np.nonzero(al)
    if len(ys) < 1000: return 0.0
    W = xs.max() - xs.min() + 1; H = ys.max() - ys.min() + 1
    thin = al & ~ndi.binary_dilation(ndi.binary_opening(al, structure=_disque(7)), iterations=2)
    lab, n = ndi.label(thin & (v < 0.45), structure=np.ones((3, 3))); best = 0.0
    for sl in ndi.find_objects(lab): best = max(best, float(np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)))
    return round(best / float(np.hypot(W, H)), 3)


def depassement_dos(al, ga):
    """Excroissance dorsale : hauteur max (rapportée à la hauteur de la silhouette) dont le bord HAUT du sprite dépasse celui du gabarit, sur les colonnes centrales du corps (15-80 % de la largeur du gabarit). Bosse de hanche peinte par FLUX = 0,03-0,05."""
    ys, xs = np.nonzero(ga)
    if len(ys) < 1000 or not al.any(): return 0.0
    x0, x1 = xs.min(), xs.max(); W = x1 - x0 + 1; H = ys.max() - ys.min() + 1; d = []
    for x in range(int(x0 + 0.15 * W), int(x0 + 0.8 * W)):
        if ga[:, x].any() and al[:, x].any(): d.append(int(np.argmax(ga[:, x])) - int(np.argmax(al[:, x])))
    if not d: return 0.0
    return round((max(d) - float(np.median(d))) / H, 3)      # pic local par rapport au décalage médian (le sprite peut être globalement plus grand ou décalé)


def controle_alpha(gab_alpha_rgba, im_rgba, marge=3, seuils=None, avec_corpulence=False, cap=None, pose=None):
    """Contrôle du sprite RGBA final (plein cadre, avant rognage) contre la silhouette du gabarit : alpha hors gabarit, silhouette manquante, PANNEAU opaque (composante connexe opaque hors gabarit),
    halo gris clair sur le bord, netteté (variance du laplacien dans la silhouette : détecte un rendu mou). Rejet = ne pas copier dans final/."""
    from scipy import ndimage as ndi
    ga = np.asarray(gab_alpha_rgba)[..., 3] > 127; a = np.asarray(im_rgba); al = a[..., 3] > 127; rgb = a[..., :3].astype(float); aire = max(1, ga.sum())
    proche = ndi.binary_dilation(ga, iterations=min(marge, 6)); hors = al & ~proche
    lab, n = ndi.label(hors); gros = (np.bincount(lab.ravel())[1:].max() if n else 0)
    m = dict(hors_gab_pct=round(100 * hors.sum() / aire, 3), manque_gab_pct=round(100 * (ndi.binary_erosion(ga, iterations=2) & ~al).sum() / aire, 3), panneau_pct=round(100 * gros / aire, 3))
    bord = al & ~ndi.binary_erosion(al, iterations=3)
    if bord.any():
        chroma = rgb.max(-1) - rgb.min(-1); lum = rgb.mean(-1)
        m['halo_pct'] = round(100 * float((bord & (chroma < 9) & (np.abs(lum - 205) < 14)).sum() / bord.sum()), 2)
    else: m['halo_pct'] = 0.0
    g = rgb.mean(-1); lap = ndi.laplace(ndi.gaussian_filter(g, 0.6)); inner = ndi.binary_erosion(al, iterations=4)
    m['nettete'] = round(float(lap[inner].var()), 1) if inner.sum() > 100 else 0.0
    m['alpha_vide'] = int(al.sum() < 0.3 * aire)
    lab3, n3 = ndi.label(al); g_ = 0
    for i in range(1, n3 + 1):
        z = lab3 == i
        if z.sum() > 40 and z.sum() < 0.2 * al.sum(): g_ += int(float((rgb[z].max(-1) - rgb[z].min(-1)).mean()) < 16 and abs(float(rgb[z].mean()) - 205) < 35)
    m['composantes_grises'] = g_
    lab2, n2 = ndi.label(al); m['fragments_pct'] = round(100 * (al.sum() - np.bincount(lab2.ravel())[1:].max()) / max(1, al.sum()), 2) if n2 else 0.0
    raisons = []
    if cap:                                                                         # anatomie des vaches : excroissance dorsale (SE/NE/N/S), queue visible (E/SE)
        if cap in ('SE', 'NE', 'N', 'S'):
            dd = depassement_dos(al, ga); m['depassement_dos'] = dd
            if dd > 0.03: raisons.append(f'anatomie:excroissance_dorsale={dd} > 0.03 (bosse sur le dos)')
        if cap in ('E', 'SE') and pose != 'couchee':
            q = queue_visible(al, rgb.max(-1) / 255); m['queue_visible'] = q
            if q < 0.05: raisons.append(f'anatomie:queue_visible={q} < 0.05 (queue absente ou réduite à un moignon)')
    if avec_corpulence:
        rs = rgb; mm = al; r_, g_, b_ = rs[..., 0], rs[..., 1], rs[..., 2]; vv = rs.max(-1) / 255; ss = (rs.max(-1) - rs.min(-1)) / (rs.max(-1) + 1e-9)
        rose = mm & (r_ > g_ + 22) & (r_ > b_ + 8) & (vv > 0.55) & (ss > 0.10) & (ss < 0.55); rose = ndi.binary_opening(rose, iterations=2); lb, nb = ndi.label(rose)
        gros = [int(x) for x in (np.bincount(lb.ravel())[1:] if nb else []) if x >= 0.008 * mm.sum()]; m['pis_composantes'] = len(gros)
        if len(gros) >= 3: raisons.append(f'anatomie:{len(gros)} grandes masses roses (double pis ?) : contrôle visuel obligatoire')
        cp = corpulence(al)
        if cp:
            m['pattes_sur_corps'], m['corps_sur_hauteur'] = cp
            lim = (0.85, 0.50) if cap in (None, 'E') else (0.95, 0.42)      # vues de dessus (SE/NE/N/S) : la profondeur du corps est raccourcie et la tête basse allonge la hauteur ; seuils calibrés sur les SE acceptées (0,48/0,58) et un SE jugé maigre (0,82/0,46 = limite)
            if cp[0] > lim[0]: raisons.append(f'corpulence:pattes_sur_corps={cp[0]} > {lim[0]} (vache grêle, pattes longues)')
            if cp[1] < lim[1]: raisons.append(f'corpulence:corps_sur_hauteur={cp[1]} < {lim[1]} (tonneau peu profond)')
    for k, (lo, hi) in {**SEUILS_ALPHA, **(seuils or {})}.items():
        v = m[k]
        if hi is not None and v > hi: raisons.append(f'alpha:{k}={v} > {hi}')
        if lo is not None and v < lo: raisons.append(f'alpha:{k}={v} < {lo}')
    return dict(ok=not raisons, raisons=raisons, mesures=m)


# ------------------------------------------------------------------------------------------------------------------------------ calibration sur de vrais rendus FLUX du dépôt
def calibre():
    ici = os.path.dirname(os.path.abspath(__file__)); fa = os.path.normpath(os.path.join(ici, '..')); P = os.path.join(fa, 'travail', 'pilote'); V = os.path.join(fa, 'travail', 'v2')
    cas = [('usine_petite_f1 graine 42 (conforme)', 'usine_petite_f1_gabarit.png', 'usine_petite_f1_brut_42.png', P, 'batiment'),
           ('usine_petite_f1 graine 143 (REJETÉE par R13)', 'usine_petite_f1_gabarit.png', 'usine_petite_f1_brut_143.png', P, 'batiment'),
           ('éolienne graine 42 (conforme)', 'eolienne_gabarit.png', 'eolienne_brut_42.png', P, 'batiment'),
           ('éolienne graine 143 (REJETÉE par R10, IoU 0,869)', 'eolienne_gabarit.png', 'eolienne_brut_143.png', P, 'batiment'),
           ('cochon héros (gabarit rudimentaire -> FLUX, validé)', os.path.join('gab', 'porc_adulte.png'), os.path.join('choisi', 'porc_adulte.png'), V, 'vache')]
    for nom, g, o, base, fam in cas:
        pg, po = os.path.join(base, g), os.path.join(base, o)
        if not (os.path.exists(pg) and os.path.exists(po)): print('absent :', nom); continue
        r = controle(pg, po, fam)
        print(f"{'OK    ' if r['ok'] else 'REJET '} {nom}\n   {json.dumps(r['mesures'], ensure_ascii=False)}\n   {r['raisons']}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('gabarit', nargs='?'); ap.add_argument('sortie', nargs='?'); ap.add_argument('--famille', default='batiment', choices=list(SEUILS)); ap.add_argument('--json', action='store_true')
    ap.add_argument('--calibre', action='store_true'); ap.add_argument('--sans-ocr', action='store_true'); a = ap.parse_args()
    if a.calibre: calibre(); sys.exit(0)
    r = controle(a.gabarit, a.sortie, a.famille, ocr=not a.sans_ocr)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else ('OK' if r['ok'] else 'REJET : ' + '; '.join(r['raisons'])))
    sys.exit(0 if r['ok'] else 1)
