#!/usr/bin/env python3
"""Géométrie isométrique d'un sprite de bâtiment (bibliothèque partagée par iso_audit.py, build.py et les tests).

Modèle (projection orthographique, azimut 45°) : la dalle du sprite est un losange de demi-largeur `a` et de pente `p` = sin(élévation de la caméra).
Le jeu veut p = 0,5 (élévation 30°). Un sprite rendu avec p > 0,5 est « trop vu du dessus » : ses arêtes de dalle sont trop relevées ET ses verticales trop courtes
(facteur cos(élévation) : cos30° / cos(asin p) = 0,866 / sqrt(1 − p²) ; 1,18 pour p = 0,68).
Le build actuel (`_sy`) écrase toute l'image de 0,5 / p : la dalle devient juste, mais les verticales perdent (0,5 / p) · cos(élév. source) / cos30°, soit 38 % pour p = 0,68.

Correctif « iso v2 » (interrupteur ?iso=v2 du jeu) : remappage par rangées autour du centre de dalle `yc` :
  - sous `yc` (avant de la dalle) : facteur sy = 0,5 / p, comme aujourd'hui ;
  - au-dessus de `yc` (volume) : facteur su, calculé par sprite d'après la hauteur mesurée du sprite (formule validée sur rendus synthétiques : voir tests/t146_iso_v2.js et
    tools/factory_ai/iso_geom.py:su_formule) ;
  - flanc de terre « diorama » (rangées au-dessous de l'arête basse de la dalle, de teinte terre) : rendu transparent avant le remappage.
Rien ici ne modifie un fichier du jeu : les paramètres sont calculés, le dessin se fait à l'exécution derrière l'interrupteur."""
import math, os, sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import asset_qa

TW, TH = 132, 66
PX_PAR_M_V = 8.091            # px de jeu par mètre de hauteur (étage 3,3 m = 26,7 px)
CASE_M = 9.99                 # 1 case dessinée = 10 m
PENTE_CIBLE = 0.5
FOND_PHI = 0.55               # part de l'emprise supposée occupée par le volume (calibrée sur rendus synthétiques : 0,5 à 0,7 donnent le même score)


def facteur_vertical(p):
    """Rapport (verticales d'une vue à 30°) / (verticales d'une vue de pente p) : 1,18 pour p = 0,68."""
    return 0.866 / math.sqrt(max(1e-6, 1 - p * p))


def su_formule(p, R, phi=FOND_PHI):
    """Facteur vertical au-dessus du centre de dalle. R = (yc − haut de la silhouette) / a (a = demi-largeur de dalle, en px source).
    Modèle : un volume de demi-côté phi·a posé sur la dalle ; son sommet arrière est à R·a au-dessus de yc dans le sprite source et doit arriver à
    (0,5·phi + f·(R − p·phi))·a dans la vue à 30°. su = rapport des deux. Borné à [0,5/p ; f]."""
    f = facteur_vertical(p); sy = PENTE_CIBLE / p
    h = R - p * phi
    if h <= 0:
        return sy
    su = (PENTE_CIBLE * phi + f * h) / (p * phi + h)
    return float(min(max(su, sy), max(f, sy)))


def _masque(im):
    return np.array(im.convert('RGBA').getchannel('A')) > 40


def geometrie(im, nom=''):
    """Mesures d'un sprite RGBA (déjà retourné/nettoyé comme le build). Renvoie un dict, ou None si illisible."""
    a_ = _masque(im); h, w = a_.shape
    if a_.sum() < 50:
        return None
    ys = np.where(a_.any(1))[0]; y0, y1 = int(ys.min()), int(ys.max())
    ext = np.full((h, 2), -1); wid = np.zeros(h)
    for y in range(h):
        r = np.where(a_[y])[0]
        if len(r):
            ext[y] = (r.min(), r.max()); wid[y] = r.max() - r.min()
    mw = float(wid.max()); rows = np.where(wid >= mw - 3)[0]
    xl = int(ext[rows, 0].min()); xr = int(ext[rows, 1].max()); cx = (xl + xr) / 2.0; a = mw / 2.0
    ym = float(rows.mean())
    qa = asset_qa.analyse_array(a_) if hasattr(asset_qa, 'analyse_array') else None
    p = qa['pente'] if qa else None
    g = dict(w=w, h=h, y0=y0, y1=y1, mw=mw, a=a, xl=xl, xr=xr, cx=cx, ym=ym, yrow0=int(rows.min()), yrow1=int(rows.max()), pente=p)
    if p is None:
        return g
    # le centre de la dalle : sommet gauche/droit de la dalle = première rangée de la bande la plus large (les rangées plus basses de la bande sont le bord vertical du flanc)
    g['yc'] = float(rows.min()) if (rows.max() - rows.min()) <= 0.08 * mw else ym
    # flanc réel = ce qui dépasse sous l'arête basse de la dalle, avec la VRAIE pente (asset_qa suppose 0,5 : trompeur)
    fl = y1 - (g['yc'] + p * a)
    g['dalle_incertaine'] = bool(fl > 0.10 * mw or fl < -0.03 * mw)
    if g['dalle_incertaine']:
        # la rangée la plus large est un auvent ou un toit en surplomb, pas la dalle : même règle que le jeu (p2Ctr), le bas de la silhouette est le sommet bas de la dalle, sans flanc
        g['yc'] = float(y1 - p * a); fl = 0.0
    g['flanc_px'] = float(max(0.0, fl))
    g['flanc_rel'] = g['flanc_px'] / mw
    return g


def part_terre(im, g):
    """Part des pixels du flanc (sous l'arête basse de la dalle) qui ont une teinte de terre (ocre / brun : R > G > B, saturation ≥ 0,25, valeur ≤ 0,85)."""
    if g.get('pente') is None or g['flanc_px'] < 3:
        return 0.0
    arr = np.array(im.convert('RGBA')); h, w = arr.shape[:2]; p = g['pente']; a = g['a']; cx = g['cx']; yc = g['yc']
    yy, xx = np.mgrid[0:h, 0:w]
    edge = yc + p * (a - np.abs(xx - cx))
    flank = (arr[..., 3] > 40) & (yy > edge + 2) & (yy > yc)
    if flank.sum() < 30:
        return 0.0
    r, gr, b = [arr[..., i][flank].astype(float) for i in range(3)]
    mx = np.maximum(np.maximum(r, gr), b); mn = np.minimum(np.minimum(r, gr), b)
    sat = (mx - mn) / np.maximum(mx, 1); val = mx / 255.0
    terre = (r > gr) & (gr > b) & (sat >= 0.25) & (val <= 0.85)
    return float(terre.mean())


# objets posés sans dalle (mât, pylône) : la pente mesurée n'a pas de sens
OBJETS = {'eolienne', 'pylone_electrique'}
# sprites que le correctif ne touche jamais : le code du jeu y lit des coordonnées en pixels de l'image d'origine (fermes : agBarnCut, cultures ; enseignes de façade : SIGN_FACE, gérées côté jeu)
EXCLUS_V2 = {'fwheat', 'fsugar', 'fcotton', 'frubber', 'fvine', 'fcorn', 'frapeseed', 'fcattle', 'fchicken', 'fpig', 'fsheep', 'ferme_algues', 'aeroport_terminal',
             'ferme_bovins_ext', 'ferme_poulets_ext', 'ferme_cochons_ext', 'ferme_bovins_int', 'ferme_poulets_int', 'ferme_cochons_int'}


def parametres_v2(im, nom='', seuil_flanc=0.025):
    """Paramètres du correctif iso v2 pour un sprite de dalle, ou None si aucun changement (pente déjà bonne, pas de dalle, volume sans dalle).
    Retour : dict(p, sy, su, yc, xl, xr, cx, a, cut (bool), dim = nouvelle entrée P2DIM [w, h, x0, y0, x1, y1, xl, xr, yc, 1.0]) en px de l'image remappée."""
    if nom in EXCLUS_V2 or nom in OBJETS:
        return None
    g = geometrie(im, nom)
    if not g or g.get('pente') is None or g['pente'] > 0.9 or g['pente'] < 0.3:
        return None
    p = g['pente']
    yc = g['yc']; a = g['a']
    cut = bool(not g['dalle_incertaine'] and g['flanc_rel'] >= seuil_flanc and part_terre(im, g) >= 0.5)
    ecrase = 0.52 < p < 0.9
    if not ecrase and not cut:
        return None
    sy = PENTE_CIBLE / p if ecrase else 1.0
    R = (yc - g['y0']) / a
    su = su_formule(p, R) if ecrase else 1.0
    out = dict(p=round(p, 3), sy=round(sy, 4), su=round(su, 4), yc=round(yc, 1), xl=g['xl'], xr=g['xr'], cut=cut, w=g['w'], h=g['h'], mw=g['mw'], cx=round(g['cx'], 1))
    return out


def masque_flanc(arr_alpha_shape, g):
    """Booléen (h, w) des pixels du flanc à effacer : sous l'arête basse de la dalle (+2 px) et sous le centre."""
    h, w = arr_alpha_shape
    yy, xx = np.mgrid[0:h, 0:w]
    edge = g['yc'] + g['pente'] * (g['a'] - np.abs(xx - g['cx']))
    return yy > np.maximum(g['yc'], edge) + 2


def rangees(h, yc, sy, su):
    """Table de remappage des rangées : renvoie (H', yc', f) où f(y_sortie) -> y_source (flottant). Mêmes formules que le jeu (isoV2Apply)."""
    top = int(math.ceil(yc * su)); bot = int(math.ceil((h - yc) * sy))
    ycp = float(top)
    H = top + bot
    def f(yo):
        d = yo - ycp
        return yc + d / (su if d < 0 else sy)
    return H, ycp, f


def appliquer_v2(im, prm):
    """Version Python du remappage (pour les tests et les planches de contrôle). Le jeu fait la même chose en canevas."""
    arr = np.array(im.convert('RGBA')); h, w = arr.shape[:2]
    if prm.get('cut'):
        g = dict(pente=prm['p'], yc=prm['yc'], a=prm['mw'] / 2.0, cx=prm['cx'])
        m = masque_flanc((h, w), g); arr[m, 3] = 0
    H, ycp, f = rangees(h, prm['yc'], prm['sy'], prm['su'])
    out = np.zeros((H, w, 4), np.uint8)
    prem = arr.astype(np.float32); prem[..., :3] *= prem[..., 3:4] / 255.0
    for yo in range(H):
        ys = f(yo + 0.5) - 0.5
        i0 = int(math.floor(ys)); t = ys - i0
        i0c = min(max(i0, 0), h - 1); i1c = min(max(i0 + 1, 0), h - 1)
        if i0 < -1 or i0 > h:
            continue
        row = prem[i0c] * (1 - t) + prem[i1c] * t
        al = row[:, 3:4]
        rgb = np.where(al > 0, row[:, :3] * 255.0 / np.maximum(al, 1e-3), 0)
        out[yo, :, :3] = np.clip(rgb, 0, 255); out[yo, :, 3] = np.clip(al[:, 0], 0, 255)
    return Image.fromarray(out, 'RGBA'), H, ycp


def dim_v2(im, prm):
    """Nouvelle entrée P2DIM [w, h, x0, y0, x1, y1, xl, xr, yc, sy=1] après remappage (bbox d'alpha > 40 calculée sur le résultat)."""
    out, H, ycp = appliquer_v2(im, prm)
    bb = out.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    return [out.width, out.height] + list(bb) + [prm['xl'], prm['xr'], round(ycp, 1), 1.0]
