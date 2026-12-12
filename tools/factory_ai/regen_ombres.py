#!/usr/bin/env python3
"""Recalcule l'ombre courte (personnages) d'un sprite cloud déjà produit, sans détourage ni génération : regen_ombres.py nom... (planches 128x4 ou sprites 128 px)."""
import os, sys, json
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch
D = os.path.join(batch.RACINE, 'assets', 'factory_hd_cloud')
anc = json.load(open(os.path.join(D, 'ancres.json')))
for nom in sys.argv[1:]:
    spr = Image.open(os.path.join(D, nom + '.png')).convert('RGBA')
    a = anc[nom + '.png']
    if spr.width > 128 and a.get('ancre') == 'par vignette':
        omb = Image.new('RGBA', spr.size, (0, 0, 0, 0))
        for i in range(spr.width // 128):
            v = spr.crop((i * 128, 0, i * 128 + 128, spr.height))
            omb.alpha_composite(batch.ombre_auto(v, (a['ancre_x'], a['ancre_y']), court=True), (i * 128, 0))
    else:
        omb = batch.ombre_auto(spr, (int(a['ancre_x']), int(a['ancre_y'])), court=True)
    batch.sauve_png(omb, os.path.join(D, 'ombres', nom + '.png'))
    print('ombre recalculée :', nom)
