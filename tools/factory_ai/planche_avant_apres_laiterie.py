#!/usr/bin/env python3
"""Planche avant/après laiterie : mêmes cadrages sur l'ancienne et la nouvelle version, à 100 % et 300 % du @1x.
Usage : planche_avant_apres_laiterie.py INT_AVANT INT_APRES EXT_AVANT EXT_APRES SORTIE_PREFIXE   (images @2x ; fond gris (60,64,72))"""
import sys, unicodedata
from PIL import Image, ImageDraw
ia, ib, ea, eb, pre = sys.argv[1:6]
def comp(p):
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 64, 72, 255)); bg.alpha_composite(im); return bg.convert('RGB')
IA, IB, EA, EB = comp(ia), comp(ib), comp(ea), comp(eb)
CADRES = [('int', 'Vaches de logettes (est)', (0.60, 0.38, 0.88, 0.68)), ('int', 'Nurserie : paire veau + éleveur', (0.02, 0.26, 0.22, 0.53)),
          ('int', "Foin d'une allée (nord-est)", (0.60, 0.10, 0.82, 0.42)), ('ext', 'Ext : paddock', (0.54, 0.62, 0.80, 0.88)),
          ('ext', 'Ext : remorque à balles', (0.74, 0.50, 0.92, 0.70)), ('ext', 'Ext : hangar à foin', (0.27, 0.28, 0.46, 0.50)), ('ext', 'Ext : silos d\'ensilage', (0.40, 0.17, 0.64, 0.42)), ('int', 'Tete de vache en logette (300 %)', (0.641, 0.216, 0.681, 0.280))]
def crop(im, box, W1, f):
    w, h = im.size; c = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h))); k = f * W1 / w
    return c.resize((max(1, int(c.width*k)), max(1, int(c.height*k))), Image.LANCZOS)
for f, nom in ((1, '100'), (3, '300')):
    rows = []
    for (m, titre, box) in CADRES:
        a = crop(IA if m == 'int' else EA, box, 1440 if m == 'int' else 1024, f); b = crop(IB if m == 'int' else EB, box, 1440 if m == 'int' else 1024, f)
        r = Image.new('RGB', (a.width + b.width + 30, a.height + 34), (30, 32, 38)); d = ImageDraw.Draw(r)
        titre = unicodedata.normalize('NFKD', titre).encode('ascii', 'ignore').decode()
        d.text((8, 8), titre + '   AVANT', fill=(230, 230, 230)); d.text((a.width + 38, 8), 'APRES', fill=(255, 220, 120))
        r.paste(a, (0, 34)); r.paste(b, (a.width + 30, 34)); rows.append(r)
    Wm = max(r.width for r in rows); H = sum(r.height + 6 for r in rows); out = Image.new('RGB', (Wm, H), (30, 32, 38)); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height + 6
    out.save(f'{pre}_{nom}.jpg', quality=90); print(f'{pre}_{nom}.jpg', out.size)
