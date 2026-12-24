#!/usr/bin/env python3
"""Ext cochons v10 : relief du sol du parc, flaques, variantes d'auges. Aucun FLUX."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi


def relief_sol(im, M, rnd, force=1.0):
    """Relief du sol de terre battue : champ de hauteur (buttes, ornieres) eclaire en haut a gauche -> ombrage multiplicatif +-11 %, plaques de boue sombres, cailloux/paille clairs, touffes aux abords des clotures."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); H, W = a.shape[:2]; rng = np.random.default_rng(rnd.randrange(10 ** 6))
    zone = M['parc'] & ~M['bat'] & ~M['fixes']; zone = ndi.binary_erosion(zone, iterations=2)
    h = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 9) * 1.0 + ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 3.2) * 0.55 + ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 1.3) * 0.25
    h = h / (h.std() + 1e-9); gy, gx = np.gradient(h); sh = np.clip(-(gx * 0.75 + gy * 0.85) * 0.55, -1, 1)                  # lumiere haut-gauche
    k = (1 + 0.115 * force * sh)[..., None]; boue = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 12); boue = np.clip((boue / (boue.std() + 1e-9) - 0.9) * 0.9, 0, 1) * zone
    a[..., :3] = np.where(zone[..., None], a[..., :3] * k, a[..., :3]); a[..., :3] = a[..., :3] * (1 - 0.30 * boue[..., None]) + np.array([62, 46, 36], np.float32) * 0.30 * boue[..., None]
    sp = (rng.random((H, W)) < 0.0035) & zone; sp = ndi.binary_dilation(sp, iterations=1)
    cols = np.where((rng.random((H, W)) < 0.5)[..., None], np.array([196, 176, 140], np.float32), np.array([150, 138, 124], np.float32)); a[..., :3] = np.where(sp[..., None], a[..., :3] * 0.4 + cols * 0.6, a[..., :3])
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'); return out


def flaques(im, cam, M, rnd, centres, taille=(0.9, 1.7)):
    """Flaques d'eau de pluie / d'abreuvoir : contour irregulier (bruit polaire), bord de boue humide sombre, eau gris-bleu avec reflet clair du ciel en haut a gauche et trait spéculaire. centres : [(u, v)]. Retourne (image, masque des flaques)."""
    S = 4; W, H = im.size; big = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(big); mask = Image.new('L', (W * S, H * S), 0); dm = ImageDraw.Draw(mask); n = 0
    for (u, v) in centres:
        x, y = cam.p(u, v, 0)[:2]; xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H) or not (M['parc'][yi, xi] and not M['bat'][yi, xi] and not M['fixes'][yi, xi]): continue
        a_, b_ = rnd.uniform(*taille), rnd.uniform(*taille) * 0.7; ph = [rnd.uniform(0, 6.28) for _ in range(3)]; ang = rnd.uniform(0, math.pi)
        def poly(s):
            pts = []
            for t in np.linspace(0, 2 * math.pi, 40):
                r = 1 + 0.22 * math.sin(2 * t + ph[0]) + 0.14 * math.sin(3 * t + ph[1]) + 0.08 * math.sin(5 * t + ph[2])
                lu = a_ * s * r * math.cos(t); lv = b_ * s * r * math.sin(t); uu = u + lu * math.cos(ang) - lv * math.sin(ang); vv = v + lu * math.sin(ang) + lv * math.cos(ang)
                px, py = cam.p(uu, vv, 0)[:2]; pts.append((px * S, py * S))
            return pts
        d.polygon(poly(1.25), fill=(66, 50, 40, 150)); d.polygon(poly(1.0), fill=(112, 124, 136, 190)); d.polygon(poly(0.8), fill=(138, 156, 172, 200)); dm.polygon(poly(1.0), fill=255)
        px, py = x * S, y * S; d.polygon([(px - 7 * S * a_ / 1.2, py - 1.2 * S), (px - 1.5 * S * a_ / 1.2, py - 2.4 * S), (px - 1 * S * a_ / 1.2, py - 1.3 * S), (px - 6 * S * a_ / 1.2, py - 0.6 * S)], fill=(214, 228, 240, 170))
        n += 1
    big = big.filter(ImageFilter.GaussianBlur(0.7 * S)).resize((W, H), Image.LANCZOS); out = im.convert('RGBA'); out.alpha_composite(big)
    return out, np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8 * S)).resize((W, H), Image.LANCZOS)) > 90


def variante_auge(imp, idx, rnd):
    """Variantes d'auges : 0 galva neuf, 1 galva oxydee (rouille), 2 peinte bleu-vert, 3 galva sombre avec eclaboussures de pâtée ; + usure."""
    a = np.asarray(imp.convert('RGBA')).astype(np.float32); al = a[..., 3] > 0; H, W = al.shape; rng = np.random.default_rng(100 + idx); n = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 1.1); n = n / (n.std() + 1e-9)
    rgb = a[..., :3]
    if idx % 4 == 1:
        rgb = rgb * np.array([1.05, 0.86, 0.70]) + 6 * n[..., None]
        rust = np.clip((ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 2.0) - 0.4) * 1.6, 0, 1)[..., None]; rgb = rgb * (1 - 0.55 * rust) + np.array([150, 82, 44]) * 0.55 * rust
    elif idx % 4 == 2:
        g = rgb.mean(axis=2, keepdims=True); rgb = g * np.array([0.62, 0.84, 0.78]) + np.array([-2, 8, 6])
    elif idx % 4 == 3:
        rgb = rgb * 0.8 + 3 * n[..., None]; sp = (rng.random((H, W)) < 0.05)[..., None]; rgb = np.where(sp, rgb * 0.5 + np.array([96, 70, 44]) * 0.5, rgb)
    else:
        rgb = rgb * 1.06 + 4 * n[..., None]
    a[..., :3] = np.where(al[..., None], rgb, a[..., :3]); return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
