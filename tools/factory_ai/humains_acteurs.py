#!/usr/bin/env python3
"""Ouvriers « en action » à partir des planches existantes (assets/factory_hd/ouvrier_*.png : 4 poses marche / porte_carton / machine / debout, cellules 128 x 200).
Ajoute ce que les poses n'ont pas : accessoire dessiné dans la main (seau, caisse d'œufs, plateau de 30, raclette), console retirée de la pose « machine » pour travailler sur une autre machine,
ombre de contact, posé à une altitude z (quai). Utilisé par l'extérieur v7 et l'intérieur v6."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
HD = os.path.join(os.path.dirname(os.path.dirname(ICI)), 'assets', 'factory_hd')
POSES = ['marche', 'porte_carton', 'machine', 'debout']
ANCRE = {'marche': (45, 173), 'porte_carton': (58, 163), 'machine': (56, 162), 'debout': (48, 165)}   # pieds, en px de la cellule 128 x 200
HAUT_PX = 158.0                                                                                            # 158 px de hauteur pour 1,75 m (casque aux pieds)
_cache = {}


VARIANTES = {     # tenues alternatives pour ne pas répéter le même ouvrier : (gilet, casque, pantalon) ; gilet = décalage de teinte en degrés ou None ; casque = 'blanc' | 'bleu' | 'orange' | None ; pantalon = 'gris' | 'kaki' | 'noir' | None
    'a': dict(gilet='vert', casque='blanc', pantalon=None), 'b': dict(gilet='orange', casque=None, pantalon='gris'), 'c': dict(gilet='jaune', casque='blanc', pantalon='kaki'),
    'd': dict(gilet='rouge', casque='bleu', pantalon='noir'), 'e': dict(gilet=None, casque='orange', pantalon='kaki')}


def recolore(cell, var):
    """Change gilet / casque / pantalon d'une cellule (ou d'un sprite) RGBA : mêmes poses, mêmes ombres, autre tenue."""
    import cv2
    spec = VARIANTES[var]; a = np.asarray(cell.convert('RGBA')).copy(); rgb = a[..., :3].astype(int); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; H = a.shape[0]; Y = np.arange(H)[:, None] * np.ones((1, a.shape[1]), int); op = a[..., 3] > 0
    lum = 0.3 * r + 0.59 * g + 0.11 * b; hf = Y < 0.26 * H; hf = hf & (Y > 0.0)
    casque = op & hf & (r > 190) & (g > 160) & (b < 110) | (op & hf & (r > 215) & (g > 215) & (b > 200))
    v_or = op & ~hf & (r > 160) & (g > 60) & (g < 175) & (b < 95) & (r - g > 55); v_vert = op & ~hf & (g > 150) & (g > r) & (g - b > 70); v_bleu = op & ~hf & (b > 125) & (b > r + 55) & (b > g + 5) & (lum > 70)
    pant = op & (Y > 0.50 * H) & (b > r + 12) & (lum < 92) & ~v_bleu
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(float); out = a.copy()
    def teinte(m, h, s_mul=1.0, v_mul=1.0):
        hh = hsv.copy(); hh[..., 0][m] = h / 2.0; hh[..., 1][m] = np.clip(hh[..., 1][m] * s_mul, 0, 255); hh[..., 2][m] = np.clip(hh[..., 2][m] * v_mul, 0, 255)
        out[..., :3] = np.where(m[..., None], cv2.cvtColor(hh.astype(np.uint8), cv2.COLOR_HSV2RGB), out[..., :3])
    cible = {'vert': 88, 'orange': 22, 'jaune': 52, 'rouge': 4}.get(spec['gilet'])
    if cible is not None:
        teinte(v_or | v_vert | v_bleu, cible, 1.0, 1.0)
    col = {'blanc': None, 'bleu': 215, 'orange': 18}.get(spec['casque'])
    if spec['casque'] == 'blanc': out[..., :3] = np.where(casque[..., None], np.clip(np.stack([lum * 1.12 + 22] * 3, -1), 0, 255).astype(np.uint8), out[..., :3])
    elif col is not None: teinte(casque, col, 1.0, 0.92)
    if spec['pantalon']:
        t = {'gris': (1.0, 1.0, 1.02, 1.25), 'kaki': (1.0, 0.92, 0.66, 1.7), 'noir': (0.9, 0.9, 0.92, 0.7)}[spec['pantalon']]; base = lum * t[3]
        out[..., :3] = np.where(pant[..., None], np.clip(np.stack([base * t[0], base * t[1], base * t[2]], -1), 0, 255).astype(np.uint8), out[..., :3])
    return Image.fromarray(out, 'RGBA')


def cellule(nom, pose):
    k = (nom, pose)
    if k not in _cache:
        base, _, var = nom.partition('@')
        sh = Image.open(os.path.join(HD, f'ouvrier_{base}.png')).convert('RGBA'); i = POSES.index(pose); c = sh.crop((i * 128, 0, i * 128 + 128, 200))
        _cache[k] = recolore(c, var) if var else c
    return _cache[k].copy()


def sans_console(cell):
    """Retire entièrement la console de la pose « machine » (socle gris, boutons, écran noir) : il reste un ouvrier qui travaille des deux mains vers l'avant (main droite ~ (64, 88), main gauche ~ (84, 78) en px de cellule)."""
    a = np.asarray(cell).copy(); r, g, b = [a[..., i].astype(int) for i in range(3)]; Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]; lum = 0.3 * r + 0.59 * g + 0.11 * b
    gris = (np.abs(r - g) < 22) & (np.abs(g - b) < 26) & (r > 95)
    sat = (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) > 70
    rm = (a[..., 3] > 0) & (((X >= 66) & (Y >= 96)) | ((X >= 76) & (Y >= 82) & ((lum < 70) | (g > r + 40))) | ((X >= 58) & (Y >= 98) & (lum > 105) & (np.abs(r - b) < 45)) | ((X >= 61) & (Y >= 98) & (lum > 85) & (np.abs(r - b) < 45)) | ((Y >= 168) & (X >= 58)) | ((X >= 66) & (Y >= 82) & gris) | ((X >= 62) & (Y >= 94) & sat))
    from scipy import ndimage as ndi
    a[rm, 3] = 0; al = a[..., 3] > 0; lab, n = ndi.label(al)
    if n > 1:
        sizes = ndi.sum(al, lab, range(1, n + 1)); keep = [i + 1 for i, s_ in enumerate(sizes) if s_ > 200]; a[~np.isin(lab, keep), 3] = 0
    return Image.fromarray(a, 'RGBA')


def sprite(nom, pose, ech, mir=False, retouche=None, sans_conso=False):
    """Retourne (sprite RGBA à l'échelle ech = px d'image par px de cellule, ancre aux pieds). `retouche(cellule) -> cellule` pour repeindre le carton porté."""
    c = cellule(nom, pose)
    if sans_conso: c = sans_console(c)
    if retouche: c = retouche(c)
    sp = c.resize((max(1, round(128 * ech)), max(1, round(200 * ech))), Image.LANCZOS); ax, ay = ANCRE[pose][0] * ech, ANCRE[pose][1] * ech
    if mir: sp = sp.transpose(Image.FLIP_LEFT_RIGHT); ax = sp.width - ax
    return sp, (ax, ay)


def main_point(pose, ech, mir, dx, dy, ax, ay, w):
    """Position (px sprite) d'un point défini en px de cellule par rapport aux pieds (dx, dy)."""
    x = ax + dx * ech * (-1 if mir else 1); y = ay + dy * ech; return x, y


def pose_humain(im, cam, u, v, nom, pose, hauteur_m=1.75, z=0.0, mir=False, retouche=None, sans_conso=False, accessoire=None, ombre=0.9):
    """Colle l'ouvrier sur `im` (RGBA) : cam.p(u, v, z) donne les pieds ; ech = hauteur_m * cam.kz / 158. L'accessoire est dessiné par `accessoire(layer_draw, x_pieds, y_pieds, ech, mir)` APRÈS le sprite (devant) ou avant si `accessoire` est un tuple (avant, apres)."""
    ech = hauteur_m * cam.kz / HAUT_PX; sp, (ax, ay) = sprite(nom, pose, ech, mir, retouche, sans_conso); x, y = cam.p(u, v, z)
    avant = apres = None
    if isinstance(accessoire, tuple): avant, apres = accessoire
    else: apres = accessoire
    # ombre de contact : ellipse douce, décalée vers le bas-droite comme les autres ombres de la scène
    w = 0.62 * cam.kx * 2 * ombre; ov = Image.new('RGBA', (int(w) + 8, int(w / 2) + 8), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse([3, 3, ov.width - 4, ov.height - 4], fill=(0, 0, 0, 78)); ov = ov.filter(ImageFilter.GaussianBlur(max(1.0, cam.kx * 0.08)))
    im.alpha_composite(ov, (int(x - ov.width / 2 + 0.25 * cam.kx), int(y - ov.height / 2)))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if avant: avant(d, x, y, ech, mir)
    im.alpha_composite(lay)
    x0, y0 = round(x - ax), round(y - ay); im.alpha_composite(sp, (x0, y0))
    if apres:
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); apres(d, x, y, ech, mir); im.alpha_composite(lay)
    return dict(u=u, v=v, z=z, nom=nom, pose=pose, mir=bool(mir), bbox=[x0, y0, sp.width, sp.height], pieds=[round(x, 1), round(y, 1)])


def repeint_porte(cell, fl=(238, 236, 226), haut=(234, 240, 246), gauche=(205, 204, 196), ligne=(118, 124, 134), etiq=(70, 120, 180), oeufs=True, n=4, label=True):
    """Repeint le carton porté (région brune connexe de la cellule) : faces teintées avec l'ombrage d'origine, n niveaux empilés, étiquette, œufs visibles sur le dessus. Mains, bras, corps inchangés. (même méthode que scenes_poulets_int4.repeint_boites, paramétrée)"""
    from scipy import ndimage as ndi
    a = np.asarray(cell).copy(); r, g, b = [a[..., i].astype(float) for i in range(3)]; Hh, Ww = r.shape
    brun = (a[..., 3] > 200) & (r > 105) & (r >= g) & (g > b) & (r - b > 28) & (r - b < 130) & ~((r > 190) & (g < 130)) & (np.arange(Ww)[None, :] > 40)
    lum = 0.3 * r + 0.59 * g + 0.11 * b; clair = brun & (lum > 135); lab, nn = ndi.label(ndi.binary_opening(clair, iterations=1))
    if nn == 0: return cell
    big = lab == (1 + int(np.argmax(ndi.sum(clair, lab, range(1, nn + 1)))))
    reg = ndi.binary_dilation(big, iterations=14) & brun; sombre = ndi.binary_opening(reg & (lum <= 135) & ~big, iterations=1); lab2, n2 = ndi.label(sombre)
    if n2: sombre = lab2 == (1 + int(np.argmax(ndi.sum(sombre, lab2, range(1, n2 + 1)))))
    m = ndi.binary_closing(big | sombre, iterations=2) & (a[..., 3] > 120) & ~((r > 190) & (g < 130)); m = ndi.binary_fill_holes(m)
    YY, XX = np.mgrid[0:Hh, 0:Ww].astype(float); out = a.copy(); sl = 0.54; ys, xs = np.nonzero(m)
    if len(ys) < 50: return cell
    sm = m & ~big; xc = np.nonzero(sm)[1].max() if sm.sum() > 30 else xs.min() + 0.3 * (xs.max() - xs.min())
    cols = np.nonzero(sm)[1]; rows = np.nonzero(sm)[0]; sel_c = cols >= xc - 2; yc = rows[sel_c].min() if sel_c.any() else ys.min() + 0.3 * (ys.max() - ys.min()); c0 = yc + sl * xc
    droite = m & big & (YY + sl * XX >= c0); hautm = m & big & (YY + sl * XX < c0); gauchem = m & ~droite & ~hautm
    def teinte(msk, base, f=1.0):
        if msk.sum() == 0: return
        mu = lum[msk].mean() + 1e-6; k = np.clip(lum[msk] / mu * f, 0.6, 1.15); out[msk, :3] = np.clip(np.array(base, np.float32)[None, :] * k[:, None], 0, 255)
    teinte(droite, fl, 0.96); teinte(hautm, haut, 1.0); teinte(gauchem, gauche, 0.9)
    if droite.sum() > 20 and n > 1:
        t = YY + sl * XX; c1 = t[droite].max()
        for i in range(1, n): out[droite & (np.abs(t - (c0 + (c1 - c0) * i / n)) < 0.8), :3] = ligne
        if label:
            xr0, xr1 = XX[droite].min(), XX[droite].max(); et = droite & (t > c0 + (c1 - c0) / n + 1.2) & (t < c0 + 2 * (c1 - c0) / n - 1.2) & (XX > xr0 + 0.12 * (xr1 - xr0)) & (XX < xr0 + 0.62 * (xr1 - xr0))
            kk = np.clip(lum / (lum[droite].mean() + 1e-6), 0.8, 1.1); out[et, :3] = np.clip(np.array(etiq, np.float32)[None, :] * kk[et][:, None], 0, 255)
    if gauchem.sum() > 20 and n > 1:
        t2 = YY - sl * XX; c2, c3 = t2[gauchem].min(), t2[gauchem].max()
        for i in range(1, n): out[gauchem & (np.abs(t2 - (c2 + (c3 - c2) * i / n)) < 0.8), :3] = ligne
    if oeufs and hautm.sum() > 20:
        p = 5.2; uu = (XX + 2.0 * YY) / (2 * p); vv = (XX - 2.0 * YY) / (2 * p); fu_ = uu - np.floor(uu) - 0.5; fv_ = vv - np.floor(vv) - 0.5
        oe = hautm & (fu_ ** 2 + fv_ ** 2 < 0.07); blanc = ((np.floor(uu) + np.floor(vv)) % 3) != 0; out[oe & blanc, :3] = (250, 247, 238); out[oe & ~blanc, :3] = (204, 148, 96)
    return Image.fromarray(out, 'RGBA')


def retouche_boites(c): return repeint_porte(c)
def retouche_caisse(c): return repeint_porte(c, fl=(232, 186, 44), haut=(240, 200, 60), gauche=(200, 156, 34), ligne=(150, 112, 20), etiq=(240, 200, 60), n=1, label=False)           # caisse plastique jaune pleine d'œufs
def retouche_plateaux(c): return repeint_porte(c, fl=(222, 208, 176), haut=(226, 214, 184), gauche=(190, 176, 146), ligne=(140, 126, 98), etiq=(222, 208, 176), n=5, label=False)   # pile de plateaux de 30 en pulpe, œufs visibles sur le dessus
