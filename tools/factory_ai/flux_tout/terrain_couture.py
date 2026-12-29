#!/usr/bin/env python3
"""TERRAIN : stratégie anti-coutures. Les tuiles du jeu sont des losanges de 396 px (x1) / 792 px (x2) posés côte à côte dans un ordre aléatoire de variantes :
deux tuiles voisines sortent donc de deux rendus FLUX INDÉPENDANTS. Un FLUX rendu seul ne garantit aucun raccord. Quatre stratégies, toutes mesurées par `ratio_coutures` :

  A  direct              la sortie FLUX coupée au losange du gabarit (référence : attendu mauvais sur les routes, à vérifier sur l'herbe)
  C  transfert de détails (recommandé, sans FLUX supplémentaire) : basses fréquences (couleur, ombre, bords, marquages) = celles de la tuile Blender d'origine, déjà raccordable ;
                          hautes fréquences (grain, brins, fissures, joints) = celles de FLUX. Le raccord est celui du gabarit par construction.
  D  C + bande de bord   sur 24 px le long des arêtes du losange, retour progressif à la tuile Blender (au cas où le grain FLUX trancherait sur les voisines non traitées)
  B  texture continue    (sols stochastiques : herbe, terre, gravier, béton) FLUX produit UNE grande texture vue de dessus (plat, 1024 x 1024) rendue continue par `rendre_continue` (décalage d'une demi-image + fondu),
                          puis Blender la plaque sur les losanges (détails, marquages, ombres restent calculés par Blender) : raccord parfait par construction ; c'est la voie de repli si C montre un réseau visible.

    python3 terrain_couture.py test                       # test synthétique sans FLUX : mosaïque de tuiles Blender existantes + « faux FLUX » dégradé, ratio des coutures avant / après
    python3 terrain_couture.py mosaique <dossier_final> <prefixe ex. ta_herbe_> <sortie.png>   # mosaïque 4 x 4 des tuiles FLUX finales + ratio de coutures
    python3 terrain_couture.py harmoniser <gab_alpha.png> <sortie_flux.png> <sortie_finale.png> [--methode C|D]"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HF_SIGMA = 10.0           # coupure basses / hautes fréquences, px à 792 px de large (proportionnelle à la largeur)
BANDE = 24                # bande de retour à la tuile d'origine (méthode D), px à 792


def _charge(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(float)


def transfert_details(orig_rgba, flux_rgb, sigma=None, gain_hf=1.0):
    """C : sortie = BF(orig) + gain * HF(flux) ; BF = flou gaussien (sigma), calculé dans le losange seulement (normalisé par le masque : pas de halo au bord). Alpha = celui de l'original."""
    o = orig_rgba[..., :3]; a = orig_rgba[..., 3] / 255.0; f = flux_rgb.astype(float)
    sigma = sigma or HF_SIGMA * o.shape[1] / 792.0; m = (a > 0.5).astype(float)
    den = np.maximum(ndi.gaussian_filter(m, sigma), 1e-4)[..., None]
    blur = lambda x: np.stack([ndi.gaussian_filter(x[..., c] * m, sigma) for c in range(3)], -1) / den
    out = blur(o) + gain_hf * (f - blur(f))
    out = np.where(m[..., None] > 0, out, o)
    return np.dstack([np.clip(out, 0, 255), orig_rgba[..., 3]])


def bande_bord(orig_rgba, sortie_rgba, largeur=None):
    """D : fondu progressif vers la tuile d'origine sur `largeur` px à partir de l'arête du losange (poids 1 à l'arête, 0 à `largeur`)."""
    a = orig_rgba[..., 3] > 127; largeur = largeur or BANDE * orig_rgba.shape[1] / 792.0
    d = ndi.distance_transform_edt(a); w = np.clip(1 - d / largeur, 0, 1); w = (w * w * (3 - 2 * w))[..., None]
    out = sortie_rgba.copy(); out[..., :3] = orig_rgba[..., :3] * w + sortie_rgba[..., :3] * (1 - w); out[..., 3] = orig_rgba[..., 3]
    return out


def harmoniser(gab_alpha, flux_png, methode='C'):
    o = _charge(gab_alpha); f = np.asarray(Image.open(flux_png).convert('RGB').resize((o.shape[1], o.shape[0]), Image.LANCZOS))
    if methode == 'A':
        out = np.dstack([f.astype(float), o[..., 3]])
    else:
        out = transfert_details(o, f)
        if methode == 'D': out = bande_bord(o, out)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA')


def contexte_mosaique(tuile_rgba, voisines=()):
    """Image d'entrée FLUX d'une tuile de SOL : la tuile au centre, entourée de ses 8 voisines (autres variantes de la famille, sinon elle-même) qui remplissent TOUT le cadre.
    Constat du pilote : donné seul sur fond gris, un losange d'herbe est pris pour un objet (FLUX lui invente un socle et une bordure de dalles) ; avec le contexte le cadre est plein de sol, il n'y a plus de bord à inventer.
    Seul le losange central est ensuite gardé (alpha du gabarit). Renvoie un RGB (cadre de la tuile)."""
    t = tuile_rgba; H, W = t.shape[:2]; L = W * 792 / 800.0 if W == 800 else W; h2 = L / 4
    cv = np.full((H, W, 3), 205.0); vois = list(voisines) or [t]
    offs = [(-L, 0), (L, 0), (0, -2 * h2), (0, 2 * h2), (-L / 2, -h2), (L / 2, -h2), (-L / 2, h2), (L / 2, h2)]
    for k, (dx, dy) in enumerate(offs + [(0, 0)]):
        s = t if (dx, dy) == (0, 0) else vois[k % len(vois)]
        ox, oy = int(round(dx)), int(round(dy)); a = s[..., 3:4] / 255.0
        y0, y1, x0, x1 = max(0, oy), min(H, H + oy), max(0, ox), min(W, W + ox)
        if y1 <= y0 or x1 <= x0: continue
        src = s[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; al = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        cv[y0:y1, x0:x1] = src[..., :3] * al + cv[y0:y1, x0:x1] * (1 - al)
    return cv


# ------------------------------------------------------------------------------------------------------------------------------ mesure des coutures
def mosaique(tuiles, n=4, graine=0, larg=None):
    """n x n tuiles losanges (RGBA, même taille) posées comme le jeu : x = (i - j) * L/2, y = (i + j) * L/4, tirage aléatoire des variantes. Renvoie (RGBA, positions)."""
    rng = np.random.RandomState(graine); L = larg or tuiles[0].shape[1]; Ht = L // 2
    W, H = (2 * n) * L // 2 + L // 2, (2 * n) * Ht // 2 + Ht // 2 + 4
    cv = np.zeros((H, W, 4), float); pos = {}
    for s in range(2 * n - 1):                     # ordre de profondeur : i + j croissant
        for i in range(n):
            j = s - i
            if not (0 <= j < n): continue
            t = tuiles[rng.randint(len(tuiles))]; x = int((i - j) * L / 2 + (n - 1) * L / 2); y = int((i + j) * Ht / 2)
            a = t[..., 3:4] / 255.0; reg = cv[y:y + t.shape[0], x:x + t.shape[1]]; h_, w_ = reg.shape[:2]
            reg[..., :3] = t[:h_, :w_, :3] * a[:h_, :w_] + reg[..., :3] * (1 - a[:h_, :w_]); reg[..., 3] = np.maximum(reg[..., 3], t[:h_, :w_, 3]); pos[(i, j)] = (x, y)
    return cv, pos


def ratio_coutures(tuiles, n=4, graine=0, d=7):
    """Mesure du saut de couleur à travers les arêtes partagées, rapportée au saut de référence à l'intérieur d'une tuile (même distance) :
    ratio ~ 1 : raccord invisible ; ratio >= 1,5 : couture visible. Retourne (ratio, saut_couture_dE, saut_interne_dE)."""
    from controle_geometrie import srgb_lab
    cv, pos = mosaique(tuiles, n, graine); L = tuiles[0].shape[1]; Ht = L // 2
    lab = srgb_lab(cv[..., :3]); lab = ndi.uniform_filter(lab, size=(9, 9, 1)); sauts = []; internes = []
    pts = np.linspace(0.12, 0.88, 28)
    for (i, j), (x, y) in pos.items():
        for (di, dj, p0, p1) in ((1, 0, (L / 2, Ht), (L, Ht / 2)), (0, 1, (0, Ht / 2), (L / 2, Ht))):       # arêtes basse-droite et basse-gauche du losange
            if (i + di, j + dj) not in pos: continue
            (ax, ay), (bx, by) = p0, p1; nx, ny = (1.0, 1.0) if di == 1 else (-1.0, 1.0)
            nn = np.hypot(nx, ny / 1.0); nx, ny = nx / nn, ny / nn
            for t in pts:
                px, py = x + ax + (bx - ax) * t, y + ay + (by - ay) * t
                u = (int(round(py - ny * d)), int(round(px - nx * d))); v = (int(round(py + ny * d)), int(round(px + nx * d)))
                if cv[u[0], u[1], 3] > 250 and cv[v[0], v[1], 3] > 250: sauts.append(np.linalg.norm(lab[u] - lab[v]))
            for t in pts:                                                  # référence : deux points à 2d l'un de l'autre, parallèlement à la normale, à l'intérieur de la tuile
                px, py = x + L / 2 + (t - 0.5) * L * 0.35, y + Ht / 2 + (t - 0.5) * Ht * 0.35
                u = (int(round(py - ny * d)), int(round(px - nx * d))); v = (int(round(py + ny * d)), int(round(px + nx * d)))
                if cv[u[0], u[1], 3] > 250 and cv[v[0], v[1], 3] > 250: internes.append(np.linalg.norm(lab[u] - lab[v]))
    s, i_ = float(np.mean(sauts)), float(np.mean(internes))
    return round(s / max(i_, 1e-6), 3), round(s, 2), round(i_, 2)


# ------------------------------------------------------------------------------------------------------------------------------ voie B : texture continue
def rendre_continue(img, largeur_fondu=0.18):
    """Rend une image carrée vue de dessus CONTINUE (tuilable) : décalage d'une demi-image (les anciens bords passent au centre), puis fondu du centre croisé avec l'image d'origine
    (qui, elle, est continue au centre) par un poids en cloche. Sans FLUX : le raffinage éventuel d'un joint résiduel se fait par une 2e passe FLUX en mode édition sur l'image décalée."""
    a = np.asarray(img.convert('RGB')).astype(float); H, W = a.shape[:2]
    dec = np.roll(np.roll(a, H // 2, axis=0), W // 2, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]; wy = np.clip(np.abs(yy - H / 2) / (largeur_fondu * H), 0, 1); wx = np.clip(np.abs(xx - W / 2) / (largeur_fondu * W), 0, 1)
    w = (1 - (1 - wy) * (1 - wx))[..., None]; w = w * w * (3 - 2 * w)                  # 1 au centre des joints (loin de la croix), 0 sur la croix des anciens bords
    out = dec * w + a * (1 - w)
    return Image.fromarray(np.clip(np.roll(np.roll(out, -H // 2, axis=0), -W // 2, axis=1), 0, 255).astype(np.uint8))   # remis dans le repère d'origine : bords opposés assortis


def test_synthetique():
    """Sans FLUX : tuiles d'herbe et de route Blender existantes. « Faux FLUX » = tuile dégradée (teinte, contraste, grain, léger décalage de motif) pour mimer un rendu indépendant."""
    base = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'wall-street-empire', 'assets', 'terrain_aaa'))
    res = {}
    for fam, noms in (('herbe', [f'ta_herbe_{k}.webp' for k in range(6)]), ('route_droite_ne', [f'ta_route_droite_ne_{k}.webp' for k in range(6)])):
        orig = [_charge(os.path.join(base, n)) for n in noms if os.path.exists(os.path.join(base, n))]
        if not orig: continue
        rng = np.random.RandomState(5); faux = []
        for k, o in enumerate(orig):
            g = np.dstack([o[..., :3] * [1.0 + 0.08 * rng.randn(), 1.0 + 0.08 * rng.randn(), 1.0 + 0.08 * rng.randn()] + 6 * rng.randn() + 12 * ndi.gaussian_filter(rng.randn(*o.shape[:2]), 1.2)[..., None], o[..., 3]])
            faux.append(np.clip(g, 0, 255))
        res[fam] = dict(blender_reference=ratio_coutures(orig)[0], A_direct=ratio_coutures(faux)[0])
        for m in ('C', 'D'):
            h = []
            for o, f in zip(orig, faux):
                out = transfert_details(o, f[..., :3])
                if m == 'D': out = bande_bord(o, out)
                h.append(out)
            res[fam][m] = ratio_coutures(h)[0]
    print(json.dumps(res, indent=1, ensure_ascii=False)); return res


def cmd_mosaique(dossier, prefixe, sortie, n=4):
    """Mosaïque n x n des tuiles `<prefixe>*.png` d'un dossier (final/) + ratio de coutures ; à comparer au ratio des tuiles Blender d'origine (même prefixe dans le dossier du dépôt)."""
    fs = sorted(f for f in os.listdir(dossier) if f.startswith(prefixe) and f.endswith('.png'))
    if len(fs) < 2: print('il faut au moins 2 tuiles', prefixe, 'dans', dossier, '(lancer `run --ids ta_herbe_0,ta_herbe_1,ta_herbe_2`)'); return
    tuiles = [_charge(os.path.join(dossier, f)) for f in fs]; r = ratio_coutures(tuiles, n)
    cv, _ = mosaique(tuiles, n); bg = np.full(cv.shape[:2] + (3,), 205.0); a = cv[..., 3:4] / 255.0
    Image.fromarray((cv[..., :3] * a + bg * (1 - a)).clip(0, 255).astype(np.uint8)).save(sortie)
    print(f'{len(fs)} tuiles ; ratio de coutures {r[0]} (saut de couture {r[1]} dE, saut interne {r[2]} dE) ; ~1 = invisible, >= 1,5 = visible ; image : {sortie}')


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 1 and sys.argv[1] == 'test': test_synthetique()
    elif len(sys.argv) > 4 and sys.argv[1] == 'harmoniser':
        m = sys.argv[sys.argv.index('--methode') + 1] if '--methode' in sys.argv else 'C'
        harmoniser(sys.argv[2], sys.argv[3], m).save(sys.argv[4])
    elif len(sys.argv) > 4 and sys.argv[1] == 'mosaique': cmd_mosaique(sys.argv[2], sys.argv[3], sys.argv[4])
    else: print(__doc__)
