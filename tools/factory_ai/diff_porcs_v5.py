#!/usr/bin/env python3
"""Preuve par diff pixel : v3 -> v5 (ext) et int v3 -> int v4. Verifie que tout pixel change tombe dans une zone de retouche DECLAREE.
    python diff_porcs_v5.py ext <v3.png> <v5.png> <meta_v3.json> <meta_v5.json>      /      python diff_porcs_v5.py int <int_v3.png> <int_v4.png> <masque_coin.npy>"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def box(shape, x0, y0, x1, y1, pad=0):
    m = np.zeros(shape, bool); m[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = True; return m


def ext(a, b, ma, mb):
    A = np.asarray(Image.open(a).convert('RGBA')).astype(int); B = np.asarray(Image.open(b).convert('RGBA')).astype(int); assert A.shape == B.shape; sh = A.shape[:2]
    ch = (np.abs(A - B).max(axis=2) > 0) & ~((A[..., 3] == 0) & (B[..., 3] == 0)); m3 = json.load(open(ma)); m5 = json.load(open(mb)); z = {}
    z['cloture_toit (texture de tole)'] = box(sh, 576, 356, 672, 424, 5); z['face_du_quai (ex-blob)'] = box(sh, 508, 496, 542, 526, 5)
    pig = np.zeros(sh, bool)
    for p in m3['porcs'] + m5['porcs']: x0, y0, w, h = p['bbox']; pig |= box(sh, x0, y0, x0 + w, y0 + h, 24)       # sprite + ombre portee (+ queue du flou)
    z['porcs_et_ombres (reduits x0,8, 12 deplaces)'] = pig
    veh = np.zeros(sh, bool)
    for s in m5['sprites']: x0, y0, w, h = s['bbox']; veh |= box(sh, x0, y0, x0 + w, y0 + h, 8)
    z['vehicules (halo des roues, trous de citerne) et ouvriers voisins'] = veh
    dans = np.zeros(sh, bool); rep = {}
    for k, m in z.items(): rep[k] = int((ch & m).sum()); dans |= m
    al0 = ch & (A[..., 3] != B[..., 3]) & (B[..., 3] == 0); rep['bord_du_losange (alpha mis a 0 : poussiere, croute haut-gauche)'] = int((ch & al0 & ~dans).sum()); dans |= al0
    hors = ch & ~dans; d = np.abs(A - B).max(axis=2)
    out = dict(pixels_total=int(ch.size), pixels_changes=int(ch.sum()), part_changee=round(float(ch.mean()), 5), par_zone=rep, hors_zones_declarees=int(hors.sum()), identiques=int(ch.size - ch.sum()))
    if hors.sum(): ys, xs = np.nonzero(hors); out['hors_bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]; out['hors_ecart_max'] = int(d[hors].max())
    print(json.dumps(out, indent=1)); return out


def interieur(a, b, mk):
    A = np.asarray(Image.open(a).convert('RGBA')).astype(int); B = np.asarray(Image.open(b).convert('RGBA')).astype(int); assert A.shape == B.shape
    ch = (np.abs(A - B).max(axis=2) > 0) & ~((A[..., 3] == 0) & (B[..., 3] == 0)); coin = np.load(mk) > 0
    zone = np.zeros(ch.shape, bool); zone[510:708, 1040:1224] = True; d = np.abs(A - B).max(axis=2)          # zone declaree : le coin sud-est (rectangle 1040-1224 x 510-708) ; masque_coin = pixels reconstruits
    hors = ch & ~zone; out = dict(pixels_total=int(ch.size), pixels_changes=int(ch.sum()), part_changee=round(float(ch.mean()), 5), dans_le_coin_sud_est=int((ch & zone).sum()), dont_masque_reconstruit=int((ch & ndi.binary_dilation(coin, iterations=2)).sum()), hors_zones_declarees=int(hors.sum()), identiques=int(ch.size - ch.sum()))
    ys, xs = np.nonzero(ch); out['bbox_changements'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    if hors.sum(): ys, xs = np.nonzero(hors); out['hors_bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]; out['hors_ecart_max'] = int(d[hors].max())
    print(json.dumps(out, indent=1)); return out


if __name__ == '__main__':
    if sys.argv[1] == 'ext': ext(*sys.argv[2:6])
    else: interieur(*sys.argv[2:5])
