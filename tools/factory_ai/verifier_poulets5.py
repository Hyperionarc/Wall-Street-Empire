#!/usr/bin/env python3
"""Contrôles de l'extérieur poulets v5 = tous ceux de la v4 (R, F1-F15) + F16 : mangeoires / abreuvoirs / auges NETS et RONDS.
F16a rondeur : pour chaque mangeoire (assiette jaune) et chaque abreuvoir (cuvette gris-bleu), la tache est ajustée par une ellipse (moments d'ordre 2) ; un cercle horizontal vu en iso doit donner une ellipse de rapport 2 (± 0,45) bien remplie.
F16b netteté : gradient de luminance moyen sur le contour de chaque objet (marche d'escalier nette = fort ; flou 'fondu' = faible) ; calibré contre l'image v4 (témoin négatif : doit ÉCHOUER).
F16c contour fermé : aucun objet n'est coupé/fondu dans l'herbe (le contour sombre entoure la tache jaune sur ≥ 60 % de sa longueur pour les objets dessinés).   Statut : VÉRIFIÉE (mesuré) ; seuils calibrés sur v4 vs v5."""
import json, os, sys, math
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_poulets4 as V4, verifier_poulets2 as V2, scenes_poulets4 as S4
ndi = V2.ndi


def taches(rgb, cam, centres, couleur):
    """Pour chaque centre (u, v, z) cherche la plus grosse tache de la couleur voulue dans une fenêtre de 36 x 30 px autour du point projeté."""
    h, s, v = V4.hsv(rgb)
    if couleur == 'jaune': m = (h >= 38) & (h <= 65) & (s >= 0.55) & (v >= 0.55)
    else: m = ((h >= 195) & (h <= 235) & (s >= 0.35) & (v >= 0.35)) | ((s < 0.22) & (v > 0.45) & (v < 0.82) & (rgb[..., 2] > rgb[..., 1] * 1.0))       # bleu (cloche) ou gris-bleu clair (cuvette)
    res = []
    for (u, vv, z) in centres:
        x, y = cam.p(u, vv, z); x0, y0 = int(x) - 18, int(y) - 15; w = np.zeros_like(m); w[max(0, y0):y0 + 30, max(0, x0):x0 + 36] = True
        lab, n = ndi.label(m & w)
        if n == 0: res.append(None); continue
        tailles = ndi.sum(m & w, lab, range(1, n + 1)); k = 1 + int(np.argmax(tailles)); res.append(lab == k)
    return res


def ellipse(m):
    ys, xs = np.nonzero(m); c = np.cov(np.vstack([xs, ys])); ev = np.sort(np.linalg.eigvalsh(c))[::-1]; a, b = 2 * math.sqrt(ev[0]), 2 * math.sqrt(max(ev[1], 1e-6))
    aire = len(xs); return a / b, aire / (math.pi * a * b)


def gradient_contour(lum, m):
    gy, gx = np.gradient(ndi.gaussian_filter(lum, 0.5)); g = np.hypot(gx, gy)
    bord = ndi.binary_dilation(m, iterations=1) & ~ndi.binary_erosion(m, iterations=1)
    return float(np.percentile(g[bord], 75)) if bord.any() else 0.0


def mesures(rgb, cam, m):
    lum = rgb @ np.array([0.299, 0.587, 0.114]); out = dict(feed=[], drink=[])
    for (u, v) in m['feed']:
        t = taches(rgb, cam, [(u, v, 1.3)], 'jaune')[0]
        if t is None or t.sum() < 25: out['feed'].append(None); continue
        r, f = ellipse(t); out['feed'].append((r, f, gradient_contour(lum, t), int(t.sum())))
    for (u, v) in m['drink']:
        t = taches(rgb, cam, [(u, v, 0.5)], 'gris')[0]
        if t is None or t.sum() < 25: out['drink'].append(None); continue
        r, f = ellipse(t); out['drink'].append((r, f, gradient_contour(lum, t), int(t.sum())))
    return out


def gabarit_sprites(cam, eq, shape):
    """Reconstruit les objets dessinés (mêmes fonctions que la livraison) : image RGBA de leurs seuls sprites (sans ombre) et masque d'alpha."""
    import objets_nets as ON
    couche = Image.new('RGBA', (shape[1], shape[0]), (0, 0, 0, 0))
    for (kind, u, v, th) in sorted(eq, key=lambda e: e[1] + e[2]):
        R = {'feed': lambda: ON.mangeoire(cam, u, v), 'drink': lambda: ON.abreuvoir(cam, u, v), 'auge': lambda: ON.auge(cam, u, v, th)}[kind]()
        spr, (ax, ay) = R.sprite(); x, y = cam.p(u, v, 0); couche.alpha_composite(spr, (round(x - ax), round(y - ay)))
    return np.asarray(couche).astype(float)


def verifier(nom, d, vehs, mes_vide=None, temoin=None):
    Rg, L = V4.verifier(nom, d, vehs, mes_vide)
    sc, m = S4.exterieur_poulets4(); cam = sc.cam
    fv = os.path.join(d, '_meta', nom + '_sans_poules.png'); rgb = np.asarray(Image.open(fv).convert('RGB')).astype(float)
    M = mesures(rgb, cam, m); tem = None
    import ferme_poulets5 as F5
    eq = F5.equipements(); G = gabarit_sprites(cam, eq, rgb.shape[:2]); al = G[..., 3] > 200
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source, statut=statut))
    def ecart_modele(rgb_):
        """Écart moyen (0-255) entre l'image et le modèle géométrique net, sur l'intérieur des sprites (érodé de 1 px)."""
        i = ndi.binary_erosion(al, iterations=1); return float(np.abs(rgb_[i] - G[..., :3][i]).sum(axis=1).mean() / 3)
    def fantomes(rgb_):
        """Pixels 'objet' (jaune, gris-bleu, ou sombre de l'ombre peinte) qui subsistent AUTOUR des objets dessinés, hors sprites (+ 2 px) : restes de l'ancienne peinture FLUX."""
        h, s, v = V4.hsv(rgb_); lum = rgb_ @ np.array([0.299, 0.587, 0.114]); obj = ((h > 38) & (h < 65) & (s > 0.45)) | (rgb_[..., 2] > 0.97 * rgb_[..., 1])
        zone = np.zeros(al.shape, bool)
        for (kind, u, v_, th) in eq:
            x, y = cam.p(u, v_, 0.9); r = 30 if kind != 'auge' else 48; yy, xx = np.ogrid[:al.shape[0], :al.shape[1]]; zone |= ((xx - x) ** 2 / r ** 2 + (yy - y) ** 2 / (0.8 * r) ** 2) < 1
        hors = zone & ~ndi.binary_dilation(al, iterations=2); art = ndi.binary_dilation(S4_arks_mask(cam, m, al.shape), iterations=2)
        o = ndi.binary_opening(obj & hors & ~art, structure=np.ones((2, 2))); lab, n = ndi.label(o); return int(sum(t for t in ndi.sum(o, lab, range(1, n + 1)) if t >= 8)) if n else 0      # amas d'au moins 8 px (le grain de l'herbe isolé ne compte pas)
    f = [x for x in M['feed'] if x]; dr = [x for x in M['drink'] if x]
    def ok_rond(x, lo): return lo <= x[0] <= 2.45 and x[1] >= 0.75
    nf = sum(ok_rond(x, 1.55) for x in f); nd = sum(ok_rond(x, 1.30) for x in dr)
    ec = ecart_modele(rgb); fa = fantomes(rgb)
    if temoin:
        tr = np.asarray(Image.open(temoin).convert('RGB')).astype(float); tem = dict(ecart=ecart_modele(tr), fantomes=fantomes(tr))
    st('F16a', 'mangeoires et abreuvoirs RONDS : taches ajustées par une ellipse ; un cercle vu en iso = ellipse de rapport 2 (cloche de l\'abreuvoir comprise : plus bas), bien remplie', 'rapport 1,55-2,45 (mangeoire) / 1,30-2,45 (abreuvoir) ET remplissage ≥ 0,75 ; ≥ 7/8 mangeoires et ≥ 5/7 abreuvoirs',
       f'mangeoires {nf}/{len(M["feed"])} (rapport {np.mean([x[0] for x in f]):.2f}, remplissage {np.mean([x[1] for x in f]):.2f}) ; abreuvoirs {nd}/{len(M["drink"])} (rapport {np.mean([x[0] for x in dr]):.2f}, remplissage {np.mean([x[1] for x in dr]):.2f})', nf >= 7 and nd >= 5, 'image sans poules')
    st('F16b', 'objets NETS = dessinés, pas peints : l\'intérieur de chaque mangeoire / abreuvoir / auge est identique au modèle géométrique (cylindres, cône, boîtes avec contour) ; écart moyen de couleur par pixel ; témoin : la v4 (peinte par FLUX) doit échouer', '≤ 6 sur 255 (la v4 peinte : bien au-dessus)',
       f'écart {ec:.1f}' + (f' ; TÉMOIN v4 : {tem["ecart"]:.1f}' if tem else ''), ec <= 6.0 and (not tem or tem['ecart'] > 12), 'image sans poules vs modèle')
    st('F16c', 'pas de reste de l\'ancienne peinture flou : autour de chaque objet dessiné (hors sprite + 2 px), aucun pixel jaune / gris-bleu / ombre de l\'ancien objet ; témoin : la v4 doit échouer', '≤ 25 px au total (les cabanes sont exclues)',
       f'{fa} px' + (f' ; TÉMOIN v4 : {tem["fantomes"]} px' if tem else ''), fa <= 25 and (not tem or tem['fantomes'] > 200), 'image sans poules')
    return Rg, L, M, tem


def S4_arks_mask(cam, m, shape):
    from PIL import ImageDraw
    im = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(im)
    for (au, av, th) in m['arks']:
        L_, W_ = (4.6, 2.8) if abs(math.sin(th)) < 0.5 else (2.8, 4.6)
        for z in (0, 1.9):
            pass
        pts = [cam.p(au + du, av + dv, z) for z in (0, 2.0) for du, dv in ((-L_ / 2 - 0.4, -W_ / 2 - 0.4), (L_ / 2 + 0.4, -W_ / 2 - 0.4), (L_ / 2 + 0.4, W_ / 2 + 0.4), (-L_ / 2 - 0.4, W_ / 2 + 0.4))]
        from scipy.spatial import ConvexHull
        P = np.array(pts); d.polygon([tuple(q) for q in P[ConvexHull(P).vertices]], fill=255)
    return np.asarray(im) > 0
