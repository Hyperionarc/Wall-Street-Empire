#!/usr/bin/env python3
"""Sprites de porc de l'exterieur v9 : bibliotheque HD de l'interieur (tete, pattes, groin detailles, 24 poses, 4 caps) reduite a ~15 px de long, sous-echantillonnage progressif + accentuation legere.
Poses ext : 1 debout, 2 marche, 3 tete basse (mange), 4 couche. Cap (parametre mir) : False -> +v, True -> +u, 'm_u' -> -u, 'm_v' -> -v."""
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageFilter
import int8_pigs as IP
import porcs_v5_compose as P5

K_EXT = 8.0
LONG_CIBLE = 15.0                                                           # px de long (u-axe) vise pour une echelle 1,0
COLS = {'pie': (232, 214, 200), 'rose': (228, 152, 148), 'clair': (238, 176, 168), 'rose_fonce': (206, 124, 112), 'duroc': (166, 98, 66), 'duroc_clair': (192, 120, 88), 'boue': (134, 98, 74), 'boue_claire': (168, 128, 100)}
_cache = {}
_ref = {}


def _lib(pose, th, idx):
    r = random.Random(idx)
    fn, mir = IP.choisir({1: 'stand', 2: 'walk', 3: 'eat', 4: 'lie'}[pose], th, r)
    return fn, mir


def sprite_porc9(pose, mir, ech, col=None, robe=None):
    key = (pose, mir, round(ech, 2), robe)
    if key in _cache: return _cache[key]
    th = {False: math.pi / 2, True: 0.0, 'm_u': math.pi, 'm_v': -math.pi / 2}[mir]
    idx = int(hashlib.md5(repr((pose, mir, robe, round(ech, 1))).encode()).hexdigest()[:6], 16)
    fn, mir2 = _lib(pose, th, idx); m = IP.META[fn]
    spr = IP.PL.recolore(Image.open(os.path.join(IP.PL.LIB, fn)).convert('RGBA'), COLS.get(robe, COLS['rose']))
    ech_px = K_EXT * 0.9 * ech / m['kx_gen']
    # reduction en 2 temps (LANCZOS) pour garder la tete / les pattes, puis accentuation
    w0, h0 = spr.size; tw, th_ = max(1, round(w0 * ech_px)), max(1, round(h0 * ech_px)); mid = spr.resize((max(tw * 2, 2), max(th_ * 2, 2)), Image.LANCZOS); out = mid.resize((tw, th_), Image.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=0.7, percent=70, threshold=3))
    hsv = np.asarray(out.convert('RGB').convert('HSV')).astype(float); hsv[..., 1] = np.minimum(255, hsv[..., 1] * 1.3); hsv[..., 2] = np.minimum(255, hsv[..., 2] * 1.1)         # peau de porc plus saturee / plus claire (lisibilite a 15 px)
    rgb2 = np.asarray(Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB')); out = Image.fromarray(np.dstack([rgb2, np.asarray(out)[..., 3]]), 'RGBA')
    a = np.asarray(out).astype(float); al = a[..., 3]; a[..., 3] = np.where(al > 70, np.minimum(255, al * 1.5), al * 0.6); out = Image.fromarray(a.astype('uint8'), 'RGBA')
    if robe == 'pie':                                                                      # 3e robe : pie noire (taches sombres)
        a2 = np.asarray(out).astype(float); al2 = a2[..., 3] > 60; h2, w2 = al2.shape; rr = np.random.default_rng(idx % 99991); yy2, xx2 = np.mgrid[:h2, :w2]; m2 = np.zeros((h2, w2)); ys2, xs2 = np.nonzero(al2)
        for _ in range(3):
            j = rr.integers(0, len(ys2)); m2 = np.maximum(m2, np.exp(-(((yy2 - ys2[j]) / (0.2 * h2 + 0.6)) ** 2 + ((xx2 - xs2[j]) / (0.22 * w2 + 0.6)) ** 2) * 1.1))
        m2 = m2 * al2; a2[..., :3] = a2[..., :3] * (1 - 0.7 * m2[..., None]) + np.array([46, 38, 36]) * 0.7 * m2[..., None]; out = Image.fromarray(a2.clip(0, 255).astype('uint8'), 'RGBA')
    ax, ay = m['ancre_sol'][0] * ech_px, m['ancre_sol'][1] * ech_px
    if mir2: out = out.transpose(Image.FLIP_LEFT_RIGHT); ax = out.width - ax
    _cache[key] = (out, (ax, ay)); return _cache[key]
