#!/usr/bin/env python3
"""Test d'IMBRICATION : pose des sprites côte à côte dans une grille iso, EXACTEMENT comme le jeu (contrat_jeu.json : iso(), calage sur la rangée la plus large,
échelle k = TW x (w+h)/2 / largeur du losange), puis MESURE les raccords. Aucune valeur de géométrie n'est écrite ici : tout vient du contrat.
Mesures par sprite posé : débord (px opaques sous les arêtes basses / hors des pointes, donc sur la case voisine), décalage du sommet bas (niveau du sol),
décalage du centre ; mesures de scène : trous de sol (px du losange théorique non couverts), recouvrement de sol entre deux sprites, contraste gauche/droite
(lumière haut-gauche). Rendu de la planche : board(...)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
TW, TH = K.TW, K.TH
S = 2   # sur-échantillonnage de mesure


def iso(x, y):
    return ((x - y) * TW / 2, (x + y) * TH / 2)


def diamant_px(a):
    """rangée la plus large (build.py _diamond) : (xl, xr, ym)"""
    ext = [(np.nonzero(r)[0].min(), np.nonzero(r)[0].max()) if r.any() else None for r in a]
    wid = np.array([e[1] - e[0] if e else 0 for e in ext]); mw = wid.max(); rows = np.nonzero(wid >= mw - 3)[0]
    return min(ext[y][0] for y in rows), max(ext[y][1] for y in rows), float(rows.mean())


def p2dim_jeu():
    """Calage RÉEL du jeu pour les sprites existants : P2DIM lu dans le city.html construit (wall-street-empire/city.html) : [w, h, x0, y0, x1, y1, xl, xr, ym, sy, ...]."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'wall-street-empire', 'city.html')
    s = open(p, encoding='utf-8').read(); i = s.find('P2DIM = '); j = s.find('}, P2_IMG', i)
    return json.loads(s[i + 8:j + 1])


def charge_sprite(chemin, tuile=False):
    im = Image.open(chemin).convert('RGBA')
    if tuile:      # tuile de sol : image rectangulaire, le jeu la découpe sur le losange
        w, h = im.size; m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).polygon([(w / 2, 0), (w, h / 2), (w / 2, h), (0, h / 2)], fill=255); im.putalpha(m)
    return im


class Pose:
    def __init__(self, nom, chemin, cases, origine, tuile=False, dm=None, sy=1.0):
        self.nom, self.cases, self.o, self.tuile = nom, cases, origine, tuile
        im = charge_sprite(chemin, tuile)
        a = np.asarray(im.getchannel('A')) > 40
        xl, xr, ym = dm if dm else diamant_px(a)      # dm : calage réel du jeu (P2DIM de city.html) pour un sprite existant ; sinon mesure comme build.py
        self.sy = sy
        w, h = cases
        self.k = (w + h) / 2 * TW / (xr - xl)
        self.im, self.diam = im, (xl, xr, ym)
        cx, cy = iso(origine[0] + w / 2, origine[1] + h / 2)
        self.cx, self.cy = cx, cy
        self.pos = (cx - (xl + xr) / 2 * self.k, cy - ym * self.k * sy)       # coin haut-gauche du sprite dans le monde (px du jeu)
        self.poly = [iso(origine[0], origine[1]), iso(origine[0] + w, origine[1]), iso(origine[0] + w, origine[1] + h), iso(origine[0], origine[1] + h)]


def couche(p, orig, taille):
    """alpha du sprite posé sur un canevas (taille) au facteur S ; orig = coin haut-gauche du canevas dans le monde."""
    im = p.im.resize((max(1, round(p.im.width * p.k * S)), max(1, round(p.im.height * p.k * p.sy * S))), Image.LANCZOS)
    L = Image.new('RGBA', taille, (0, 0, 0, 0))
    L.alpha_composite(im, (round((p.pos[0] - orig[0]) * S), round((p.pos[1] - orig[1]) * S)))
    return L


def mesure(poses, marge=40):
    xs = [q[0] for p in poses for q in p.poly]; ys = [q[1] for p in poses for q in p.poly]
    haut_max = max(p.pos[1] for p in poses)
    orig = (min(xs) - marge, min(min(ys), min(p.pos[1] for p in poses)) - 10)
    taille = (round((max(xs) - min(xs) + 2 * marge) * S), round((max(ys) - orig[1] + marge) * S))
    res = {'sprites': {}, 'scene': {}}
    union = np.zeros(taille[::-1], bool); theo = np.zeros(taille[::-1], bool); couches = []
    yy, xx = np.mgrid[0:taille[1], 0:taille[0]]
    for p in poses:
        L = couche(p, orig, taille); A = np.asarray(L.getchannel('A')) > 100; couches.append((p, L, A))
        pts = [((x - orig[0]) * S, (y - orig[1]) * S) for x, y in p.poly]
        top, right, bot, left = pts
        # diamant théorique : entre les arêtes
        xl, xr = left[0], right[0]
        cxp = (top[0] + bot[0]) / 2
        # y des arêtes haute/basse en chaque colonne
        dx = np.abs(xx - cxp)
        demi_w = (xr - xl) / 2; demi_h = (bot[1] - top[1]) / 2; cy = (top[1] + bot[1]) / 2
        marge_y = demi_h * (1 - dx / demi_w)
        dedans = (dx <= demi_w) & (np.abs(yy - cy) <= marge_y)
        interdit = (dx > demi_w + 1.5 * S) | (yy > cy + marge_y + 1.5 * S)     # hors pointes ou sous l'arête basse (tolérance 1,5 px du jeu)
        interdit &= (yy > cy - demi_h * 0.0 - 1e9)                             # (toute la hauteur : au-dessus de l'arête haute est permis, voir ci-dessous)
        over = A & interdit & (yy > cy - 1e9)
        # un pixel au-dessus de l'arête haute ou au-dessus du milieu reste permis (bâtiment qui monte) : seuls comptent les pixels bas/latéraux
        over &= (yy > cy) | (dx > demi_w + 1.5 * S)
        bas_mes = np.nonzero(A.any(axis=1))[0].max()
        bas_theo = cy + demi_h
        xl_m, xr_m, ym_m = diamant_px(A)
        res['sprites'][p.nom] = dict(
            debord_px=round(float(over.sum()) / S**2, 1), debord_pct_bas=round(100 * float(over.sum()) / max(1, A[yy > cy].sum()), 2),
            niveau_sol_ecart_px=round(float(bas_mes - bas_theo) / S, 2), centre_ecart_px=[round(float((xl_m + xr_m) / 2 - cxp) / S, 2), round(float(ym_m - cy) / S, 2)],
            largeur_losange_px=round(float(xr_m - xl_m) / S, 1), largeur_theorique_px=round(float(xr - xl) / S, 1))
        theo |= dedans
        union |= A
    res['scene']['trou_sol_px'] = round(float((theo & ~union).sum()) / S**2, 1)
    res['scene']['trou_sol_pct'] = round(100 * float((theo & ~union).sum()) / max(1, theo.sum()), 3)
    # recouvrement de sol : px où deux sprites sont opaques DANS la zone interdite de l'un (donc sur la case de l'autre)
    n = 0
    for i, (p, L, A) in enumerate(couches):
        pts = [((x - orig[0]) * S, (y - orig[1]) * S) for x, y in p.poly]; top, right, bot, left = pts
        cxp = (top[0] + bot[0]) / 2; dx = np.abs(xx - cxp); dw = (right[0] - left[0]) / 2; dh = (bot[1] - top[1]) / 2; cy = (top[1] + bot[1]) / 2
        interdit = ((dx > dw + 1.5 * S) | (yy > cy + dh * (1 - dx / dw) + 1.5 * S)) & ((yy > cy) | (dx > dw + 1.5 * S))
        zone = A & interdit
        for j, (q, L2, B) in enumerate(couches):
            if j != i:
                n += int((zone & B).sum())
    res['scene']['recouvrement_sol_px'] = round(n / S**2, 1)
    res['orig'] = orig; res['taille'] = taille
    return res, couches


def board(poses, chemin, fond=(112, 140, 92), grille=True, cases_visibles=None):
    res, couches = mesure(poses)
    orig, taille = res['orig'], res['taille']
    img = Image.new('RGBA', taille, fond + (255,))
    d = ImageDraw.Draw(img)
    if grille:
        x0 = min(p.o[0] for p in poses) - 1; y0 = min(p.o[1] for p in poses) - 1
        x1 = max(p.o[0] + p.cases[0] for p in poses) + 1; y1 = max(p.o[1] + p.cases[1] for p in poses) + 1
        for x in range(int(x0), int(x1) + 1):
            d.line([((q[0] - orig[0]) * S, (q[1] - orig[1]) * S) for q in (iso(x, y0), iso(x, y1))], fill=(255, 255, 255, 50), width=1)
        for y in range(int(y0), int(y1) + 1):
            d.line([((q[0] - orig[0]) * S, (q[1] - orig[1]) * S) for q in (iso(x0, y), iso(x1, y))], fill=(255, 255, 255, 50), width=1)
    for p, L, A in sorted(couches, key=lambda t: (t[0].o[0] + t[0].cases[0] + t[0].o[1] + t[0].cases[1], t[0].o[0])):
        img.alpha_composite(L)
    img.convert('RGB').save(chemin)
    return res
