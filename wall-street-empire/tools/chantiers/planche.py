#!/usr/bin/env python3
"""Planches de contact des captures de chantiers (tools/capture_chantiers.js).
Usage : python3 wall-street-empire/tools/chantiers/planche.py <dossier>
Écrit <dossier>/planche_sequences.png (3 tailles x 5 étapes) et <dossier>/planche_carte.png (carte aux trois zooms + extension)."""
import sys, os
from PIL import Image

d = sys.argv[1] if len(sys.argv) > 1 else '.'
def ouvre(n):
    p = os.path.join(d, n + '.png')
    return Image.open(p).convert('RGB') if os.path.exists(p) else None

# séquences : une ligne par taille
lignes = []
for nm in ('n1', 'n2', 'n3'):
    ims = [ouvre(f'seq_{nm}_e{s}') for s in range(1, 6)]
    ims = [i for i in ims if i]
    if ims:
        h = 380
        lignes.append([i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in ims])
if lignes:
    W = max(sum(i.width for i in l) for l in lignes); H = sum(l[0].height for l in lignes)
    s = Image.new('RGB', (W, H), (20, 24, 34)); y = 0
    for l in lignes:
        x = 0
        for i in l:
            s.paste(i, (x, y)); x += i.width
        y += l[0].height
    s.save(os.path.join(d, 'planche_sequences.png'))
    print('planche_sequences.png', s.size)

# carte
noms = ['carte_z0.45', 'carte_z0.9', 'carte_z1.4', 'extension_annonce', 'extension_voirie', 'ville_npc']
ims = [ouvre(n) for n in noms]; ims = [i for i in ims if i]
if ims:
    w = 640; ims = [i.resize((w, int(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    cols = 2; rows = (len(ims) + 1) // 2; h = max(i.height for i in ims)
    s = Image.new('RGB', (cols * w, rows * h), (20, 24, 34))
    for k, i in enumerate(ims):
        s.paste(i, ((k % cols) * w, (k // cols) * h))
    s.save(os.path.join(d, 'planche_carte.png')); print('planche_carte.png', s.size)
