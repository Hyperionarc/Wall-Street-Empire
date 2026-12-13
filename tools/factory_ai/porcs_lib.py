#!/usr/bin/env python3
"""Bibliothèque de sprites de porcs (découpés des feuilles FLUX de pilote) et pose dans les scènes.
Un seul « héros » → même animal dehors et dedans ; 4 caps (+u, +v, -u, -v) par miroir ; robes rose / rose clair / brun (Duroc) par recoloration.
    /root/imggen/venv/bin/python porcs_lib.py        (découpe les feuilles et écrit pilote/porcs/)"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP
from lance_porcs import SHEETS
T = FP.T; LIB = os.path.join(FP.PIL_D, 'porcs'); KX_GEN = 190; CELL = 512; BASE = np.array([226, 156, 150], float)


def decoupe_feuille(nom):
    f = os.path.join(T, 'out', f'porc_feuille_{nom}.png'); g = os.path.join(T, 'gab', f'porc_feuille_{nom}.png')
    if not (os.path.exists(f) and os.path.exists(g)): return {}
    br = Image.open(f).convert('RGB'); gb = Image.open(g).convert('RGB')
    if br.size != gb.size: br = br.resize(gb.size, Image.LANCZOS)
    a = np.asarray(br).astype(int); tp = np.asarray(gb).astype(int); fond_t = tp[0, 0]
    out = {}
    for i in range(len(SHEETS[nom])):
        x0, y0 = (i % 3) * CELL, (i // 3) * CELL
        c = a[y0:y0 + CELL, x0:x0 + CELL]; t = (np.abs(tp[y0:y0 + CELL, x0:x0 + CELL] - fond_t).max(axis=2) > 12)
        bord = np.concatenate([c[:6].reshape(-1, 3), c[-6:].reshape(-1, 3), c[:, :6].reshape(-1, 3), c[:, -6:].reshape(-1, 3)]); bg = np.median(bord, axis=0)
        peau = ((c[..., 0] - c[..., 2]) > 7) & (np.abs(c - bg).max(axis=2) > 20)                    # le pied de gris neutre (ombre de FLUX) est exclu : la peau est rose / brune
        fg = ndi.binary_closing(peau, iterations=3) & ndi.binary_dilation(t, iterations=16)
        lab, n = ndi.label(fg)
        if n == 0: continue
        tail = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (1 + int(np.argmax(tail)))
        fg = ndi.binary_opening(ndi.binary_fill_holes(fg), iterations=1); al = ndi.gaussian_filter(fg.astype(float), 0.7)
        ys, xs = np.nonzero(fg); box = (max(0, xs.min() - 3), max(0, ys.min() - 3), min(CELL, xs.max() + 4), min(CELL, ys.max() + 4))
        im = Image.fromarray(np.dstack([c, al * 255]).astype('uint8'), 'RGBA').crop(box)
        out[i] = (im, (CELL / 2 - box[0], CELL * 0.66 - box[1]))
    return out


def construire():
    os.makedirs(LIB, exist_ok=True); meta = {}
    for nom in SHEETS:
        for i, (im, anc) in decoupe_feuille(nom).items():
            fn = f'{nom}_{i}.png'; im.save(os.path.join(LIB, fn)); meta[fn] = dict(ancre_sol=[round(anc[0], 1), round(anc[1], 1)], kx_gen=KX_GEN, cellule=SHEETS[nom][i][:2], cap_gabarit=SHEETS[nom][i][2], feuille=nom, taille=list(im.size))
    json.dump(meta, open(os.path.join(LIB, 'bibliotheque.json'), 'w'), indent=1)
    return meta


def _choix(pose, th, phase):
    """(fichier, miroir) pour une pose et un cap (rad, 0 = +u, π/2 = +v). Les feuilles ont les caps 0 et π ; ±v par miroir."""
    th = th % (2 * math.pi); q = int(round(th / (math.pi / 2))) % 4            # 0:+u 1:+v 2:-u 3:-v
    base = 0 if q in (0, 1) else 3.14159; suff = 'u' if q in (0, 2) else 'u'
    feuille = 'u' if q in (0, 1) else 'v'                                       # feuille « _u » = cap 0 ; « _v » = cap π
    mir = q in (1, 3)
    if pose == 'walk': return f'marche_{feuille}_{int(phase * 6) % 6}.png', mir
    i = {'stand': 0, 'eat': 1, 'lie': 2, 'sleep': 2}.get(pose, 0)
    return f'poses_{feuille}_{i}.png', mir


def recolore(im, col):
    a = np.asarray(im).astype(float); k = np.array(col, float) / BASE
    rgb = a[..., :3]; lum = rgb.mean(axis=2, keepdims=True)
    rose = np.clip(((rgb[..., 0] - rgb[..., 1]) - 15) / 30.0, 0, 1)[..., None]           # seulement la peau (rose) ; yeux, sabots et ombres foncées gardent leur teinte
    out = rgb * (1 - rose) + np.clip(rgb * k, 0, 255) * rose
    return Image.fromarray(np.dstack([out, a[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')


def poser(im, cam, animaux, E, facteur=1.0, rnd=None, zone_ok=None, occ=None):
    """Colle les porcs (animaux = [(u, v, pose, col, th, phase)]) sur im (RGBA) à l'échelle métrique de la caméra × E ; ombre portée simple."""
    meta = json.load(open(os.path.join(LIB, 'bibliotheque.json'))); im = im.convert('RGBA'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); couches = []
    for (u, v, pose, col, th, ph) in sorted(animaux, key=lambda a: a[0] + a[1]):
        fn, mir = _choix(pose, th, ph)
        if fn not in meta:
            fn = f"marche_{fn.split('_')[1] if fn.startswith('poses') else 'u'}_{int(ph * 6) % 6}.png"
            if fn not in meta: continue
        spr = Image.open(os.path.join(LIB, fn)).convert('RGBA'); m = meta[fn]
        spr = recolore(spr, col); ech = cam.kx * E * facteur / m['kx_gen']
        spr = spr.resize((max(1, round(spr.width * ech)), max(1, round(spr.height * ech))), Image.LANCZOS); ax, ay = m['ancre_sol'][0] * ech, m['ancre_sol'][1] * ech
        if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = cam.p(u, v, 0)
        w = spr.width * 0.42; ImageDraw.Draw(sh).ellipse([x - w + 2, y - w * 0.28 + 2, x + w + 2, y + w * 0.28 + 3], fill=(0, 0, 0, 80))
        couches.append((spr, (round(x - ax), round(y - ay))))
    sh = sh.filter(ImageFilter.GaussianBlur(1.2))
    al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.4 * s_[..., None])
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA')
    pl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for spr, pos in couches: pl.alpha_composite(spr, pos)
    if occ:                                                         # bâtiment et silos devant le parc : les porcs passent derrière (masque = enveloppe convexe des volumes du gabarit)
        from scipy.spatial import ConvexHull
        mk = Image.new('L', im.size, 0); dr = ImageDraw.Draw(mk)
        for pts in occ:
            pa = np.array([cam.p(*p) for p in pts]); hl = ConvexHull(pa); dr.polygon([tuple(pa[i]) for i in hl.vertices], fill=255)
        a = np.asarray(pl).copy(); a[np.asarray(mk) > 0, 3] = 0; pl = Image.fromarray(a, 'RGBA')
    im.alpha_composite(pl)
    return im


if __name__ == '__main__':
    m = construire(); print(len(m), 'sprites')
