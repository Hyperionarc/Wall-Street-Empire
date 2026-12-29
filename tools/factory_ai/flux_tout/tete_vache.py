#!/usr/bin/env python3
"""Contrôle automatique de la TÊTE d'une vache détourée (RGBA) : une seule tête pour toutes les poses (héros s11 : tête noire, liste blanche étroite, mufle rose).
La position de la tête vient du gabarit (vaches/refs/tetes.json : oeil et nez projetés par Blender, `vaches/tetes_refs.py`). Mesures dans un disque autour de la tête (tolérance au déplacement FLUX) :
  blanc_tete_pct  part de poils blancs de la tête (héros ~10 ; « face blanche » > 35)
  mufle_rose_pct  part de pixels roses (r > g + 12) autour du nez (héros élevé ; mufle blanc/noir = autre tête)
  langue          part de pixels rouge vif saturés près du nez (bouche ouverte, langue sortie) > 2 %.
Le gabarit du héros fixe la référence (`reference()`)."""
import json, os
import numpy as np
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); TETES = os.path.join(ICI, 'vaches', 'refs', 'tetes.json')


def _hsv(rgb):
    x = rgb.astype(float) / 255.0; mx = x.max(-1); mn = x.min(-1)
    return np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0), mx


def mesures_tete(rgba, nom_gab, tetes=None):
    a = np.asarray(rgba); m = a[..., 3] > 127; rgb = a[..., :3].astype(float); tetes = tetes or json.load(open(TETES)); t = tetes.get(nom_gab)
    if t is None: return None
    ex, ey = t['oeil']; nx, ny = t['nez']; d = float(np.hypot(nx - ex, ny - ey)); cx, cy = (ex + nx) / 2, (ey + ny) / 2; R = max(70.0, 1.5 * d)
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]]; disque = m & (np.hypot(X - cx, Y - cy) < R); nez = m & (np.hypot(X - nx, Y - ny) < max(28.0, 0.5 * d))
    if disque.sum() < 200: return dict(tete_visible=False)
    s, v = _hsv(rgb); blanc = disque & (s < 0.12) & (v > 0.7); rose = nez & (rgb[..., 0] > rgb[..., 1] + 12) & (v > 0.45)
    vif = disque & (rgb[..., 0] > 150) & (rgb[..., 0] > rgb[..., 1] * 1.9) & (s > 0.45)
    return dict(tete_visible=True, blanc_tete_pct=round(100 * blanc.sum() / disque.sum(), 1), mufle_rose_pct=round(100 * rose.sum() / max(1, nez.sum()), 1), langue_pct=round(100 * vif.sum() / disque.sum(), 2))


def controle_tete(rgba, nom_gab, ref=None):
    r = mesures_tete(rgba, nom_gab); raisons = []
    if r is None or not r.get('tete_visible'): return dict(ok=True, raisons=[], mesures=r or {})            # tête cachée (vue de dos) : rien à juger
    if r['blanc_tete_pct'] > 35: raisons.append(f"tete:blanc_tete_pct={r['blanc_tete_pct']} > 35 (face blanche : autre vache)")
    if r['mufle_rose_pct'] < 12: raisons.append(f"tete:mufle_rose_pct={r['mufle_rose_pct']} < 12 (mufle non rose : autre tête)")
    if r['langue_pct'] > 2.0: raisons.append(f"tete:langue_pct={r['langue_pct']} > 2 (bouche ouverte / langue)")
    return dict(ok=not raisons, raisons=raisons, mesures=r)


if __name__ == '__main__':
    import sys, glob
    from PIL import Image
    for f in sorted(glob.glob(sys.argv[1] + '/vache_*.png')):
        b = os.path.basename(f)[:-4]
        if b.startswith('vache_heros'): g = 'gab_debout_SE_r01.png'
        else: p = b.split('_'); g = f'gab_{p[1]}_{p[2]}_r01.png'
        print(b, controle_tete(Image.open(f).convert('RGBA'), g))
