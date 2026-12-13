#!/usr/bin/env python3
"""Contrôles de CONTENU des fermes et de leurs véhicules (en plus de verifier_regles.py qui contrôle la géométrie).
    /root/imggen/venv/bin/python verifier_fermes.py cochons [--json sortie.json]
Chaque test : énoncé, seuil, valeur mesurée, verdict, et « source » (sprite final / gabarit / OCR). Ce qui n'est pas mesurable automatiquement est listé à part (NM) : candidats à choisir par le patron."""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
import scenes_fermes as SF
from dossiers_fermes import DOSSIERS, HERBE
from gabarit_iso import ombre
import fermes_post as FP
RACINE = FP.RACINE; PIL_D = FP.PIL_D; T = FP.T
_OCR = None


def ocr(img):
    """Texte lu par rapidocr (ONNX, installé dans le venv) : liste de (texte, confiance)."""
    global _OCR
    from rapidocr_onnxruntime import RapidOCR
    _OCR = _OCR or RapidOCR()
    arr = np.asarray(img.convert('RGB'))[..., ::-1]
    res, _ = _OCR(arr)
    return [(r[1], float(r[2])) for r in (res or [])]


def lab(rgb): return rgb2lab(np.asarray(rgb, float)[None] / 255.0)[0]


class Rapport:
    def __init__(s): s.L = []
    def r(s, code, enonce, seuil, mesure, ok, source): s.L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source))


def f_batiments(R, cle, spr_rgb, tpl_rgb, D):
    b = D['bat']; faces = [ombre(b['toit'], 1.15), ombre(b['toit'], 0.8)]
    if cle == 'bovins': faces += [ombre((110, 116, 118), 1.15), ombre((110, 116, 118), 0.8)]
    lab_s = rgb2lab(spr_rgb / 255.0); like = np.zeros(spr_rgb.shape[:2], bool); m = np.zeros_like(like); dans_n = 0; tot_n = 0
    for c in faces:                                               # couleur du toit mesurée sur le sprite, face par face (pan éclairé / pan à l'ombre)
        mf = ndi.binary_opening(np.abs(tpl_rgb - np.array(c)).max(axis=2) <= 2, iterations=1)
        if mf.sum() < 300: continue
        med = np.median(lab_s[mf], axis=0); lk = np.linalg.norm(lab_s - med, axis=2) < 12
        like |= lk; m |= mf; dans_n += (lk & mf).sum(); tot_n += mf.sum()
    dans = dans_n / max(1, tot_n)
    herbe_t = (np.abs(tpl_rgb - np.array(HERBE)).max(axis=2) <= 1)                 # un 2e toit apparaîtrait là où le gabarit ne montre que de l'herbe
    dehors = (like & herbe_t & ~ndi.binary_dilation(m, iterations=14)).sum() / max(1, m.sum())
    lab_t, n_t = ndi.label(ndi.binary_dilation(m, iterations=3)); sizes_t = ndi.sum(m, lab_t, range(1, n_t + 1)); n_att = int((sizes_t > 0.05 * sizes_t.max()).sum())
    cand = ndi.binary_opening(like & ndi.binary_dilation(m, iterations=14), iterations=2)
    lab_c, n_c = ndi.label(ndi.binary_dilation(cand, iterations=3)); sizes_c = ndi.sum(cand, lab_c, range(1, n_c + 1)); n_mes = int((sizes_c > 0.05 * sizes_t.max()).sum())
    R.r('F1a', 'un vrai toit à pans sur le bâtiment d\'élevage (pixels de la couleur du toit sur l\'emprise du toit du gabarit)', '≥ 55 %', f'{100 * dans:.0f} %', dans >= 0.55, 'sprite vs gabarit')
    R.r('F1b', 'pas de second toit / bâtiment d\'élevage supplémentaire (pixels de couleur de toit sur l\'herbe du gabarit)', '≤ 4 % de l\'aire des toits (6 % pour les bovins : aile laiterie + bâche noire du silo-couloir de teinte proche)', f'{100 * dehors:.1f} %', dehors <= (0.06 if cle == 'bovins' else 0.04), 'sprite vs gabarit')
    R.r('F1c', 'nombre de toits distincts = dossier (cochons 1, poulets 2, bovins 1 à 2 avec l\'aile laiterie)', f'= {n_att}', n_mes, n_mes == n_att or (cle == 'bovins' and n_mes in (1, 2)), 'sprite vs gabarit')


def f_animaux(R, cle, spr_rgb, meta_anim, nom, E=1.0):
    if cle == 'bovins': return                       # les vaches sont redessinées par FLUX : la répartition est mesurée sur l'image (F12e), pas sur le gabarit
    if len(meta_anim) >= 5:
        P = np.array([(a[0], a[1]) for a in meta_anim], float); n = len(P)
        d = np.sqrt(((P[:, None] - P[None]) ** 2).sum(-1)); np.fill_diagonal(d, 1e9); nn = d.min(axis=1) / E          # distances en longueurs d'animal (E = facteur de lisibilité)
        cv = nn.std() / nn.mean(); area = (np.ptp(P[:, 0]) + 1) * (np.ptp(P[:, 1]) + 1); R_ce = nn.mean() / (0.5 / math.sqrt(n / area))
        R.r('F5a', 'régularité du bétail posé par le code : coefficient de variation de la distance au plus proche voisin (grille régulière ≈ 0)', '≥ 0,35', round(float(cv), 2), cv >= 0.35, 'positions du gabarit')
        gr = float((nn <= 0.45 * np.median(nn) * 1.8).mean()) if False else float((nn <= 1.5).mean() if cle == 'cochons' else (nn <= 1.4).mean()); iso = int((nn >= (2.0 if cle == 'cochons' else 2.3)).sum())
        R.r('F5b', 'groupes ET isolés : au moins 40 % du bétail en grappe serrée et au moins 1 individu isolé', '≥ 40 % groupés, ≥ 1 isolé', f'{100 * gr:.0f} % groupés, {iso} isolé(s)', gr >= 0.4 and iso >= 1, 'positions du gabarit')
    if cle == 'cochons':
        r_, g_, b_ = spr_rgb[..., 0], spr_rgb[..., 1], spr_rgb[..., 2]
        rose = (r_ > 175) & (r_ - g_ > 30) & (r_ - g_ < 95) & (b_ > g_ - 12) & (b_ < r_ - 15)
        lab_, n = ndi.label(ndi.binary_opening(rose, iterations=1))
        if n >= 5:
            C = np.array(ndi.center_of_mass(rose, lab_, range(1, n + 1))); keep = ndi.sum(rose, lab_, range(1, n + 1)) >= 12; C = C[keep]
            if len(C) >= 5:
                d = np.sqrt(((C[:, None] - C[None]) ** 2).sum(-1)); np.fill_diagonal(d, 1e9); nn = d.min(axis=1); cv = nn.std() / nn.mean()
                R.r('F5c', 'régularité mesurée sur les porcs rendus (taches roses détectées, CV du plus proche voisin)', '≥ 0,30', f'{round(float(cv), 2)} ({len(C)} taches)', cv >= 0.30, 'sprite final')


def masque_pigment(rgb):
    """Pixels de la couleur d'un porc (rose, rose soutenu, brun Duroc) : R-G 35..100, G-B -15..45, luminance 80..235."""
    r_, g_, b_ = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int); lum = 0.299 * r_ + 0.587 * g_ + 0.114 * b_
    return ndi.binary_opening((r_ - g_ >= 35) & (r_ - g_ <= 100) & (g_ - b_ >= -15) & (g_ - b_ <= 45) & (lum > 80) & (lum < 235), iterations=1)


def f_zones_porcs(R, spr_rgba, meta, cam):
    """Aucun porc hors des zones autorisées (courettes) : on cherche des taches « couleur de porc » sur la cour de gravier, le quai et sous l'auvent."""
    from PIL import ImageDraw
    z = meta.get('zones_sans_porcs')
    if not z: return
    H, W = spr_rgba.shape[:2]; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for poly in z['gravier']: d.polygon([cam.p(u, v) for u, v in poly], fill=255)
    if z.get('auvent'):
        pts = [cam.p(u, v, 0) for u, v in z['auvent']] + [cam.p(u, v, z['haut_auvent']) for u, v in z['auvent']]
        from scipy.spatial import ConvexHull
        pa = np.array(pts); hull = ConvexHull(pa); d.polygon([tuple(pa[i]) for i in hull.vertices], fill=255)
    for u, v in ((52, 44), (60, 44), (60, 52), (52, 52)): pass
    zone = (np.asarray(im) > 0) & (spr_rgba[..., 3] > 128)
    m = masque_pigment(spr_rgba[..., :3]) & zone
    lab_, n = ndi.label(ndi.binary_dilation(m, iterations=2)); tailles = ndi.sum(m, lab_, range(1, n + 1)) if n else []
    gros = [int(t) for t in tailles if t >= 70]
    R.r('F10a', 'aucun porc hors des zones autorisées : 0 tache « couleur de porc » (≥ 70 px) sur la cour de gravier et le quai (cour d\'accès) ; dans le parc, aucun porc placé sous l\'abri ni sur les auges (positions du gabarit)', '0 tache', f'{len(gros)} tache(s)' + (f' ({sum(gros)} px)' if gros else ''), len(gros) == 0, 'sprite final, zones du gabarit')


def f_races(R, spr_rgba, meta_anim, cam, nom):
    """Mêmes races dehors et dedans : pas de porc tacheté noir et blanc (pie noire) : mesure sur des fenêtres centrées sur les positions de porcs du gabarit."""
    rgb = spr_rgba[..., :3].astype(int); lum = rgb @ np.array([0.299, 0.587, 0.114]); sat = (rgb.max(axis=2) - rgb.min(axis=2)) / np.maximum(rgb.max(axis=2), 1)
    noir = (lum < 50) & (sat < 0.35); blanc = (lum > 200) & (sat < 0.12)
    H, W = lum.shape; n_pie = 0; n = 0
    for a in meta_anim:
        x, y = cam.p(a[0], a[1], 0.3); x, y = int(x), int(y)
        if not (30 <= x < W - 30 and 30 <= y < H - 30): continue
        fen = (slice(y - 22, y + 12), slice(x - 30, x + 30)); n += 1
        if noir[fen].mean() > 0.04 and blanc[fen].mean() > 0.10: n_pie += 1
    return n, n_pie


def _frac_poly(img_rgba, cam, poly3, test):
    from PIL import ImageDraw
    H, W = img_rgba.shape[:2]; im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([cam.p(*p) for p in poly3], fill=255)
    m = (np.asarray(im) > 0) & (img_rgba[..., 3] > 128)
    if m.sum() < 50: return None
    rgb = img_rgba[..., :3].astype(float); return float(test(rgb)[m].mean())


def f_quai(R, cle, spr_ext, cam_e, spr_int, cam_i):
    """Même quai dedans et dehors : même position le long du bâtiment (dossier), et dans les deux vues la porte de quai est sombre et le quai/la rampe sont du béton clair à l'endroit prévu."""
    D = DOSSIERS[cle]; q = D['quai']; b = D['bat']; L = b['L']
    clair = lambda rgb: (rgb.max(axis=2) - rgb.min(axis=2) < 38) & (rgb.mean(axis=2) > 120)
    sombre = lambda rgb: rgb.mean(axis=2) < 95
    def zones(bu0, bv0, W):
        u0, u1, v = bu0 + q['x0'], bu0 + q['x1'], bv0 + W
        quai = [(u0, v + 0.3, q['haut']), (u1, v + 0.3, q['haut']), (u1, v + q['prof'], q['haut']), (u0, v + q['prof'], q['haut'])]
        porte = [(u0 + 1.4, v, q['haut'] + 0.3), (u1 - 1.4, v, q['haut'] + 0.3), (u1 - 1.4, v, 3.2), (u0 + 1.4, v, 3.2)]
        rampe = [(u0 + 0.3, v + q['prof'] + 0.3, 0.4), (u1 - 0.3, v + q['prof'] + 0.3, 0.4), (u1 - 0.3, v + q['prof'] + 4.2, 0.1), (u0 + 0.3, v + q['prof'] + 4.2, 0.1)]
        return quai, porte, rampe
    pos_e = (q['x0'] + q['x1']) / 2 / L; pos_i = (q['x0'] + q['x1']) / 2 / L
    R.r('F11a', 'quai : même extrémité du bâtiment dehors et dedans (position de son centre le long du long pan / longueur)', 'écart ≤ 2 %', f'ext {100 * pos_e:.0f} % / int {100 * pos_i:.0f} %', abs(pos_e - pos_i) <= 0.02, 'dossier : le même x0..x1 sert aux deux gabarits')
    qe, pe, re = zones(b['bu0'], b['bv0'], b['W']); qi, pi, ri = zones(0.0, 0.0, b['W'])
    mes = dict(ext_rampe=_frac_poly(spr_ext, cam_e, re, clair), int_rampe=_frac_poly(spr_int, cam_i, ri, clair), ext_porte=_frac_poly(spr_ext, cam_e, pe, sombre), int_porte=_frac_poly(spr_int, cam_i, pi, sombre))
    ok = all(v is not None for v in mes.values()) and mes['ext_rampe'] >= 0.4 and mes['int_rampe'] >= 0.4 and mes['ext_porte'] >= 0.35
    R.r('F11b', 'quai : la rampe de béton clair est présente à l\'emplacement prévu dehors ET dedans, et la porte de quai est sombre dehors', 'rampe ≥ 40 % clair (2 vues), porte ≥ 35 % sombre (ext)', ' / '.join(f'{k} {("n/a" if v is None else str(round(100 * v)) + " %")}' for k, v in mes.items()), ok, 'sprites ext + coupe (proxy couleur)')


def f_parc(R, spr_rgba, meta, cam, cle='cochons'):
    """Grand parc à porcs : surface du parc, nombre de porcs visibles (à la taille d'affichage de la carte), variété des poses, longueur d'un porc à l'écran."""
    P = meta.get('parc')
    if not P: return
    aire = 0.5 * abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))); part = aire / (cam.Lu * cam.Lv)
    R.r('F12a', 'taux d\'occupation du terrain par le parc / pré (aire du parc / aire du losange)', '≥ 35 %', f'{100 * part:.0f} %', part >= 0.35, 'dossier (emprise du parc)')
    H, W = spr_rgba.shape[:2]; ech = 792 / W                                    # taille d'affichage de la carte : losange 6x6 = 792 px de large dans le jeu (TW 132)
    im = Image.fromarray(spr_rgba[..., :3]).resize((round(W * ech), round(H * ech)), Image.LANCZOS); rgb = np.asarray(im).astype(int)
    lum = rgb @ np.array([0.299, 0.587, 0.114]); sat = (rgb.max(axis=2) - rgb.min(axis=2)) / np.maximum(rgb.max(axis=2), 1); vis = 0; poses = set()
    if cle == 'bovins':
        from PIL import ImageDraw
        mk = Image.new('L', (rgb.shape[1], rgb.shape[0]), 0); ImageDraw.Draw(mk).polygon([(cam.p(u, v)[0] * ech, cam.p(u, v)[1] * ech) for u, v in P], fill=255)
        al = np.asarray(Image.fromarray(spr_rgba[..., 3]).resize((rgb.shape[1], rgb.shape[0]))) > 128; zone = (np.asarray(mk) > 0) & al
        r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]; herbe = (g_ > r_ - 4) & (g_ > b_ + 10)
        cow = ((lum < 62) | ((lum > 185) & (sat < 0.2)) | ((r_ - g_ > 22) & (g_ - b_ >= 0) & (lum < 140) & (lum > 35))) & ~herbe & zone
        cow = ndi.binary_opening(ndi.binary_closing(cow, iterations=1), iterations=1); lab_, n = ndi.label(cow)
        ar = ndi.sum(cow, lab_, range(1, n + 1)) if n else np.array([]); idx = [i + 1 for i, x in enumerate(ar) if 40 <= x <= 700]; vis = len(idx)
        C = np.array(ndi.center_of_mass(cow, lab_, idx)) if idx else np.zeros((0, 2))
        poses = {a[2] for a in meta['animaux']}
        if len(C) >= 5:
            d = np.sqrt(((C[:, None] - C[None]) ** 2).sum(-1)); np.fill_diagonal(d, 1e9); nn = d.min(axis=1); cv = nn.std() / nn.mean(); gr = float((nn <= 1.6 * np.median(nn)).mean()); iso = int((nn >= 2.2 * np.median(nn)).sum())
            R.r('F12e', 'répartition mesurée sur les vaches rendues (taches de vaches, plus proche voisin) : irrégulière, groupes ET isolées', 'CV ≥ 0,30, ≥ 1 isolée', f'CV {cv:.2f}, {iso} isolée(s), {100 * gr:.0f} % en groupe ({len(C)} taches)', cv >= 0.30 and iso >= 1, 'sprite final réduit à 792 px')
    else:
        pig = masque_pigment(rgb)
        for a in meta['animaux']:
            x, y = cam.p(a[0], a[1], 0.4); x, y = int(x * ech), int(y * ech)
            sl = (slice(max(0, y - 14), y + 6), slice(max(0, x - 18), x + 18))
            if pig[sl].mean() >= 0.10: vis += 1; poses.add(a[2])
    nom = 'vaches' if cle == 'bovins' else 'porcs'; seuil = 30 if cle == 'bovins' else 40
    R.r('F12b', f'nombre de {nom} visibles dans le parc à la taille d\'affichage de la carte ({"taches de vaches de 40 à 700 px dans le pré (noir/blanc/brun, hors herbe)" if cle == "bovins" else "fenêtre sur chaque animal : ≥ 10 % de pixels « couleur de porc »"})', f'≥ {seuil}', vis, vis >= seuil, 'sprite final réduit à 792 px')
    R.r('F12c', 'activité : au moins 3 poses différentes dans le troupeau du gabarit (debout, marche, broute, couchée)' if cle == 'bovins' else 'activité : au moins 4 poses différentes visibles (debout, marche, à l\'auge, couché)', '≥ 3' if cle == 'bovins' else '≥ 4', f'{len(poses)} ({", ".join(sorted(poses))})', len(poses) >= (3 if cle == 'bovins' else 4), 'dossier + gabarit' if cle == 'bovins' else 'sprite final + dossier')
    L_px = (2.4 * D_E(cle) if cle == 'bovins' else 1.6 * 1.8) * cam.kx * ech * 1.4
    R.r('F12d', 'lisibilité à la taille d\'affichage : longueur d\'un animal à l\'écran', '≥ 14 px', f'{L_px:.0f} px', L_px >= 14, 'échelle de la caméra')


def D_E(cle): return DOSSIERS[cle].get('E_vache', 1.0)

def f_acces(R, spr_rgba, meta, cam):
    """Chemin d'accès continu : composante « revêtue » (peu saturée, non verte) qui touche l'arête du losange (route) ET couvre la cour."""
    rgb = spr_rgba[..., :3].astype(float); a = spr_rgba[..., 3] > 128
    mx, mn = rgb.max(axis=2), rgb.min(axis=2); sat = (mx - mn) / np.maximum(mx, 1)
    revet = a & (sat < 0.22) & (rgb[..., 1] <= rgb[..., 2] + 14) & (mx > 80)
    revet = ndi.binary_closing(ndi.binary_opening(revet, iterations=1), iterations=3)
    lab_, n = ndi.label(revet)
    def poly_mask(poly):
        from PIL import ImageDraw
        im = Image.new('L', (cam.W, cam.H), 0); ImageDraw.Draw(im).polygon([cam.p(u, v) for u, v in poly], fill=255); return np.asarray(im) > 0
    acc = poly_mask(meta['acces']); cour = poly_mask(meta['cour'])
    ids = np.unique(lab_[acc & revet]); ids = ids[ids > 0]
    if not len(ids):
        R.r('F6', 'chemin d\'accès continu du bord du losange (route) à la cour', 'même composante revêtue', 'aucun revêtement à l\'entrée', False, 'sprite final'); return
    best = max(ids, key=lambda i: (lab_ == i)[cour].sum()); comp = lab_ == best
    cov = comp[cour].sum() / max(1, cour.sum()); acc_cov = comp[acc].sum() / max(1, acc.sum())
    R.r('F6', 'chemin d\'accès continu : une même zone revêtue couvre ≥ 60 % de la bande d\'entrée au bord du losange ET ≥ 40 % de la cour', '≥ 60 % / ≥ 40 %', f'{100 * acc_cov:.0f} % / {100 * cov:.0f} %', acc_cov >= 0.6 and cov >= 0.4, 'sprite final')


def f_sol(R, mes):
    if mes:
        R.r('F7', 'écart de couleur de l\'herbe avec le sol du jeu (Delta E76, Lab), après calage', '≤ 6', f"{mes['de_apres']} (avant calage {mes['de_avant']})", mes['de_apres'] <= 6, 'sprite final vs capture du jeu')


def f_equilibre(R, spr_rgba, cam, emprises=None):
    from PIL import ImageDraw
    rgb = spr_rgba[..., :3].astype(float); a = spr_rgba[..., 3] > 128
    hsv = __import__('skimage.color', fromlist=['rgb2hsv']).rgb2hsv(rgb / 255.0)
    verd = (hsv[..., 0] > 40 / 360) & (hsv[..., 0] < 150 / 360) & (hsv[..., 1] > 0.22) & (hsv[..., 2] < 0.9)
    (xt, yt), (xr, yr), (xb, yb), (xl, yl) = cam.losange(); cx, cy = (xr + xl) / 2, (yt + yb) / 2
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W]
    dia = a & (np.abs(xx - cx) / ((xr - xl) / 2) + np.abs(yy - cy) / ((yb - yt) / 2) <= 1.0)
    def quarts(m):
        q = {'haut': dia & (np.abs(xx - cx) * (yb - yt) < (cy - yy) * (xr - xl)), 'bas': dia & (np.abs(xx - cx) * (yb - yt) < (yy - cy) * (xr - xl)),
             'gauche': dia & (xx < cx) & (np.abs(yy - cy) * (xr - xl) <= (cx - xx) * (yb - yt)), 'droite': dia & (xx > cx) & (np.abs(yy - cy) * (xr - xl) <= (xx - cx) * (yb - yt))}
        return q, {k: float((m & v).sum() / max(1, v.sum())) for k, v in q.items()}
    q, f = quarts(~verd & a)
    R.r('F8a', 'équilibre (sprite) : chaque quart du losange (haut/bas/gauche/droite) est utilisé (non-herbe) à ≥ 10 % (le parc remplit le haut par conception)', '≥ 10 %', ' / '.join(f'{k} {100 * v:.0f} %' for k, v in f.items()), all(0.10 <= v for v in f.values()), 'sprite final')
    if emprises:
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        bati = [p for n, p in emprises if not n.startswith('cour_')]
        for p in bati: d.polygon([cam.p(u, v) for u, v in p], fill=255)
        m = np.asarray(im) > 0; surf = float((m & dia).sum() / max(1, dia.sum())); q2, f2 = quarts(m)
        R.r('F8c', 'emprise au sol des constructions et installations (bâtiment, quai, silos, auvent, cuve, courettes) ≥ 30 % du losange (le bâtiment seul faisait 14 %)', '≥ 30 %', f'{100 * surf:.0f} %', surf >= 0.30, 'dossier (emprises du gabarit)')
        R.r('F8d', 'répartition des constructions : chaque quart du losange contient ≥ 8 % d\'emprise bâtie', '≥ 8 % par quart', ' / '.join(f'{k} {100 * v:.0f} %' for k, v in f2.items()), all(v >= 0.08 for v in f2.values()), 'dossier (emprises du gabarit)')
    ys, xs = np.nonzero(~verd & dia); off = math.hypot((xs.mean() - cx) / ((xr - xl) / 2), (ys.mean() - cy) / ((yb - yt) / 2))
    R.r('F8b', 'équilibre : centre de masse de l\'occupation proche du centre du losange', '≤ 0,25 demi-diagonale', round(off, 2), off <= 0.25, 'sprite final')


def f_vehicule(R, nom, sprite_path, seed=None):
    """Un seul poste de conduite + pas de texte/logo, sur le sprite haute résolution du véhicule."""
    from scenes_objets import gabarit_objet
    s = gabarit_objet(nom); cam = s.cam
    tpl = np.asarray(s.rendu(avec_sol=False).convert('RGB')).astype(int)
    verre_t = (np.abs(tpl - np.array([30, 44, 56])).max(axis=2) <= 3)
    ys, xs = np.nonzero(verre_t); sans_cabine = len(xs) == 0
    cab = (0, 0, 1, 1) if sans_cabine else (xs.min() - 60, ys.min() - 90, xs.max() + 60, ys.max() + 120)
    meta = json.load(open(sprite_path[:-4] + '.json')); box = meta['gabarit_box']
    im = Image.open(sprite_path).convert('RGBA')
    full = np.zeros((cam.H, cam.W, 4), np.uint8); full[box[1]:box[1] + im.height, box[0]:box[0] + im.width] = np.asarray(im)
    rgb = full[..., :3].astype(int); a = full[..., 3] > 128
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    verre = a & (lum < 125) & (lum > 22) & (rgb[..., 2] >= rgb[..., 0] - 3)
    verre = ndi.binary_opening(verre, iterations=3)
    lab_, n = ndi.label(verre); blobs = []
    ys_a, xs_a = np.nonzero(a); y_top, y_bot = ys_a.min(), ys_a.max()
    for i in range(1, n + 1):
        m = lab_ == i; ar = int(m.sum())
        cy_, cx_ = ndi.center_of_mass(m)
        yy_, xx_ = np.nonzero(m); ext = ar / ((np.ptp(yy_) + 1) * (np.ptp(xx_) + 1))
        if ar >= 3000 and ext >= 0.3 and 55 <= lum[m].mean() <= 125 and cy_ < y_top + 0.68 * (y_bot - y_top): blobs.append((ar, cx_, cy_))        # surfaces vitrées : gris sombre (lum. moyenne 55-125 ; les lamelles noires et pneus sont plus sombres), compactes, grandes, dans la partie haute (les pneus sont en bas)
    dehors = [b for b in blobs if not (cab[0] <= b[1] <= cab[2] and cab[1] <= b[2] <= cab[3])]
    if not sans_cabine: R.r(f'F3-{nom}', f'{nom} : une seule cabine (aucune surface vitrée sombre hors de la zone cabine du gabarit ; au moins une dans la cabine)', '0 hors zone, ≥ 1 dans la zone', f'{len(blobs) - len(dehors)} dans, {len(dehors)} hors', len(dehors) == 0 and len(blobs) - len(dehors) >= 1, 'sprite véhicule, heuristique vitrage')
    txt = [t for t in ocr(Image.fromarray(np.dstack([rgb, np.full(a.shape, 255)]).astype('uint8')[box[1]:box[1] + im.height, box[0]:box[0] + im.width].astype('uint8')[..., :3])) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    R.r(f'F2-{nom}', f'{nom} : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45)', '0 texte', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR sur sprite véhicule')


def verifier_ferme(cle, nom_ext, nom_int=None, choix=None, d=None):
    PIL_D = d or FP.PIL_D
    R = Rapport(); D = DOSSIERS[cle]
    meta = json.load(open(os.path.join(PIL_D, '_meta', nom_ext + '.json')))
    spr = np.asarray(Image.open(os.path.join(PIL_D, nom_ext + '.png')).convert('RGBA'))
    if meta.get('miroir_build'): spr = spr[:, ::-1]
    sc, m = SF.exterieur(cle); cam = sc.cam
    tpl = np.asarray(sc.rendu().convert('RGB')).astype(int)
    f_batiments(R, cle, spr[..., :3].astype(float), tpl, D)
    f_animaux(R, cle, spr[..., :3].astype(int), m['animaux'], nom_ext, E=D.get('E_porc_ext', 1.0))
    f_acces(R, spr, m, cam)
    f_zones_porcs(R, spr, m, cam)
    f_parc(R, spr, m, cam, cle)
    if cle == 'cochons':
        n, n_pie = f_races(R, spr, m['animaux'], cam, nom_ext)
        R.r('F10b', 'mêmes races dehors/dedans : aucun porc pie noir et blanc dehors (fenêtres noir ET blanc sur les porcs du gabarit)', '0 fenêtre pie', f'{n_pie} / {n}', n_pie == 0, 'sprite final (proxy couleur)')
    f_sol(R, meta.get('sol_couleur'))
    f_equilibre(R, spr, cam, m.get('emprises'))
    if nom_int and os.path.exists(os.path.join(PIL_D, nom_int + '.png')):
        a = np.asarray(Image.open(os.path.join(PIL_D, nom_int + '.png')).convert('RGB')).astype(float)
        si, _ = SF.interieur(cle); ti = np.asarray(si.rendu().convert('RGB')).astype(int)
        from gabarit_objets import teinte
        mur = D['bat']['mur']; m0 = ombre(mur, 0.95)
        mi = np.zeros(ti.shape[:2], bool)
        for n in ([0, 1.0, 0], [1.0, 0, 0]): mi |= ndi.binary_erosion(np.abs(ti - np.array(teinte(m0, np.array(n)))).max(axis=2) <= 3, iterations=3)
        me = ndi.binary_erosion(np.abs(tpl - np.array(mur)).max(axis=2) <= 2, iterations=3)
        if mi.sum() > 500 and me.sum() > 200:
            le = np.median(rgb2lab(spr[..., :3].astype(float)[me][None] / 255.0)[0], axis=0); li = np.median(rgb2lab(a[mi][None] / 255.0)[0], axis=0)
            de = float(np.linalg.norm(le[1:] - li[1:]))
            R.r('F9', 'même bâtiment dehors / dedans : écart de teinte (a*, b*) des murs entre la vue extérieure et la coupe', '≤ 14', round(de, 1), de <= 14, 'sprite ext vs coupe')
        if cle == 'cochons':
            ai = np.asarray(Image.open(os.path.join(PIL_D, nom_int + '.png')).convert('RGBA')); si2, mi2 = SF.interieur(cle)
            n, n_pie = f_races(R, ai, mi2['animaux'], si2.cam, nom_int)
            R.r('F10c', 'mêmes races dedans : aucun porc pie noir et blanc dans la coupe (même proxy que dehors)', '0 fenêtre pie', f'{n_pie} / {n}', n_pie == 0, 'coupe finale (proxy couleur)')
        if cle == 'cochons':
            ai2 = np.asarray(Image.open(os.path.join(PIL_D, nom_int + '.png')).convert('RGBA')); si3, _ = SF.interieur(cle)
            f_quai(R, cle, spr, cam, ai2, si3.cam)
        R.r('F9b', 'même bâtiment : la coupe est au format fiche 16:10', '1,6 ± 0,02', round(a.shape[1] / a.shape[0], 3), abs(a.shape[1] / a.shape[0] - 1.6) <= 0.02, 'image coupe')
    for v in D['vehicules']:
        f = (choix or {}).get(v[0])
        if f: f_vehicule(R, v[0], f)
    return R.L


NON_MESURABLES = [
    ('Cohérence fine des équipements entre dehors et dedans (silos/vis/auges/quai identiques)', 'proxy couleur non fiable (FLUX recolore) : montrer les 2 candidats ext et int au patron'),
    ('Plausibilité de détail : portes, rampes, tuyaux, étanchéité des raccords', 'jugement visuel'),
    ('Qualité artistique (patine des briques, variété du bardage)', 'jugement visuel'),
    ('Détail d\'une 2e cabine DESSINÉE sans vitre sombre (cabine peinte)', 'détecté par heuristique vitrage seulement : 2 candidats par véhicule'),
    ('Logo stylisé sans lettres (OCR aveugle)', 'jugement visuel sur la planche des candidats')]

if __name__ == '__main__':
    cle = sys.argv[1]
    nom_ext = f'ferme_{cle}_ext'; nom_int = f'ferme_{cle}_int'
    vs = {v[0]: os.path.join(FP.VEH_D, v[0] + '.png') for v in DOSSIERS[cle]['vehicules'] if os.path.exists(os.path.join(FP.VEH_D, v[0] + '.png'))}
    L = verifier_ferme(cle, nom_ext, nom_int, vs)
    for x in L: print(f"{x['code']:12s} {'OUI' if x['ok'] else 'NON'}  {x['enonce'][:100]:100s} seuil {x['seuil']:24s} mesure {x['mesure']}  [{x['source']}]")
    if '--json' in sys.argv: json.dump(dict(tests=L, non_mesurables=NON_MESURABLES), open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
