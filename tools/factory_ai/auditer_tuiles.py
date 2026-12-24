#!/usr/bin/env python3
"""auditer_tuiles.py : outil d'audit d'image (Pillow + numpy seulement, pas de GPU, quelques secondes).

Usage :
    python3 tools/factory_ai/auditer_tuiles.py IMAGE.png --sortie DOSSIER [--tuile 512] [--grille 4x4]
                                                 [--zoom 2] [--cible rose|brun|aucune]
                                                 [--zone x0,y0,x1,y1 [--cible-zone noir|rose|brun]]   (repartition F+3)

Produit dans DOSSIER :
    tuiles/tuile_L{ligne}_C{col}.png      tuiles a 100 % (recouvrement 25 %), fond gris neutre
    tuiles/tuile_L{ligne}_C{col}_x{z}.png meme tuile agrandie (lecture a l'oeil)
    planche_controle.png                  vue d'ensemble : grille des tuiles + detecteurs
    detecteurs.json                       toutes les mesures (VERIFIE = mesure, pas jugement)
    rapport_modele.md                     modele de rapport a remplir (une case par tuile)
    crops/                                crops zoomes des alertes (blobs suspects, doublons, zones molles)

REGLE D'HONNETETE : chaque ligne du rapport est etiquetee
    [MESURE]     chiffre calcule par ce script, reproductible
    [HYPOTHESE]  alerte automatique qui DOIT etre confirmee a l'oeil sur la tuile
    [OEIL]       jugement humain/agent apres lecture de la tuile
Les detecteurs trouvent des candidats, jamais des verdicts. Un detecteur muet ne prouve rien :
la lecture de chaque tuile reste obligatoire (voir PROTOCOLE_AUDIT.md).
"""
import argparse
import colorsys
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

FOND = (226, 226, 226)  # fond neutre pour les zones transparentes


# --------------------------------------------------------------------------- utilitaires
def charge(chemin):
    im = Image.open(chemin).convert("RGBA")
    a = np.asarray(im)
    alpha = a[..., 3]
    if alpha.min() == 255:  # pas de transparence : tout est opaque
        masque = np.ones(alpha.shape, bool)
    else:
        masque = alpha > 8
    return im, masque


def sur_fond(im, fond=FOND):
    bg = Image.new("RGBA", im.size, fond + (255,))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def lum(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return 0.299 * r + 0.587 * g + 0.114 * b


def laplacien(g):
    p = np.pad(g, 1, mode="edge")
    return 4 * g - p[:-2, 1:-1] - p[2:, 1:-1] - p[1:-1, :-2] - p[1:-1, 2:]


def dilate(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1)
        m = m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
    return m


def erode(m, n=1):
    return ~dilate(~m, n)


def etiquette(m):
    """composantes connexes 4-voisinage par runs + union-find (sans scipy). Renvoie (labels, n)."""
    H, W = m.shape
    lab = np.zeros((H, W), np.int32)
    parent = [0]

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    prev = []  # runs de la ligne precedente : (x0, x1, id)
    for y in range(H):
        row = m[y]
        d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        starts = np.nonzero(d == 1)[0]
        ends = np.nonzero(d == -1)[0]
        cur = []
        j = 0
        for s, e in zip(starts, ends):
            ident = None
            while j < len(prev) and prev[j][1] <= s:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] < e:
                if ident is None:
                    ident = prev[k][2]
                else:
                    union(ident, prev[k][2])
                k += 1
            if ident is None:
                parent.append(len(parent))
                ident = len(parent) - 1
            cur.append((s, e, ident))
            lab[y, s:e] = ident
        prev = cur
    # aplatit
    racines = np.array([find(i) for i in range(len(parent))])
    uniq = np.unique(racines[1:]) if len(parent) > 1 else np.array([], int)
    remap = np.zeros(len(parent), np.int32)
    for i, r in enumerate(uniq, 1):
        remap[racines == r] = i
    return remap[lab], len(uniq)


def solidite(blob):
    """aire / aire de l'enveloppe convexe (1 = convexe ; < 0.8 = forme creuse/fusionnee)."""
    ys, xs = np.nonzero(blob)
    if len(ys) < 20:
        return 1.0
    pts = set()
    for y in np.unique(ys):
        xr = xs[ys == y]
        pts.add((int(xr.min()), int(y)))
        pts.add((int(xr.max()) + 1, int(y)))
        pts.add((int(xr.min()), int(y) + 1))
        pts.add((int(xr.max()) + 1, int(y) + 1))
    pts = sorted(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    bas = []
    for p in pts:
        while len(bas) >= 2 and cross(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    haut = []
    for p in reversed(pts):
        while len(haut) >= 2 and cross(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    h = bas[:-1] + haut[:-1]
    aire = 0.0
    for i in range(len(h)):
        x1, y1 = h[i]
        x2, y2 = h[(i + 1) % len(h)]
        aire += x1 * y2 - x2 * y1
    aire = abs(aire) / 2
    return float(min(1.0, blob.sum() / aire)) if aire > 0 else 1.0


def hsv_arr(rgb):
    x = rgb.astype(np.float32) / 255.0
    mx = x.max(-1)
    mn = x.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    nz = d > 1e-6
    rm = nz & (mx == r)
    gm = nz & (mx == g) & ~rm
    bm = nz & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = ((b - r)[gm] / d[gm]) + 2
    h[bm] = ((r - g)[bm] / d[bm]) + 4
    h = h / 6.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


# --------------------------------------------------------------------------- tuiles
def positions(n, t, grille=None):
    """positions de depart d'un decoupage de n pixels en tuiles de t pixels, recouvrement >= 25 %."""
    if n <= t:
        return [0]
    k = grille if grille else int(math.ceil((n - t) / (t * 0.75))) + 1
    k = max(k, 2)
    return [int(round(i * (n - t) / (k - 1))) for i in range(k)]


def decoupe(rgb_img, tuile, grille, zoom, dossier, bbox, masque=None):
    os.makedirs(dossier, exist_ok=True)
    x0, y0, x1, y1 = bbox
    W, H = x1 - x0, y1 - y0
    gc, gl = (None, None)
    if grille:
        gc, gl = grille
    xs = positions(W, tuile, gc)
    ys = positions(H, tuile, gl)
    liste = []
    for i, yy in enumerate(ys):
        for j, xx in enumerate(xs):
            box = (x0 + xx, y0 + yy, x0 + min(xx + tuile, W), y0 + min(yy + tuile, H))
            t = rgb_img.crop(box)
            nom = "tuile_L%d_C%d" % (i + 1, j + 1)
            t.save(os.path.join(dossier, nom + ".png"))
            if zoom > 1:
                t.resize((t.width * zoom, t.height * zoom), Image.LANCZOS).save(os.path.join(dossier, "%s_x%d.png" % (nom, zoom)))
            pct = round(float(masque[box[1]:box[3], box[0]:box[2]].mean() * 100), 1) if masque is not None else 100.0
            liste.append({"nom": nom, "ligne": i + 1, "col": j + 1, "box": list(map(int, box)), "opaque_pct": pct})
    return liste


# --------------------------------------------------------------------------- detecteurs
def d_bord_alpha(im, masque):
    """[MESURE] part de pixels de bord a alpha 'dur' (0/255) : > 97 % = bord en escalier / decoupe grossiere."""
    a = np.asarray(im)[..., 3]
    if a.min() == 255:
        return {"applicable": False, "note": "image sans transparence"}
    bord = masque & ~erode(masque, 1)
    bord2 = dilate(bord, 1) & dilate(~masque, 2)
    zone = (a > 0) & (a < 255)
    n_bord = int((dilate(~masque, 1) & masque).sum() + (dilate(masque, 1) & ~masque).sum())
    n_mou = int(zone.sum())
    part = n_mou / max(n_bord, 1)
    return {"applicable": True, "pixels_alpha_partiel": n_mou, "pixels_de_bord": n_bord,
            "ratio_bord_adouci": round(part, 3),
            "alerte": bool(part < 0.25),
            "lecture": "bord adouci (anti-alias) si ratio > 0.25 ; sinon bord en escalier probable [HYPOTHESE]"}


def d_pente(rgb, masque):
    """[MESURE] part de l'energie de contours alignee sur la pente 2:1 (+-26.57 deg) ; histogramme des angles."""
    g = lum(rgb.astype(np.float32))
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    mag = np.hypot(gx, gy)
    seuil = np.percentile(mag[masque], 90)
    f = (mag > max(seuil, 12)) & masque
    # direction du CONTOUR = perpendiculaire au gradient
    ang = (np.degrees(np.arctan2(gy[f], gx[f])) + 90.0) % 180.0
    w = mag[f]
    ang = np.where(ang > 90, ang - 180, ang)  # -90..90
    cibles = {"pente +26.57 (2:1 descendante vers la droite en ecran: -26.57)": 26.565, "pente -26.57": -26.565,
              "horizontale 0": 0.0, "verticale 90": 90.0}
    total = w.sum() + 1e-9
    res = {}
    for n, c in cibles.items():
        d = np.abs(ang - c)
        if c == 90.0:
            d = np.minimum(np.abs(ang - 90), np.abs(ang + 90))
        res[n] = round(float(w[d <= 3.0].sum() / total), 3)
    hist, _ = np.histogram(ang, bins=36, range=(-90, 90), weights=w)
    return {"part_energie_contours": res,
            "somme_2_pentes_2_1": round(res["pente +26.57 (2:1 descendante vers la droite en ecran: -26.57)"] + res["pente -26.57"], 3),
            "histogramme_angles_5deg": [round(float(h / total), 3) for h in hist],
            "lecture": "a l'oeil : les arretes du sol iso doivent suivre +-26.57 deg ; une somme basse (< 0.15) avec beaucoup de contours = geometrie suspecte [HYPOTHESE]"}


def d_mou(rgb, masque, bloc=48):
    """[MESURE] variance du Laplacien par bloc ; blocs mous = faible variance MAIS contours alentour (pas un aplat naturel)."""
    g = lum(rgb.astype(np.float32))
    L = laplacien(g)
    H, W = g.shape
    res = []
    for y in range(0, H - bloc + 1, bloc // 2):
        for x in range(0, W - bloc + 1, bloc // 2):
            m = masque[y:y + bloc, x:x + bloc]
            if m.mean() < 0.9:
                continue
            v = float(L[y:y + bloc, x:x + bloc].var())
            # contraste local large (un bloc doux au milieu de contours = flou ; un aplat a contraste nul = sol propre)
            sd = float(g[y:y + bloc, x:x + bloc].std())
            res.append((x, y, v, sd))
    if not res:
        return {"blocs": [], "mediane_var_laplacien": 0}
    vs = np.array([r[2] for r in res])
    sds = np.array([r[3] for r in res])
    med = float(np.median(vs))
    flous = [r for r in res if r[2] < max(med * 0.12, 1.5) and r[3] > 18]  # peu de grain mais du contraste = degrade lisse
    flous.sort(key=lambda r: -r[3])
    return {"bloc_px": bloc, "mediane_var_laplacien": round(med, 1), "p10": round(float(np.percentile(vs, 10)), 1),
            "n_blocs_mous": len(flous),
            "blocs": [{"x": int(r[0]), "y": int(r[1]), "var_lap": round(r[2], 1), "ecart_type_lum": round(r[3], 1)} for r in flous[:40]],
            "lecture": "[HYPOTHESE] bloc avec contraste (ecart-type > 18) mais Laplacien < 12 % de la mediane = zone floue/lissee ; confirmer a l'oeil"}


def masque_cible(rgb, cible):
    h, s, v = hsv_arr(rgb)
    if cible == "rose":  # peau de porc claire : teinte rose/rouge, peu saturee, claire
        return ((h > 0.93) | (h < 0.045)) & (s > 0.10) & (s < 0.55) & (v > 0.55)
    if cible == "brun":
        return (h > 0.02) & (h < 0.11) & (s > 0.25) & (s < 0.85) & (v > 0.18) & (v < 0.55)
    return np.zeros(h.shape, bool)


def d_blobs(rgb, masque, cible, dossier_crops, nom):
    """[MESURE] composantes connexes de couleur 'animal' ; pour chacune : aire, solidite, texture interne, taches sombres.
    Signale : fusionnes (aire >> mediane ou solidite basse), jambon (rose lisse sans detail), minuscules."""
    if cible == "aucune":
        return {"applicable": False}
    m = masque_cible(rgb, cible) & masque
    m = erode(dilate(m, 1), 1)  # ferme les trous
    m = dilate(erode(m, 1), 1)  # retire le bruit
    lab, n = etiquette(m)
    g = lum(rgb.astype(np.float32))
    L = laplacien(g)
    blobs = []
    for i in range(1, n + 1):
        b = lab == i
        a = int(b.sum())
        if a < 250:
            continue
        ys, xs = np.nonzero(b)
        interieur = erode(b, 2)
        if interieur.sum() < 30:
            interieur = b
        tex = float(g[interieur].std())
        lv = float(L[interieur].var())
        moyl = float(g[interieur].mean())
        sombre = (g < moyl - 55) & dilate(interieur, 1) & interieur
        ns, _ = etiquette(sombre) if sombre.any() else (None, 0)
        # petites taches sombres compactes (yeux, narines, ombres internes)
        sol = solidite(b)
        blobs.append({"id": i, "x0": int(xs.min()), "y0": int(ys.min()), "x1": int(xs.max()) + 1, "y1": int(ys.max()) + 1,
                      "aire": a, "solidite": round(sol, 3), "texture_ecart_type": round(tex, 1),
                      "var_laplacien_interne": round(lv, 1), "taches_sombres_internes": int(_)})
    if not blobs:
        return {"applicable": True, "cible": cible, "n_blobs": 0, "aire_mediane": 0, "texture_mediane": 0.0, "blobs": [], "suspects": [], "lecture": "[MESURE] aucun blob de la couleur cible (normal pour une image sans animal rose, ou animaux hors masque)"}
    aires = np.array([b["aire"] for b in blobs])
    med = float(np.median(aires))
    tex_med = float(np.median([b["texture_ecart_type"] for b in blobs]))
    for b in blobs:
        alertes = []
        if b["aire"] > 1.7 * med:
            alertes.append("FUSION? aire %.1fx la mediane" % (b["aire"] / med))
        if b["solidite"] < 0.70 and b["aire"] > 0.8 * med:
            alertes.append("FORME CREUSE/FUSIONNEE? solidite %.2f" % b["solidite"])
        if b["aire"] > 0.6 * med and b["texture_ecart_type"] < 0.55 * tex_med and b["solidite"] > 0.85:
            alertes.append("JAMBON? rose lisse sans detail (texture %.1f vs mediane %.1f)" % (b["texture_ecart_type"], tex_med))
        if b["aire"] > 0.5 * med and b["taches_sombres_internes"] == 0:
            alertes.append("sans tache sombre interne (oeil/oreille/narine absents ?)")
        b["alertes"] = alertes
    suspects = [b for b in blobs if any(a.startswith(("FUSION", "FORME", "JAMBON")) for a in b["alertes"])]
    os.makedirs(dossier_crops, exist_ok=True)
    full = Image.fromarray(rgb)
    for b in suspects[:30]:
        pad = 24
        box = (max(b["x0"] - pad, 0), max(b["y0"] - pad, 0), min(b["x1"] + pad, rgb.shape[1]), min(b["y1"] + pad, rgb.shape[0]))
        c = full.crop(box)
        z = max(1, int(256 // max(c.width, c.height)))
        c = c.resize((c.width * max(z, 2), c.height * max(z, 2)), Image.LANCZOS)
        c.save(os.path.join(dossier_crops, "%s_blob%03d.png" % (nom, b["id"])))
        b["crop"] = "%s_blob%03d.png" % (nom, b["id"])
    return {"applicable": True, "cible": cible, "n_blobs": len(blobs), "aire_mediane": med, "texture_mediane": round(tex_med, 1),
            "blobs": blobs, "suspects": [b["id"] for b in suspects],
            "lecture": "[HYPOTHESE] blobs suspects a confirmer sur crop ; peau rose seulement (animaux sombres/tachetes invisibles pour ce masque) ; les barrieres/rails qui cachent une partie d'un animal donnent des faux positifs de solidite"}


def _hash_fenetres(g8, w=10):
    """hash polynomial (uint64, debordement voulu) de chaque fenetre w x w d'une image uint8 ; renvoie tableau (H-w+1, W-w+1)."""
    H, W = g8.shape
    h = np.zeros((H - w + 1, W - w + 1), np.uint64)
    P = np.uint64(1099511628211)
    coef = np.uint64(1)
    g = g8.astype(np.uint64) + np.uint64(1)
    with np.errstate(over="ignore"):
        for i in range(w):
            for j in range(w):
                h += g[i:H - w + 1 + i, j:W - w + 1 + j] * coef
                coef = coef * P + np.uint64(j + 7)
    return h


def d_doublons(rgb, masque, w=10, min_votes=40, dmin=24):
    """[MESURE] copies EXACTES de pixels (fenetres 10x10 identiques au bit pres, non plates) repetees avec le meme decalage,
    a l'endroit ou en MIROIR horizontal. Un sprite colle deux fois sans retouche (meme echelle, memes pixels) sort ici avec
    des centaines de votes. NE VOIT PAS une copie redimensionnee, recoloree ou fondue (ombre/alpha) : mesure fiable,
    sensibilite limitee. Voir aussi d_doublons_approx (correlation, beaucoup de faux positifs, non appelee par defaut)."""
    g8 = lum(rgb.astype(np.float32)).round().astype(np.uint8)
    H, W = g8.shape

    def non_plat(h):
        mx = np.zeros(h.shape, np.uint8)
        mn = np.full(h.shape, 255, np.uint8)
        for i in range(0, w, 3):
            for j in range(0, w, 3):
                sub = g8[i:H - w + 1 + i, j:W - w + 1 + j]
                mx = np.maximum(mx, sub)
                mn = np.minimum(mn, sub)
        return (mx.astype(int) - mn.astype(int)) > 40

    ho = _hash_fenetres(g8, w)
    ok = non_plat(ho)
    yo, xo = np.nonzero(ok)
    hvo = ho[yo, xo]
    res = []
    # --- identique : groupes de hash egaux dans l'image
    ordre = np.argsort(hvo, kind="stable")
    hv, yy, xx = hvo[ordre], yo[ordre], xo[ordre]
    _, debut, nb = np.unique(hv, return_index=True, return_counts=True)
    sel = (nb >= 2) & (nb <= 8)
    votes = {}
    for d0, n in zip(debut[sel], nb[sel]):
        for t in range(1, n):
            a, b = d0, d0 + t
            dx, dy = int(xx[b] - xx[a]), int(yy[b] - yy[a])
            if math.hypot(dx, dy) < dmin:
                continue
            if dy < 0 or (dy == 0 and dx < 0):
                dx, dy = -dx, -dy
                a, b = b, a
            votes.setdefault((dx, dy), []).append((int(xx[a]), int(yy[a]), int(xx[b]), int(yy[b])))
    groupes = [("identique", votes)]
    # --- miroir : fenetre de l'image == fenetre MIROIR d'ailleurs
    hf = _hash_fenetres(np.ascontiguousarray(g8[:, ::-1]), w)
    # on ne garde que les fenetres de l'image miroir dont la version droite est non plate
    ok_f = ok[:, ::-1]  # ok_f[y, xf] = fenetre originale (W-w-xf) non plate
    yf, xf = np.nonzero(ok_f)
    hvf = hf[yf, xf]
    o2 = np.argsort(hvo, kind="stable")
    hs_sorted = hvo[o2]
    left = np.searchsorted(hs_sorted, hvf, "left")
    right = np.searchsorted(hs_sorted, hvf, "right")
    vm = {}
    for kf in np.nonzero((right - left >= 1) & (right - left <= 8))[0]:
        x2, y2 = int(W - w - xf[kf]), int(yf[kf])  # position reelle de la fenetre dont le miroir...
        for q in o2[left[kf]:right[kf]]:
            x1, y1 = int(xo[q]), int(yo[q])
            if abs(x1 - x2) < dmin and abs(y1 - y2) < dmin:
                continue
            if (x1, y1) > (x2, y2):
                continue
            vm.setdefault((x1 + x2, y1 - y2), []).append((x1, y1, x2, y2))
    groupes.append(("miroir", vm))
    for mode, votes in groupes:
        for k, lst in sorted(votes.items(), key=lambda kv: -len(kv[1])):
            if len(lst) < min_votes:
                break
            A = (min(t[0] for t in lst), min(t[1] for t in lst), max(t[0] for t in lst) + w, max(t[1] for t in lst) + w)
            B = (min(t[2] for t in lst), min(t[3] for t in lst), max(t[2] for t in lst) + w, max(t[3] for t in lst) + w)
            res.append({"type": mode, "votes": len(lst), "zone_A": [int(v) for v in A], "zone_B": [int(v) for v in B], "decalage_ou_cle": list(k)})
            if len(res) >= 20:
                break
    return {"methode": "copie exacte de pixels (hash de fenetres 10x10)", "doublons": res[:12],
            "lecture": "[MESURE] chaque ligne = deux zones dont les pixels sont identiques au bit pres (ou en miroir) : un sprite reutilise sans retouche. Aucune ligne ne prouve l'absence de doublons redimensionnes/recolores : [OEIL] obligatoire"}


def d_doublons_approx(rgb, masque, patch=32, pas=4, seuil=0.965, min_votes=14, quant=8):
    """[MESURE] patches de texture quasi identiques (correlation normalisee) repetes avec le MEME decalage (copie exacte
    de sprite) ou en MIROIR. Vote par decalage. Candidats seulement : un doublon identique est un sprite reutilise."""
    g = lum(rgb.astype(np.float32))
    H, W = g.shape
    pts, vec = [], []
    s = 8  # descripteur 8x8
    for y in range(0, H - patch, pas):
        for x in range(0, W - patch, pas):
            if masque[y:y + patch, x:x + patch].mean() < 0.95:
                continue
            p = g[y:y + patch, x:x + patch]
            if p.std() < 14:  # aplat : ignore
                continue
            q = p.reshape(s, patch // s, s, patch // s).mean((1, 3))
            # retire le plan (degrade lineaire) : sinon tous les degrades lisses se ressemblent
            yy, xx = np.mgrid[0:s, 0:s]
            Amat = np.stack([xx.ravel(), yy.ravel(), np.ones(s * s)], 1).astype(np.float32)
            coef, *_ = np.linalg.lstsq(Amat, q.ravel(), rcond=None)
            q = q.ravel() - Amat @ coef
            if q.std() < 5:
                continue
            # rejette les motifs lineaires (une arete droite se 'retrouve' partout le long d'elle-meme)
            q2 = q.reshape(s, s)
            gxx, gyy = np.diff(q2, axis=1)[:-1, :], np.diff(q2, axis=0)[:, :-1]
            T = np.array([[(gxx * gxx).sum(), (gxx * gyy).sum()], [(gxx * gyy).sum(), (gyy * gyy).sum()]])
            ev = np.linalg.eigvalsh(T)
            if ev[0] < 0.12 * ev[1]:
                continue
            pts.append((x, y))
            vec.append(q.ravel())
    if len(pts) < 10:
        return {"n_patches": len(pts), "doublons": []}
    V = np.array(vec, np.float32)
    V -= V.mean(1, keepdims=True)
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-6
    # miroir horizontal du descripteur
    Vm = V.reshape(-1, s, s)[:, :, ::-1].reshape(len(V), -1)
    P = np.array(pts)
    res = {}
    for mode, B in (("identique", V), ("miroir", Vm)):
        votes = {}
        for i0 in range(0, len(V), 600):
            S = V[i0:i0 + 600] @ B.T
            ii, jj = np.nonzero(S > seuil)
            for a, b in zip(ii + i0, jj):
                if a >= b and mode == "identique":
                    continue
                dx, dy = P[b] - P[a]
                if mode == "identique" and math.hypot(dx, dy) < patch * 1.2:
                    continue
                if mode == "miroir":
                    if abs(P[b][0] - P[a][0]) < patch * 1.2 and abs(dy) < patch:
                        continue
                    k = (int(round((P[a][0] + P[b][0]) / quant)), int(round(dy / quant)))
                else:
                    k = (int(round(dx / quant)), int(round(dy / quant)))
                votes.setdefault(k, []).append((int(a), int(b)))
        res[mode] = votes
    sortie = []
    for mode, votes in res.items():
        # vote lisse : on additionne les 9 cases voisines (les grilles de patchs ne tombent pas pile sur la copie)
        def lisse(k):
            out = []
            for ddx in (-1, 0, 1):
                for ddy in (-1, 0, 1):
                    out += votes.get((k[0] + ddx, k[1] + ddy), [])
            return out
        score = {k: len(lisse(k)) for k in votes}
        pris = []
        for k in sorted(score, key=lambda kk: -score[kk]):
            if score[k] < min_votes:
                break
            if any(abs(k[0] - q[0]) <= 2 and abs(k[1] - q[1]) <= 2 for q in pris):
                continue
            pris.append(k)
            lst = lisse(k)
            A = (int(min(P[a][0] for a, b in lst)), int(min(P[a][1] for a, b in lst)), int(max(P[a][0] for a, b in lst) + patch), int(max(P[a][1] for a, b in lst) + patch))
            B_ = (int(min(P[b][0] for a, b in lst)), int(min(P[b][1] for a, b in lst)), int(max(P[b][0] for a, b in lst) + patch), int(max(P[b][1] for a, b in lst) + patch))
            # une zone de plus de 220 px = structure repetee (rails, cloisons), pas un sprite : ecartee
            if max(A[2] - A[0], A[3] - A[1], B_[2] - B_[0], B_[3] - B_[1]) > 220:
                continue
            sortie.append({"type": mode, "votes": score[k], "zone_A": A, "zone_B": B_, "decalage_ou_cle": list(k)})
            if len(sortie) >= 25:
                break
    # fusionne les groupes dont la zone A (ou B) se recouvre fortement avec une zone deja retenue
    def iou(p, q):
        ix = max(0, min(p[2], q[2]) - max(p[0], q[0]))
        iy = max(0, min(p[3], q[3]) - max(p[1], q[1]))
        i = ix * iy
        u = (p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - i
        return i / u if u else 0

    gardes = []
    for s_ in sortie:
        if any(g_["type"] == s_["type"] and (iou(g_["zone_A"], s_["zone_A"]) > 0.4 or iou(g_["zone_B"], s_["zone_B"]) > 0.4 or iou(g_["zone_A"], s_["zone_B"]) > 0.4 and iou(g_["zone_B"], s_["zone_A"]) > 0.4) for g_ in gardes):
            continue
        gardes.append(s_)
    return {"n_patches": len(pts), "doublons": gardes[:12],
            "lecture": "[HYPOTHESE] zones A et B = meme sprite recopie (identique ou miroir). Des rails/clotures reguliers donnent des faux positifs : verifier sur crop"}


# --------------------------------------------------------------------------- sorties
def crops_doublons(full, dbl, dossier, nom):
    os.makedirs(dossier, exist_ok=True)
    for k, d in enumerate(dbl.get("doublons", [])):
        A, B = d["zone_A"], d["zone_B"]
        ca, cb = full.crop(A), full.crop(B)
        h = max(ca.height, cb.height)
        z = max(2, 300 // max(h, 1))
        ca, cb = ca.resize((ca.width * z, ca.height * z), Image.LANCZOS), cb.resize((cb.width * z, cb.height * z), Image.LANCZOS)
        out = Image.new("RGB", (ca.width + cb.width + 12, max(ca.height, cb.height)), (255, 255, 255))
        out.paste(ca, (0, 0))
        out.paste(cb, (ca.width + 12, 0))
        f = "%s_doublon%02d_%s.png" % (nom, k + 1, d["type"])
        out.save(os.path.join(dossier, f))
        d["crop"] = f


def planche(full, tuiles, det, chemin):
    im = full.copy()
    d = ImageDraw.Draw(im)
    for t in tuiles:
        d.rectangle(t["box"], outline=(0, 120, 255), width=1)
        d.text((t["box"][0] + 4, t["box"][1] + 3), "%s" % t["nom"].replace("tuile_", ""), fill=(0, 60, 200))
    for b in (det["blobs"].get("blobs") or []):
        col = (255, 0, 0) if b["id"] in det["blobs"]["suspects"] else (0, 170, 0)
        d.rectangle((b["x0"], b["y0"], b["x1"], b["y1"]), outline=col, width=1)
    for b in det["mou"].get("blocs", [])[:20]:
        d.rectangle((b["x"], b["y"], b["x"] + det["mou"]["bloc_px"], b["y"] + det["mou"]["bloc_px"]), outline=(255, 140, 0), width=1)
    for k in det["doublons"].get("doublons", []):
        d.rectangle(k["zone_A"], outline=(200, 0, 200), width=2)
        d.rectangle(k["zone_B"], outline=(200, 0, 200), width=2)
    im.save(chemin)


# --------------------------------------------------------------------------- detecteurs F+ (coherence fonctionnelle et vie)
def _moy_anneau(mask, rgb, lab, i, n=10):
    """pixels RGB de l'anneau (n px autour) de la composante i, hors composante."""
    b = lab == i
    ring = dilate(b, n) & ~dilate(b, 1)
    return rgb[ring]


def d_palette(rgb, masque, fen=256, pas=64, min_px=450):
    """Regle 'pas d'arc-en-ciel' (F+8) : fenetre glissante fen x fen ; une famille de teinte compte si elle y a >= min_px pixels
    satures (S > 0.45, V > 0.35). [HYPOTHESE] ARC-EN-CIEL si une fenetre contient >= 5 familles sur 6
    (rouge, orange, jaune, vert, bleu, violet). Mesure sur poulets int : v4 (goulottes arc-en-ciel) 5-6 familles dans la meilleure fenetre,
    v5 (calibreuse neutre) moins. Limites : herbe saturee (verts) et mangeoires colorees d'une meme logique = faux positifs possibles."""
    h, s, v = hsv_arr(rgb)
    sat = (s > 0.45) & (v > 0.35) & masque
    fam = {"rouge": ((h >= 0.96) | (h < 0.03)), "orange": (h >= 0.03) & (h < 0.10), "jaune": (h >= 0.10) & (h < 0.19),
           "vert": (h >= 0.19) & (h < 0.45), "bleu": (h >= 0.50) & (h < 0.72), "violet": (h >= 0.72) & (h < 0.96)}
    H, W = sat.shape
    # images integrales par famille
    ints = {}
    for nom, f in fam.items():
        a = (sat & f).astype(np.int32)
        ints[nom] = np.pad(a.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    best = (0, None, None)
    for y in range(0, max(H - fen, 0) + 1, pas):
        for x in range(0, max(W - fen, 0) + 1, pas):
            y1, x1 = min(y + fen, H), min(x + fen, W)
            comp = {nom: int(I[y1, x1] - I[y, x1] - I[y1, x] + I[y, x]) for nom, I in ints.items()}
            n = sum(1 for c in comp.values() if c >= min_px)
            if n > best[0]:
                best = (n, (x, y, x1, y1), comp)
    return {"applicable": True, "fenetre": fen, "min_px": min_px, "familles_max_dans_une_fenetre": best[0],
            "fenetre_max": best[1], "px_par_famille_fenetre_max": best[2], "alerte_arc_en_ciel": best[0] >= 5,
            "lecture": "[HYPOTHESE] >= 5 familles de teinte saturees dans une fenetre de %d px = risque d'arc-en-ciel ; confirmer a l'oeil" % fen}


def d_repartition(rgb, masque, zone, cible="noir", points=None):
    """F+3 : repartition des animaux dans une zone (x0,y0,x1,y1). Masque 'noir' (vaches noires et blanches),
    'rose', 'brun'. Centroides de composantes (aire >= 60 px apres fermeture). Mesure : occupation d'une grille 3x3,
    secteurs angulaires (8, ellipse iso : dy*2) autour du centre de la zone, part des 2 secteurs opposes les plus peuples.
    [HYPOTHESE] GRAPPES si >= 6 animaux et (>= 70 % dans 2 secteurs opposes, ou <= 3 secteurs occupes sur 8, ou >= 5 cellules 3x3 vides sur 9)."""
    x0, y0, x1, y1 = zone
    sub = rgb[y0:y1, x0:x1]
    mk = masque[y0:y1, x0:x1]
    if points:  # centres releves a l'oeil par l'auditeur (un par animal) : plus fiable que le masque couleur
        P0 = np.array(points, float)
        pts = [(float(a), float(b), 0) for a, b in P0]
        cible = "points releves a l'oeil"
        lab, n = None, 0
    elif cible == "noir":
        h, s, v = hsv_arr(sub)
        m = (v < 0.24) & (s < 0.6) & mk
    else:
        m = masque_cible(sub, cible) & mk
    if not points:
        m = erode(dilate(m, 3), 1)
        lab, n = etiquette(m)
        pts = []
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            if len(xs) >= 60:
                pts.append((float(xs.mean()) + x0, float(ys.mean()) + y0, len(xs)))
    if len(pts) < 3:
        return {"applicable": True, "n_animaux": len(pts), "lecture": "[MESURE] trop peu de composantes pour juger la repartition"}
    P = np.array([(p[0], p[1]) for p in pts])
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    ang = np.arctan2((P[:, 1] - cy) * 2.0, P[:, 0] - cx)
    sect = ((ang + np.pi) / (2 * np.pi) * 8).astype(int) % 8
    cnt = np.bincount(sect, minlength=8)
    paires = [cnt[k] + cnt[k + 4] for k in range(4)]
    # grille 3x3
    gx = np.clip(((P[:, 0] - x0) / max(x1 - x0, 1) * 3).astype(int), 0, 2)
    gy = np.clip(((P[:, 1] - y0) / max(y1 - y0, 1) * 3).astype(int), 0, 2)
    occ = np.zeros((3, 3), int)
    for a, b in zip(gx, gy):
        occ[b, a] += 1
    n_ = len(pts)
    part2 = max(paires) / float(n_)
    alertes = []
    if n_ >= 6 and part2 >= 0.70:
        alertes.append("GRAPPES : %.0f %% des composantes dans 2 secteurs opposes" % (part2 * 100))
    if n_ >= 6 and int((cnt > 0).sum()) <= 3:
        alertes.append("GRAPPES : seulement %d secteurs angulaires sur 8 occupes" % int((cnt > 0).sum()))
    if n_ >= 6 and int((occ == 0).sum()) >= 5:
        alertes.append("VIDES : %d cellules sur 9 de la grille 3x3 sans animal" % int((occ == 0).sum()))
    lignes_ext = (occ[0].sum() + occ[2].sum()) / float(n_)
    cols_ext = (occ[:, 0].sum() + occ[:, 2].sum()) / float(n_)
    if n_ >= 6 and lignes_ext >= 0.85 and occ[1].sum() == 0:
        alertes.append("CONCENTRES haut et bas : %.0f %% des animaux dans les bandes haute et basse, bande centrale vide" % (lignes_ext * 100))
    if n_ >= 6 and cols_ext >= 0.85 and occ[:, 1].sum() == 0:
        alertes.append("CONCENTRES gauche et droite : %.0f %% dans les bandes laterales, bande centrale vide" % (cols_ext * 100))
    return {"applicable": True, "zone": list(zone), "cible": cible, "n_animaux": n_, "secteurs_8": cnt.tolist(),
            "grille_3x3": occ.tolist(), "part_2_secteurs_opposes": round(part2, 2), "alertes": alertes,
            "lecture": "[HYPOTHESE] composantes sombres = vaches mais aussi ouvriers, rails, ombres ; confirmer a l'oeil. Une alerte = a regarder, pas un verdict"}


def d_objets_sur_toit(rgb, masque, aire_min=1200, aire_max=9000):
    """F+1 : gros objet chaud (paille, bois : teinte 15-50 deg, saturation > 0.30, aire >= 1200 px) dont l'anneau de 12 px est
    pour >= 25 % une surface grise (toit, gravier, beton : saturation < 0.22). [HYPOTHESE] candidats 'objet pose sur un toit ou
    une dalle' ; a confirmer a l'oeil (gravier et beton donnent des faux positifs legitimes : remorque de balles sur gravier).
    Teste : les balles rondes sur le toit de la laiterie (bovins ext v4) sortent en candidat avec le tas sur gravier."""
    h, s, v = hsv_arr(rgb)
    chaud = (h >= 0.04) & (h <= 0.14) & (s > 0.30) & (v > 0.35) & masque
    chaud = erode(dilate(chaud, 2), 1)
    lab, n = etiquette(chaud)
    out = []
    for i in range(1, n + 1):
        b = lab == i
        a = int(b.sum())
        if a < aire_min or a > aire_max or solidite(b) < 0.72:
            continue
        ring = dilate(b, 12) & ~dilate(b, 2) & masque
        px = rgb[ring].astype(int)
        if len(px) < 80:
            continue
        mx, mn = px.max(1), px.min(1)
        sat = (mx - mn) / np.maximum(mx, 1)
        frac = float(((sat < 0.22) & (mx > 90)).mean())
        if frac >= 0.25:
            ys, xs = np.nonzero(b)
            out.append({"x0": int(xs.min()), "y0": int(ys.min()), "x1": int(xs.max()) + 1, "y1": int(ys.max()) + 1, "aire": a, "part_anneau_gris": round(frac, 2)})
    return {"applicable": True, "candidats": out,
            "lecture": "[HYPOTHESE] %d gros objet(s) chaud(s) entoure(s) de gris (toit/gravier/beton) ; a confirmer a l'oeil" % len(out)}


# Dimensions reelles de reference (metres) pour F+10 ; "ref" = nom -> (dimension_m, type) ; type h = hauteur verticale, l = longueur le long d'un axe iso
REF_M = {"humain": (1.75, "h"), "vache_longueur": (2.4, "l"), "vache_hauteur": (1.45, "h"), "camion_longueur": (9.5, "l"),
         "cabine_camion": (2.5, "h"), "voiture_longueur": (4.5, "l"), "porc_longueur": (1.5, "l"), "poule_longueur": (0.4, "l"),
         "tracteur_longueur": (4.5, "l")}


def d_proportions(mesures, batiment=None):
    """F+10 : echelle commune. `mesures` = {nom_de_REF_M: pixels releves a l'oeil sur l'image} ; pour une longueur 'l' on donne le dx (ecart horizontal
    des deux extremites, axe iso 2:1 : dx = 0.894 u L), pour une hauteur 'h' la hauteur verticale (= u H). On deduit u (px par metre le long d'un axe)
    pour chaque reference, puis la taille 'en metres' de chaque objet avec u = mediane. `batiment` = {'long_dx':px, 'ecart_ridge_eave':px, 'hauteur_faitage_m':3.5}
    donne largeur/longueur du batiment (largeur = (ecart - u*h)/(0.894 u) * 2). [MESURE approchee +-25 %, releves a l'oeil]"""
    us = {}
    for n, px in mesures.items():
        if n not in REF_M:
            continue
        d, t = REF_M[n]
        us[n] = px / d if t == "h" else px / (0.894 * d)
    out = {"applicable": bool(us), "u_par_reference": {k: round(v, 1) for k, v in us.items()}}
    if not us:
        return out
    u = float(np.median(list(us.values())))
    out["u_median_px_par_m"] = round(u, 1)
    out["taille_deduite_m"] = {n: round((px / u) if REF_M[n][1] == "h" else px / (0.894 * u), 2) for n, px in mesures.items() if n in REF_M}
    out["ecarts_vs_reel"] = {n: round(out["taille_deduite_m"][n] / REF_M[n][0], 2) for n in out["taille_deduite_m"]}
    out["alertes"] = ["%s = %.2f x la valeur reelle" % (n, r) for n, r in out["ecarts_vs_reel"].items() if r > 1.4 or r < 0.7]
    if batiment:
        L = batiment["long_dx"] / (0.894 * u)
        h = batiment.get("hauteur_faitage_m", 3.5)
        W = 2.0 * max((batiment["ecart_ridge_eave"] - u * h) / (0.894 * u), 0)
        out["batiment_m"] = {"longueur": round(L, 1), "largeur": round(W, 1)}
    out["lecture"] = "[MESURE approchee] u=%.1f px/m ; alertes %s ; comparer batiment_m exterieur vs interieur (F+10)" % (u, out["alertes"] or "aucune")
    return out


def d_monotonie(rgb, masque, cell=48):
    """F+5 / F+8 : variabilite des cellules de sol (pixels peu satures, non sombres). Ecart-type, d'une cellule a l'autre, de la
    luminance moyenne et du rapport 'salissure' (part de pixels brun fonce / gris fonce). Valeurs basses = sol uniformement propre.
    [MESURE] chiffres ; seuil indicatif : ecart-type de luminance entre cellules < 3.5 ET salissure max < 6 % = 'sol uniforme'."""
    h, s, v = hsv_arr(rgb)
    g = lum(rgb.astype(np.float32))
    H, W = g.shape
    lums, sal = [], []
    for y in range(0, H - cell + 1, cell):
        for x in range(0, W - cell + 1, cell):
            mk = masque[y:y + cell, x:x + cell]
            if mk.mean() < 0.9:
                continue
            sl = (s[y:y + cell, x:x + cell] < 0.25) & (v[y:y + cell, x:x + cell] > 0.35)
            if sl.mean() < 0.8:
                continue
            lums.append(float(g[y:y + cell, x:x + cell].mean()))
            gg = g[y:y + cell, x:x + cell]
            sal.append(float(((gg < 95) & (gg > 40)).mean()))
    if len(lums) < 8:
        return {"applicable": False}
    ec = float(np.std(lums))
    return {"applicable": True, "n_cellules_sol": len(lums), "ecart_type_luminance": round(ec, 2),
            "salissure_moyenne": round(float(np.mean(sal)), 3), "salissure_max": round(float(np.max(sal)), 3),
            "alerte_sol_uniforme": bool(ec < 3.5 and max(sal) < 0.06),
            "lecture": "[MESURE] variabilite du sol d'une cellule 48 px a l'autre ; [HYPOTHESE] sol uniforme si ecart-type < 3.5 et salissure max < 6 % ; ne dit rien des animaux ni des humains"}


def modele(nom, chemin_img, tuiles, det, chemin):
    L = []
    L.append("# Rapport d'audit : %s\n" % nom)
    L.append("Image : `%s`  |  auditeur : ______  |  date : ______\n" % chemin_img)
    L.append("Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.\n")
    L.append("## 1. Detecteurs automatiques (a recopier / confirmer)\n")
    b = det["blobs"]
    if b.get("applicable"):
        L.append("- [MESURE] %d blobs de couleur animal, aire mediane %d px. Suspects : %s" % (b["n_blobs"], b["aire_mediane"], b["suspects"] or "aucun"))
        for x in b["blobs"]:
            if x["id"] in b["suspects"]:
                L.append("  - [HYPOTHESE] blob %d (%d,%d)-(%d,%d) : %s  -> crop `crops/%s`  | [OEIL] confirme ? __" % (x["id"], x["x0"], x["y0"], x["x1"], x["y1"], "; ".join(x["alertes"]), x.get("crop", "")))
    L.append("- [MESURE] doublons de sprites : %d groupes" % len(det["doublons"].get("doublons", [])))
    for k, d in enumerate(det["doublons"].get("doublons", []), 1):
        L.append("  - [HYPOTHESE] %s, %d votes, A=%s B=%s -> `crops/%s` | [OEIL] confirme ? __" % (d["type"], d["votes"], d["zone_A"], d["zone_B"], d.get("crop", "")))
    m = det["mou"]
    L.append("- [MESURE] zones molles : %d blocs ; mediane var. Laplacien %s" % (m.get("n_blocs_mous", 0), m.get("mediane_var_laplacien")))
    p = det["pente"]
    L.append("- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : %s ; horizontale %s ; verticale %s" % (p["somme_2_pentes_2_1"], p["part_energie_contours"]["horizontale 0"], p["part_energie_contours"]["verticale 90"]))
    a = det["alpha"]
    if a.get("applicable"):
        L.append("- [MESURE] bord alpha : ratio de bord adouci %s (%s)" % (a["ratio_bord_adouci"], "ALERTE escalier/decoupe dure" if a["alerte"] else "ok"))
    L.append("- [HYPOTHESE] F+ palette : %d familles de teinte saturees dans la meilleure fenetre %s%s" % (det["palette"]["familles_max_dans_une_fenetre"], det["palette"]["fenetre_max"], " -> ALERTE ARC-EN-CIEL" if det["palette"]["alerte_arc_en_ciel"] else ""))
    for c in det["sur_toit"]["candidats"]:
        L.append("  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (%d,%d)-(%d,%d), anneau gris %s | [OEIL] confirme ? __" % (c["x0"], c["y0"], c["x1"], c["y1"], c["part_anneau_gris"]))
    mo = det["monotonie"]
    if mo.get("applicable"):
        L.append("- [MESURE] F+5/F+8 sol : ecart-type luminance %s, salissure max %s%s" % (mo["ecart_type_luminance"], mo["salissure_max"], " -> ALERTE SOL UNIFORME" if mo["alerte_sol_uniforme"] else ""))
    if det.get("repartition", {}).get("n_animaux"):
        r = det["repartition"]
        L.append("- [HYPOTHESE] F+3 repartition zone %s : %s animaux, secteurs %s, grille %s, alertes %s" % (r.get("zone"), r.get("n_animaux"), r.get("secteurs_8"), r.get("grille_3x3"), r.get("alertes") or "aucune"))
    if det.get("proportions", {}).get("applicable"):
        L.append("- " + det["proportions"]["lecture"] + (" ; batiment %s" % det["proportions"]["batiment_m"] if "batiment_m" in det["proportions"] else ""))
    L.append("\n## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)\n")
    L.append("| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |")
    L.append("|---|---|---|---|---|")
    for t in tuiles:
        vide = " (**quasi vide : %s %% opaque, lecture rapide**)" % t["opaque_pct"] if t.get("opaque_pct", 100) < 3 else " [MESURE] %s %% opaque" % t.get("opaque_pct", "?")
        L.append("| %s%s | %s | [ ] | | |" % (t["nom"], vide, tuple(t["box"])))
    L.append("\n## 3. Checklist (cocher apres lecture ; toute case non cochee = audit incomplet)\n")
    for titre, items in CHECKLIST.items():
        L.append("**%s**" % titre)
        for it in items:
            L.append("- [ ] %s" % it)
        L.append("")
    L.append("## 4. Registre des defauts\n")
    L.append("| # | gravite (critique/majeur/mineur) | position image (x,y) | description | mesure ou oeil | origine | correction possible |")
    L.append("|---|---|---|---|---|---|---|")
    L.append("| 1 | | | | | | |")
    L.append("\n## 5. Verdict\n\n[ ] ACCEPTE  [ ] REFUSE (>= 1 critique, ou >= 3 majeurs)  | Motif : ______\n")
    open(chemin, "w", encoding="utf-8").write("\n".join(L))


CHECKLIST = {
    "Animaux": [
        "chaque animal a tete, 2 yeux (ou 1 en profil), oreilles, museau/bec, 4 pattes (ou 2) lisibles",
        "pas de formes fusionnees (deux corps dont les contours se confondent) ; pas de membre manquant ou en trop",
        "pas de 'jambon' : corps rose lisse sans tete ni pattes identifiables",
        "ombre portee presente, meme direction que les voisins, pieds au sol (pas de flottement)",
        "decoupe propre : pas de halo, pas de bord en escalier, pas de morceau de fond",
        "pas de doublons identiques cote a cote ; poses et tailles variees",
    ],
    "Personnes": [
        "proportions (tete 1/7 a 1/8 de la taille), deux bras, deux jambes, deux mains",
        "visage lisible (ou volontairement de dos), vetements lisibles, posture naturelle, pieds au sol",
        "echelle coherente avec l'animal et la porte (adulte ~ 1,75 m)",
    ],
    "Objets": [
        "chaque accessoire a un usage evident et plausible (pas d'objet decoratif flottant)",
        "aucun objet coupe par un bord ou un mur ; textures finies (pas de bouillie)",
        "pas de flou local, pas de texte/logo illisible",
    ],
    "Composition": [
        "pas de surcharge : on distingue le sujet principal en 1 seconde",
        "pas de vide inutile ; echelle coherente entre batiment, animaux, objets",
        "profondeur : ordre d'affichage correct (rien devant ce qui devrait etre derriere)",
        "rien d'irrealiste (animal dans un mur, objet traversant un autre)",
    ],
    "Coherence fonctionnelle et vie (F+1 a F+10)": [
        "F+1 aucun objet pose sur un toit sans raison (balles, bois, vehicule) : regarder chaque toit",
        "F+2 chaque humain/animal a les pieds sur un sol plan plausible avec ombre ; pas a cheval sur cloture/barriere/rail",
        "F+3 animaux repartis de facon plausible sur la surface utile (pas de grappes haut/bas, cotes vides, confetti uniforme sans lien avec auges/abris)",
        "F+4 fonction/pose : salle de traite = gobelets branches a chaque vache ; humains en action (pas de pose debout les bras ballants)",
        "F+5 elevage interieur : nourriture visible dans les auges, humain qui nourrit ET humain qui nettoie, enclos propres ET sales",
        "F+6 chaque vehicule correspond a sa fonction (camion-silo pneumatique pour l'aliment, citerne inox pour le lait, bétaillère au quai)",
        "F+7 densite d'animaux par enclos/zone realiste (pas 1-2 porcs dans un enclos de 12 m2)",
        "F+8 niveau AAA : traces, salissures, reflets, desordre controle ; scene ni sterile ni symetrique",
        "F+9 circulation : tracer les fleches de flux ; chaque animal a un chemin credible vers ses zones ; aucun animal dos a un mur plein sans pouvoir sortir en reculant ; aucune impasse ; couloir de liaison etable -> aire d'attente -> carrousel -> retour ; porcs : portillons/couloirs/quai ; poulets : trappes vers le parcours",
        "F+10 proportions interieur/exterieur : meme echelle dedans/dehors ; mesurer vache/camion/humain/largeur batiment en metres (--echelle) ; interieur plus petit que l'exterieur = defaut",
    ],
    "Geometrie": [
        "pente 2:1 respectee (aretes du sol a +-26.57 deg)",
        "sol plat (pas de bosse/ondulation parasite), murs verticaux, emprise rectangulaire",
        "ombres coherentes (une seule source de lumiere)",
    ],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--tuile", type=int, default=512, help="cote d'une tuile a 100 %% (defaut 512 ; 1024 pour les grandes images)")
    ap.add_argument("--grille", default=None, help="ex. 4x4 ; sinon calcule pour un recouvrement de 25 %%")
    ap.add_argument("--zoom", type=int, default=2, help="agrandissement des tuiles de lecture (defaut 2, 1 = aucun)")
    ap.add_argument("--cible", default="rose", choices=["rose", "brun", "aucune"], help="couleur 'animal' pour le detecteur de blobs")
    ap.add_argument("--zone", default=None, help="x0,y0,x1,y1 : zone (ex. carrousel) pour la repartition F+3")
    ap.add_argument("--points", default=None, help="centres des animaux releves a l'oeil 'x,y;x,y;...' (repartition F+3 sur points, recommande)")
    ap.add_argument("--cible-zone", default="noir", choices=["noir", "rose", "brun"], help="masque de la repartition F+3 (noir = vaches noires et blanches)")
    ap.add_argument("--echelle", default=None, help="F+10 : mesures a l'oeil en px 'humain=19,camion_longueur=90,vache_longueur=22,porc_longueur=25,bat_long_dx=271,bat_ecart=95' (voir REF_M)")
    a = ap.parse_args()

    nom = os.path.splitext(os.path.basename(a.image))[0]
    os.makedirs(a.sortie, exist_ok=True)
    im, masque = charge(a.image)
    full = sur_fond(im)
    rgb = np.asarray(full)
    ys, xs = np.nonzero(masque)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    grille = None
    if a.grille:
        c, l = a.grille.lower().split("x")
        grille = (int(c), int(l))
    for n_, k_, nom_ in ((bbox[2] - bbox[0], grille[0] if grille else None, "largeur"), (bbox[3] - bbox[1], grille[1] if grille else None, "hauteur")):
        if k_ and n_ > a.tuile and (k_ * a.tuile - n_) / max(k_ - 1, 1) < 0.1 * a.tuile:
            print("ATTENTION : %s %d px en %d tuiles de %d px = recouvrement < 10 %% ; prendre une grille plus fine (ex. %dx%d)" % (nom_, n_, k_, a.tuile, k_ + 1, k_ + 1))
    tuiles = decoupe(full, a.tuile, grille, a.zoom, os.path.join(a.sortie, "tuiles"), bbox, masque)

    crops = os.path.join(a.sortie, "crops")
    det = {"image": a.image, "taille": im.size, "bbox_opaque": bbox}
    det["alpha"] = d_bord_alpha(im, masque)
    det["pente"] = d_pente(rgb, masque)
    det["mou"] = d_mou(rgb, masque)
    det["blobs"] = d_blobs(rgb, masque, a.cible, crops, nom)
    det["doublons"] = d_doublons(rgb, masque)
    crops_doublons(full, det["doublons"], crops, nom)
    det["palette"] = d_palette(rgb, masque)
    det["sur_toit"] = d_objets_sur_toit(rgb, masque)
    det["monotonie"] = d_monotonie(rgb, masque)
    if a.zone:
        det["repartition"] = d_repartition(rgb, masque, tuple(int(t) for t in a.zone.split(",")), a.cible_zone,
                                         [tuple(float(u) for u in q.split(",")) for q in a.points.split(";")] if a.points else None)
    if a.echelle:
        m = {k.strip(): float(v) for k, v in (t.split("=") for t in a.echelle.split(","))}
        bat = {"long_dx": m.pop("bat_long_dx"), "ecart_ridge_eave": m.pop("bat_ecart")} if "bat_long_dx" in m and "bat_ecart" in m else None
        det["proportions"] = d_proportions(m, bat)
    det["tuiles"] = tuiles
    json.dump(det, open(os.path.join(a.sortie, "detecteurs.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    planche(full, tuiles, det, os.path.join(a.sortie, "planche_controle.png"))
    modele(nom, a.image, tuiles, det, os.path.join(a.sortie, "rapport_modele.md"))
    b = det["blobs"]
    print("%s : %d tuiles | blobs %s (suspects %s) | doublons %d | blocs mous %s | pente2:1 %s | alpha %s" % (
        nom, len(tuiles), b.get("n_blobs"), len(b.get("suspects", [])), len(det["doublons"]["doublons"]),
        det["mou"].get("n_blocs_mous"), det["pente"]["somme_2_pentes_2_1"], det["alpha"].get("ratio_bord_adouci")))


if __name__ == "__main__":
    sys.exit(main())
