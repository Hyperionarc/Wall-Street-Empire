#!/usr/bin/env python3
"""Mesures de la grille « Niveau AAA » (wall-street-empire/docs/GRILLE_VISUELLE_AAA.md) sur des captures du jeu.
Usage : python3 -I tools/factory_ai/metriques_aaa.py capture.png [capture2.png ...] [--carte]  (--carte : ne mesure que la zone de carte, hors rail, HUD et barre du bas, pour une capture 1280x800)
        python3 -I tools/factory_ai/metriques_aaa.py --anim a.png b.png c.png d.png      (images prises à 0,5 s d'écart, caméra immobile : % de pixels qui changent)
Sortie : une ligne JSON par capture. Aucune dépendance hors numpy et Pillow. Les seuils sont dans la grille ; ce script ne juge pas, il mesure."""
import json, sys
import numpy as np
from PIL import Image

def charge(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
def hsv_sv(a):
    mx, mn = a.max(2), a.min(2); d = mx - mn
    return np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx
def blocs(x, n):
    H, W = x.shape; H2, W2 = H // n * n, W // n * n
    return x[:H2, :W2].reshape(H2 // n, n, W2 // n, n)
def lap(L): return -4 * L[1:-1, 1:-1] + L[:-2, 1:-1] + L[2:, 1:-1] + L[1:-1, :-2] + L[1:-1, 2:]

def mesure(p, carte=False):
    a = charge(p)
    if carte: a = a[80:690, 70:1110]
    L = lum(a); s, v = hsv_sv(a); m = v > 0.25
    g = np.abs(np.diff(L, axis=1))[:-1, :] + np.abs(np.diff(L, axis=0))[:, :-1]
    H = L.shape[0]; lv = [float(lap(L[i * H // 3:(i + 1) * H // 3]).var()) for i in range(3)]
    return {
        'fichier': p,
        'plage_dynamique': round(float(np.percentile(L, 95) - np.percentile(L, 5)), 3),   # D3
        'ecart_type_lum': round(float(L.std()), 3),                                        # A3
        'pct_neutres': round(float(((s < 0.08) & m).sum() / max(1, m.sum()) * 100), 1),    # J1
        'pct_sature_gt06': round(float(((s > 0.6) & m).sum() / max(1, m.sum()) * 100), 1), # J1
        'sat_moyenne': round(float(s[m].mean()), 3),                                       # J1
        'pct_blocs_plats': round(float((blocs(L, 16).std(axis=(1, 3)) < 0.03).mean() * 100), 1),  # G2
        'pct_aretes': round(float((g > 0.12).mean() * 100), 1),                            # C1
        'nettete_haut_milieu_bas': [round(x * 1e4, 1) for x in lv],                        # E1 (confondu par le contenu : à lire avec l'oeil)
        'pct_sombre': round(float((L < 0.18).mean() * 100), 1),                            # H2 / fond uni
    }

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--anim':
        fr = [charge(p)[80:690, 70:1110] for p in args[1:]]
        d = [float((np.abs(fr[i + 1] - fr[i]).max(2) > 0.08).mean() * 100) for i in range(len(fr) - 1)]
        print(json.dumps({'pct_pixels_animes_par_0_5s': [round(x, 2) for x in d]})); sys.exit()
    carte = '--carte' in args
    for p in [x for x in args if not x.startswith('--')]: print(json.dumps(mesure(p, carte), ensure_ascii=False))
