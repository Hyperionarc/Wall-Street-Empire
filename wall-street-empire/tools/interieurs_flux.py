#!/usr/bin/env python3
"""Images FLUX retenues -> assets/interieurs_aaa/int_<nom>.webp.   python3 tools/interieurs_flux.py <dossier> nom:graine …"""
import os, sys
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'interieurs_aaa')
for a in sys.argv[2:]:
    n, g = a.split(':'); im = Image.open(f'{sys.argv[1]}/{n}_{g}_1680.png').convert('RGB'); f = f'{D}/int_{n}.webp'
    im.save(f, quality=80, method=6); print(n, im.size, os.path.getsize(f) // 1024, 'Ko')
