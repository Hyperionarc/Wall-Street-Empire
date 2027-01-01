#!/usr/bin/env python3
"""Installe des photos de produits FLUX : python3 tools/produits_flux.py <dossier> <clé>[:graine] …  -> assets/produits_flux/<clé>.webp (512 px). build.py les préfère à assets/guide_hd."""
import os, sys
from PIL import Image
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ICI, 'assets', 'produits_flux'); os.makedirs(OUT, exist_ok=True)
for a in sys.argv[2:]:
    k, _, g = a.partition(':'); im = Image.open(os.path.join(sys.argv[1], f'prod_{k}_{g or 42}_512.png')).convert('RGB'); im.save(os.path.join(OUT, k + '.webp'), quality=90, method=6)
print(len(sys.argv) - 2, 'photos installées')
