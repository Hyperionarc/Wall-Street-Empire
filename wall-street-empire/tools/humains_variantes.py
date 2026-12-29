#!/usr/bin/env python3
"""Variantes de vêtements et de cheveux des piétons civils (assets/humains_v2) : pour chaque silhouette civile, N feuilles recolorées
(`<nom>~<v>_<pose>@<1|2>x.png`), calculées sans aucune génération d'image : seuls la teinte, la saturation et la valeur des pixels changent,
la peau (teinte chaude saturée et claire) est préservée, les cheveux sont recolorés dans la tête (haut de la silhouette) seulement.
Les ombres (`_ombre`) sont communes à toutes les variantes. Usage : python3 tools/humains_variantes.py [dossier_sortie]"""
import sys, os, glob
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'humains_v2')
OUT = sys.argv[1] if len(sys.argv) > 1 else ROOT
BASES = ['client', 'cliente', 'cadre_costume', 'cadre_femme', 'vendeuse', 'caissier', 'technicienne', 'enfant', 'cuisinier', 'conducteur_camion']
# variante : (décalage de teinte des vêtements en degrés, facteur de saturation, facteur de valeur, cheveux)
# cheveux : (teinte cible en degrés ou None, saturation cible ou facteur, facteur de valeur)
HAIR = {'noir': (None, 0.25, 0.42), 'chatain': (24, 0.62, 0.72), 'roux': (14, 0.78, 0.95), 'gris': (None, 0.06, 1.25), 'blond': (46, 0.62, 1.05), 'brun': (22, 0.5, 0.5)}
VARS = {
    1: (150, 0.95, 1.00, 'noir'),
    2: (-70, 1.05, 0.92, 'roux'),
    3: (75, 0.85, 1.08, 'gris'),
    4: (215, 1.00, 0.85, 'chatain'),
    5: (-130, 0.9, 1.1, 'blond'),
}
def rgb2hsv(a):
    r, g, b = a[..., 0] / 255., a[..., 1] / 255., a[..., 2] / 255.
    mx = np.max(a[..., :3], axis=-1) / 255.; mn = np.min(a[..., :3], axis=-1) / 255.; d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = (mx == r) & m; gc = (mx == g) & m & ~rc; bc = m & ~rc & ~gc
    h[rc] = ((g - b)[rc] / d[rc]) % 6; h[gc] = (b - r)[gc] / d[gc] + 2; h[bc] = (r - g)[bc] / d[bc] + 4
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h * 60., s, mx
def hsv2rgb(h, s, v):
    h = (h % 360.) / 60.; i = np.floor(h).astype(int) % 6; f = h - np.floor(h)
    p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1) * 255.
def recolor(img, var, H, W_FR=288):
    dh, sm, vm, hair = VARS[var]; a = np.array(img.convert('RGBA')).astype(np.float64); al = a[..., 3]
    h, s, v = rgb2hsv(a[..., :3])
    rows = np.arange(a.shape[0]) % H   # ligne dans la case de 224 px
    ys = np.where((al > 40).any(1))[0]
    top = np.zeros(a.shape[0]); bot = np.zeros(a.shape[0])
    # silhouette : haut et bas de chaque ligne de cases (8 directions) pour situer la tête
    out = a.copy()
    for r in range(a.shape[0] // H):
        blk = (slice(r * H, (r + 1) * H), slice(None))
        for f in range(a.shape[1] // W_FR):
            sl = (slice(r * H, (r + 1) * H), slice(f * W_FR, (f + 1) * W_FR)); A = al[sl]
            yy = np.where((A > 40).any(1))[0]
            if len(yy) == 0: continue
            t0, b0 = yy.min(), yy.max(); hh = b0 - t0 + 1; yloc = np.arange(H)[:, None] * np.ones((1, W_FR))
            head = yloc < t0 + 0.145 * hh
            hs, ss, vs = h[sl], s[sl], v[sl]
            skin = (hs >= 4) & (hs <= 38) & (ss >= 0.15) & (ss <= 0.8) & (vs >= 0.18)
            # vêtements : tout sauf la peau claire et sauf la tête
            cl = (~head) & (~skin) & (ss > 0.12)
            nh = hs.copy(); ns = ss.copy(); nv = vs.copy()
            nh = np.where(cl, hs + dh, nh); ns = np.where(cl, np.clip(ss * sm, 0, 1), ns); nv = np.where(cl, np.clip(vs * vm, 0, 1), nv)
            # tons neutres (gris, noir, blanc) des vêtements : seule la valeur bouge un peu
            neu = (~head) & (~skin) & (ss <= 0.12)
            nv = np.where(neu, np.clip(vs * (1 + (vm - 1) * 0.7), 0, 1), nv)
            # cheveux : dans la tête, pixels qui ne sont pas de la peau
            ht, hsat, hval = HAIR[hair]; hr = head & (~skin) & ((ss > 0.12) | (vs < 0.45))
            if ht is not None: nh = np.where(hr, ht, nh); ns = np.where(hr, np.clip(np.maximum(ss, 0.3) * 0 + hsat, 0, 1), ns)
            else: ns = np.where(hr, np.clip(ss * hsat, 0, 1), ns)
            nv = np.where(hr, np.clip(vs * hval, 0, 1), nv)
            rgb = hsv2rgb(nh, ns, nv); o = out[sl]; o[..., :3] = rgb
    out[..., 3] = al; return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); n = 0
    for b in BASES:
        for pose in ('marche', 'debout', 'assis'):
            for lv in (1, 2):
                p = os.path.join(ROOT, f'{b}_{pose}@{lv}x.png')
                if not os.path.exists(p): continue
                im = Image.open(p); H = 224 if lv == 2 else 112
                W_FR = 288 if lv == 2 else 144
                for v in VARS:
                    q = os.path.join(OUT, f'{b}~{v}_{pose}@{lv}x.png'); recolor(im, v, H, W_FR).save(q, optimize=True); n += 1
    print(n, 'feuilles écrites dans', OUT)
