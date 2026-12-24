#!/usr/bin/env python3
"""Verification ext v11 : les 39 regles de verifier_porcs_v9 + Velux (V25) + repartition du comportement (V26). Usage : verifier_ext_v11.py DOSSIER (ex. travail/v3/v11)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ouvertures_porcs as OV, scenes_porcs3 as S3
d = sys.argv[1]; nom = 'ferme_cochons_ext_v11'
r = subprocess.run([sys.executable, os.path.join(ICI, 'verifier_porcs_v11.py'), d, nom], capture_output=True, text=True); out = r.stdout.strip().splitlines()
nok = sum(1 for l in out if ' OUI ' in l); nko = sum(1 for l in out if ' NON ' in l); print(f'verifier_porcs_v11 : {nok} OUI / {nko} NON'); [print(l) for l in out if ' NON ' in l]
ok = nko == 0
def st(n, txt, c):
    global ok; print(('OK  ' if c else 'KO  ') + n + ' ' + txt); ok &= bool(c)
sc, meta = S3.exterieur_porcs3(); cam = sc.cam; im = np.asarray(Image.open(os.path.join(d, nom + '.png')).convert('RGBA')).astype(int)
st('V25a', f'{len(OV.VELUX)} fenetres de toit (2 a 4)', 2 <= len(OV.VELUX) <= 4)
st('V25b', 'toutes sur le pan visible (v entre 36 et 42, jamais sur un pignon : u entre 6 et 50)', all(36.0 <= v - OV.VX_P / 2 and v + OV.VX_P / 2 <= 42.5 and 6 <= u - OV.VX_L / 2 and u + OV.VX_L / 2 <= 50 for (u, v) in OV.VELUX))
avant = np.asarray(Image.open(os.path.join(d, '_meta', 'avant_etalonnage.png')).convert('RGBA')).astype(int); ok_px = []
for (u, v) in OV.VELUX:
    x, y = cam.p(u, v, OV.toit_z(v))[:2]; x, y = int(round(x)), int(round(y)); p = avant[y - 1:y + 2, x - 2:x + 3, :3].reshape(-1, 3).mean(0); ok_px.append(p[2] > p[0] + 8 and p.mean() < 140)
st('V25c', f'centre de chaque Velux = vitrage bleu sombre sur l\'image ({sum(ok_px)}/{len(ok_px)})', all(ok_px))
m = json.load(open(os.path.join(d, '_meta', nom + '.json'))); P = m['porcs']; n = len(P)
ea = sum(1 for p in P if p['pose'] == 3 and (p['grp'].startswith('auge') or p['grp'] == 'dalle')); bo = sum(1 for p in P if p['grp'] == 'abreuvoir')
st('V26a', f'{ea}/{n} porcs la tete dans l\'auge = {100 * ea / n:.0f} % (35-50 %)', 0.35 <= ea / n <= 0.50)
st('V26b', f'{bo}/{n} porcs a un abreuvoir = {100 * bo / n:.0f} % (10-20 %)', 0.10 <= bo / n <= 0.20)
import collections
g = collections.Counter(); [g.update([(round(p['u'] / 3), round(p['v'] / 3))]) for p in P if p['grp'] == 'abreuvoir']
nd = max(len([1 for p in P if p['grp'] == 'abreuvoir' and abs(p['u'] - e[1]) < 4 and abs(p['v'] - e[2]) < 4]) for e in __import__('porcs_v3_compose').EQUIP if e[0] == 'abreuvoir')
st('V26c', f'au plus 2 porcs par abreuvoir (max {nd})', nd <= 2)
print('RESULTAT', 'TOUT OK' if ok else 'ECHECS'); sys.exit(0 if ok else 1)
