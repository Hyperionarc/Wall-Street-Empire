#!/usr/bin/env python3
"""voiture_b (blanche) et voiture_c (gris argent) = recoloration de voiture_a (bleue) : seule la carrosserie (pixels à dominante bleue) change, vitres, pneus, phares gardent leur teinte. Évite 2 tirages FLUX."""
import json, os, shutil
import numpy as np
from PIL import Image
D = os.path.join(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')), 'assets', 'phase2_hd_cloud', 'pilote', 'vehicules_v3')
a = Image.open(os.path.join(D, 'voiture_a.png')).convert('RGBA'); A = np.asarray(a).astype(float); rgb = A[..., :3]
m = ((rgb[..., 2] - rgb[..., 0]) > 8)[..., None]; lum = (rgb @ np.array([0.299, 0.587, 0.114]))[..., None]
for nom, (g, o, tint) in dict(voiture_b=(2.3, 85, (1.0, 1.0, 1.02)), voiture_c=(1.45, 40, (1.0, 1.0, 1.03))).items():
    c = np.clip(lum * g + o, 0, 255) * np.array(tint); out = np.where(m, c, rgb)
    Image.fromarray(np.dstack([out, A[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA').save(os.path.join(D, nom + '.png'))
    meta = json.load(open(os.path.join(D, 'voiture_a.json'))); meta['derive_de'] = 'voiture_a (recoloration)'; json.dump(meta, open(os.path.join(D, nom + '.json'), 'w'), indent=1)
print('ok')
