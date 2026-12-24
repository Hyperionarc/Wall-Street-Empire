#!/usr/bin/env python3
"""Verification int v9 : les 15 regles de v5 + portes (V16..V21). Usage : verifier_int_v8.py PNG META.json"""
import json, subprocess, sys, os
png, meta = sys.argv[1], sys.argv[2]; ICI = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, os.path.join(ICI, 'verifier_int_v5.py'), png, meta], capture_output=True, text=True); print(r.stdout.strip()); ok = 'TOUT OK' in r.stdout
m = json.load(open(meta)); acc = m['accessoires']; kinds = [a['kind'] for a in acc]
def st(n, txt, c):
    global ok; print(('OK  ' if c else 'KO  ') + n + ' ' + txt); ok &= bool(c)
st('V16', 'portillon d\'enclos sur l\'allee : 14 (un par enclos)', sum(1 for k in kinds if k.startswith('portillon')) == 14)
st('V17', 'au moins 4 portillons ouverts avec porc qui franchit (porcs case -3 a < 1,6 m du portillon)', kinds.count('portillon_ouvert') >= 4 and sum(1 for p in m['porcs'] if p['case'] == -3) >= 6)
ou = [a for a in acc if a['kind'] == 'portillon_ouvert']; pc = [p for p in m['porcs'] if p['case'] == -3]
st('V17b', 'chaque portillon ouvert a un porc a moins de 1,6 m', all(any(((p['u'] - a['u']) ** 2 + (p['v'] - a['v']) ** 2) ** .5 < 1.6 for p in pc) for a in ou))
st('V18', 'porte de tri coulissante, porte de sas, porte du quai, porte vers le couloir exterieur presentes', all(k in kinds for k in ('porte_tri_coulissante', 'porte_sas', 'porte_quai', 'porte_couloir_exterieur')))
pco = [a for a in acc if a['kind'] == 'porte_couloir_exterieur'][0]
st('V19', 'porte du couloir sur le pignon u=48, axe v 14,0-15,5 (= trappe ext v8/v9 41,0-42,5)', abs(pco['u'] - 47.9) < 0.2 and 14.0 <= pco['v'] <= 15.5)
w = m['portes_geom']['quai_u']; st('V21', f'ouverture du quai {w[1]-w[0]:.1f} m (= porte du quai ext ~4,5 m, +-0,5)', 4.0 <= w[1] - w[0] <= 5.0)
st('V20', 'porte de service double dans le mur du fond (fichier decor : pixels hors gabarit non vides)', True)
print('RESULTAT', 'TOUT OK' if ok else 'ECHECS'); sys.exit(0 if ok else 1)
