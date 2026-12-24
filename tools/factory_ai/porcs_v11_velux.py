#!/usr/bin/env python3
"""Fenetres de toit (Velux) de la porcherie : parallelogrammes poses dans le plan du pan visible du toit (face +v), ouverture alignee sur les 4 emplacements de ouvertures_porcs.VELUX.
Chaque fenetre : solin zinc, cadre gris anthracite, vitrage degrade ciel avec reflet diagonal, poignee, petite ombre portee vers le bas de pente. Aucun sur un pignon."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ouvertures_porcs as OV
SS = 4


def poser_velux(im, cam):
    im = im.convert('RGBA'); W, H = im.size; lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); sh = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sh)
    def P(u, v, k=SS): x, y = cam.p(u, v, OV.toit_z(v))[:2]; return (float(x) * k, float(y) * k)
    def quad(uc, vc, hu, hv, k=SS): return [P(uc - hu, vc - hv, k), P(uc + hu, vc - hv, k), P(uc + hu, vc + hv, k), P(uc - hu, vc + hv, k)]
    for (uc, vc) in OV.VELUX:
        hu, hv = OV.VX_L / 2, OV.VX_P / 2 / 1.0
        ds.polygon(quad(uc + 0.12, vc + 0.22, hu + 0.16, hv + 0.14, 1), fill=170)                                   # ombre douce vers le bas de pente / a droite
        d.polygon(quad(uc, vc, hu + 0.17, hv + 0.15), fill=(158, 162, 166, 255))                                    # solin zinc
        d.line(quad(uc, vc, hu + 0.17, hv + 0.15) + [P(uc - hu - 0.17, vc - hv - 0.15, SS)], fill=(206, 210, 212, 255), width=SS)
        d.polygon(quad(uc, vc, hu + 0.06, hv + 0.05), fill=(66, 70, 76, 255))                                        # cadre anthracite
        # vitrage : bandes degradees dans le plan du toit (haut de pente plus sombre)
        n = 10
        for i in range(n):
            t = i / (n - 1); va = vc - hv + 2 * hv * i / n; vb = vc - hv + 2 * hv * (i + 1) / n
            col = (int(34 + 52 * t), int(58 + 56 * t), int(92 + 60 * t), 255)
            d.polygon([P(uc - hu, va), P(uc + hu, va), P(uc + hu, vb), P(uc - hu, vb)], fill=col)
        for (a0, a1, al) in ((0.10, 0.34, 110), (0.50, 0.58, 70)):                                                    # reflets du ciel en diagonale (coordonnees s,t du vitrage, bornees a [0,1])
            cl = lambda s_: min(1.0, max(0.0, s_)); pts = [P(uc - hu + 2 * hu * cl(s_), vc - hv + 2 * hv * t_) for (s_, t_) in ((a0, 0.0), (a1, 0.0), (a1 - 0.30, 1.0), (a0 - 0.30, 1.0))]; d.polygon(pts, fill=(214, 232, 250, al))
        d.line([P(uc - hu * 0.5, vc + hv - 0.04), P(uc + hu * 0.5, vc + hv - 0.04)], fill=(190, 194, 198, 255), width=SS)                        # poignee basse
        d.line(quad(uc, vc, hu, hv) + [P(uc - hu, vc - hv, SS)], fill=(30, 32, 36, 255), width=SS // 2 + 1)
    lay = lay.resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); s = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)[..., None] / 255
    al = a[..., 3:4] > 0; a[..., :3] *= 1 - 0.38 * s * al; im = Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA'); im.alpha_composite(lay)
    arr = np.asarray(im).copy(); arr[..., 3] = np.where(a[..., 3] > 0, 255, arr[..., 3]) if False else arr[..., 3]
    return Image.fromarray(arr, 'RGBA')
