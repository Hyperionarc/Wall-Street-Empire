#!/usr/bin/env python3
"""Rendu en profondeur des items (porcs, humains, accessoires) sur le sans_vivants decore : ombres de contact, occultation par polygones (cloisons, auges)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)


def mask_polys(size, polys, off):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
    for P in polys: d.polygon([(x - off[0], y - off[1]) for (x, y) in P], fill=255)
    return np.asarray(m.filter(ImageFilter.MinFilter(1))) > 0


def rendre(base, items, cam, occ_fn):
    """items triees par profondeur u+v ; chaque item : img, pos, u, v, shadow=(x,y,w,ratio) | None, tough, depth (optionnel). occ_fn(item) -> liste de polygones ecran."""
    im = base.convert('RGBA'); H, W = im.size[1], im.size[0]; sh = np.zeros((H, W), float)
    for it in items:
        it['polys'] = occ_fn(it)
        if it.get('shadow'):
            x, y, w, r = it['shadow']; tile = Image.new('L', (int(w * 2 + 12), int(w * 2 * r + 14)), 0); ox, oy = int(x - w - 6), int(y - w * r - 6)
            ImageDraw.Draw(tile).ellipse([6 + 2, 6 + 2 + w * r * 0.3, 6 + 2 * w + 2, 6 + 2 * w * r + 3], fill=int(it.get('sombre', 110)))
            tile = tile.filter(ImageFilter.GaussianBlur(1.4)); t = np.asarray(tile).astype(float) / 255
            if it['polys']:
                mk = mask_polys(tile.size, it['polys'], (ox, oy)); t = t * (~mk)
            x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + tile.width, W), min(oy + tile.height, H)
            if x1 > x0 and y1 > y0: sh[y0:y1, x0:x1] = np.maximum(sh[y0:y1, x0:x1], t[y0 - oy:y1 - oy, x0 - ox:x1 - ox])
    al = np.asarray(im.getchannel('A')).astype(float) / 255; rgb = np.asarray(im.convert('RGB')).astype(float)
    s_ = sh * (al > 0.5); rgb = rgb * (1 - 0.5 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype('uint8'), 'RGBA')
    for it in sorted(items, key=lambda i: i.get('depth', i['u'] + i['v'])):
        spr = it['img']; x, y = it['pos']
        if it['polys']:
            mk = mask_polys(spr.size, it['polys'], (x, y)); a = np.asarray(spr).copy(); a[..., 3] = np.where(mk, 0, a[..., 3]); spr = Image.fromarray(a, 'RGBA')
        im.alpha_composite(spr, (x, y)) if x >= 0 and y >= 0 else _paste_neg(im, spr, x, y)
    return im


def _paste_neg(im, spr, x, y):
    x0, y0 = max(0, x), max(0, y); spr = spr.crop((x0 - x, y0 - y, spr.width, spr.height)); im.alpha_composite(spr, (x0, y0))
