#!/usr/bin/env python3
"""Verification int v10 : les regles v9 + jumelles des ouvertures de l'ext, repartition du comportement (auge / abreuvoir / repos), Velux. Usage : verifier_int_v10.py PNG META.json"""
import json, subprocess, sys, os
png, meta = sys.argv[1], sys.argv[2]; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ouvertures_porcs as OV
r = subprocess.run([sys.executable, os.path.join(ICI, 'verifier_int_v9.py'), png, meta], capture_output=True, text=True); print(r.stdout.strip().replace('RESULTAT TOUT OK', '').replace('RESULTAT ECHECS', 'ECHECS v9')); ok = 'RESULTAT TOUT OK' in r.stdout
m = json.load(open(meta)); acc = m['accessoires']; kinds = [a['kind'] for a in acc]; o = m['ouvertures_int']
def st(n, txt, c):
    global ok; print(('OK  ' if c else 'KO  ') + n + ' ' + txt); ok &= bool(c)
# V22 : chaque porte / fenetre de l'ext a sa jumelle (meme u -4, v -27) dedans
st('V22a', f'portes de la face avant : {len(OV.PORTES_AVANT)} dans l\'ext, {sum(1 for k in kinds if k.startswith("porte_service"))} jumelles dedans', sum(1 for k in kinds if k.startswith('porte_service')) == len(OV.PORTES_AVANT))
ps = [a for a in acc if a['kind'].startswith('porte_service')]
st('V22b', 'axe des jumelles = axe ext - 4 m (+-0,1 m)', all(any(abs(a['u'] - (b_ - OV.BU)) < 0.1 for a in ps) for (_a, b_, _h) in OV.PORTES_AVANT))
fa = [a for a in acc if a['kind'].startswith('fenetre_avant')]
st('V22c', f'fenetres de la face avant : {len(OV.FEN_AVANT)} ext / {len(fa)} int', len(fa) == len(OV.FEN_AVANT) and all(any(abs(a['u'] - (f[1] - OV.BU)) < 0.1 for a in fa) for f in OV.FEN_AVANT))
st('V22d', f'quai ext u {OV.QUAI[0]}-{OV.QUAI[1]} -> int {o["quai"][0]:.1f}-{o["quai"][1]:.1f} (largeur 4-5 m)', abs(o['quai'][0] - (OV.QUAI[0] - OV.BU)) < 0.01 and 4.0 <= o['quai'][1] - o['quai'][0] <= 5.0)
st('V22e', 'porte du pignon (couloir) presente et sur le meme axe', 'porte_couloir_exterieur' in kinds and o['pignon']['v'][0] == 14.0)
st('V22f', f'fenetres cote nord {len(o["fenetres_nord"])} (>=3), fenetres ouest {len(o["fenetres_ouest"])} (>=2), trappes nord {len(o["trappes_nord"])} (>=2)', len(o['fenetres_nord']) >= 3 and len(o['fenetres_ouest']) >= 2 and len(o['trappes_nord']) >= 2)
st('V23', f'taches de lumiere des Velux : {len(o["velux_taches"])} = Velux de l\'ext ({len(OV.VELUX)})', len(o['velux_taches']) == len(OV.VELUX) and len(OV.VELUX) >= 2)
# V24 : comportement : parmi les porcs des enclos (case >= 0), mangeurs a l'auge / buveurs a l'abreuvoir / reste
pc = [p for p in m['porcs'] if p['case'] >= 0]; n = len(pc)
def a_auge(p): return p['pose'] == 'eat' and (5.0 <= p['v'] <= 6.2 or 9.8 <= p['v'] <= 11.0)
def boit(p): return p['pose'] == 'stand' and (p['v'] <= 2.4 or p['v'] >= 13.6) and p['u'] % 5 < 3.1
ea = sum(1 for p in pc if a_auge(p)); bo = sum(1 for p in pc if boit(p))
st('V24a', f'{ea}/{n} porcs a l\'auge en pose manger = {100 * ea / n:.0f} % (35-50 %)', 0.35 <= ea / n <= 0.50)
st('V24b', f'{bo}/{n} porcs a l\'abreuvoir = {100 * bo / n:.0f} % (8-20 %)', 0.08 <= bo / n <= 0.20)
par = {}
for p in pc:
    if boit(p): par[p['case']] = par.get(p['case'], 0) + 1
st('V24c', f'jamais plus de 2 buveurs par enclos (max {max(par.values()) if par else 0}) : pas d\'attroupement', (max(par.values()) if par else 0) <= 2)
print('RESULTAT', 'TOUT OK' if ok else 'ECHECS'); sys.exit(0 if ok else 1)
