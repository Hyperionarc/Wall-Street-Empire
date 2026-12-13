#!/usr/bin/env python3
"""Test d'imbrication automatique (voir imbrication.py). Scènes :
  avant : sprites du jeu actuels (assets/phase2_hd) : ferme 2x2, route, usine, éolienne
  apres : ferme 6x6 pilote + même route + usine pilote + éolienne pilote
Chaque scène : ferme | route (colonne x = w) | usine et éolienne de l'autre côté de la route, bâtiment contre bâtiment (usine contre éolienne).
Sortie : planche PNG + tableau de mesures + verdicts (seuils : trou de sol 0,5 % ; recouvrement 0 px ; débord 1,5 % ; niveau du sol ± 2 px ; centre ± 2 px).
    /root/imggen/venv/bin/python test_imbrication.py [dossier_sortie]"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
from imbrication import Pose, board, p2dim_jeu
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
P2 = os.path.join(RACINE, 'assets', 'phase2_hd'); PIL = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
SEUILS = dict(trou_sol_pct=0.5, recouvrement_sol_px=0, debord_pct_bas=1.5, niveau_sol_ecart_px=2.0, centre_ecart_px=2.0)


def scene(nom):
    if nom == 'avant':
        f = ('fpig', os.path.join(P2, 'fpig.png'), (2, 2)); u = os.path.join(P2, 'usine_petite_f1.png'); e = os.path.join(P2, 'eolienne.png'); n = 2
    else:
        f = ('fpig_6x6', os.path.join(PIL, 'fpig_6x6_sans_porcs.png'), (6, 6)); u = os.path.join(PIL, 'usine_petite_f1.png'); e = os.path.join(PIL, 'eolienne.png'); n = 6
    J = p2dim_jeu() if nom == 'avant' else {}
    def kw(n_):
        d = J.get(n_)
        return dict(dm=(d[6], d[7], d[8]), sy=d[9]) if d else {}
    poses = [Pose(f[0], f[1], f[2], (0, 0), **kw(f[0]))]
    for y in range(n):
        poses.append(Pose(f'route_{y}', os.path.join(P2, 'route_droite_ne.png'), (1, 1), (n, y), tuile=True, **kw('route_droite_ne')))
    poses.append(Pose('usine_petite_f1', u, (1, 1), (n + 1, 0), **kw('usine_petite_f1')))
    poses.append(Pose('eolienne', e, (1, 1), (n + 1, 1), **kw('eolienne')))                 # bâtiment contre bâtiment : usine (x n+1, y 0) contre éolienne (x n+1, y 1)
    return poses


def verdicts(res):
    V = []
    s = res['scene']
    V.append(('trou de sol (px du losange théorique non couverts)', f"{s['trou_sol_pct']} %", f"≤ {SEUILS['trou_sol_pct']} %", s['trou_sol_pct'] <= SEUILS['trou_sol_pct']))
    V.append(('recouvrement de sol entre sprites voisins', f"{s['recouvrement_sol_px']} px", f"≤ {SEUILS['recouvrement_sol_px']} px", s['recouvrement_sol_px'] <= SEUILS['recouvrement_sol_px']))
    for nom, m in res['sprites'].items():
        if nom.startswith('route_'): continue
        V.append((f'{nom} : débord sous les arêtes basses', f"{m['debord_pct_bas']} %", f"≤ {SEUILS['debord_pct_bas']} %", m['debord_pct_bas'] <= SEUILS['debord_pct_bas']))
        V.append((f'{nom} : niveau du sol (sommet bas vs théorique)', f"{m['niveau_sol_ecart_px']} px", f"± {SEUILS['niveau_sol_ecart_px']} px", abs(m['niveau_sol_ecart_px']) <= SEUILS['niveau_sol_ecart_px']))
        V.append((f'{nom} : centre du losange vs centre de case', f"{m['centre_ecart_px']} px", f"± {SEUILS['centre_ecart_px']} px", max(abs(c) for c in m['centre_ecart_px']) <= SEUILS['centre_ecart_px']))
    return V


def main(out):
    os.makedirs(out, exist_ok=True); tout = {}
    for nom in ('avant', 'apres'):
        try:
            poses = scene(nom)
        except FileNotFoundError as e:
            print(nom, 'sprites manquants :', e); continue
        res = board(poses, os.path.join(out, f'imbrication_{nom}.png'))
        V = verdicts(res); tout[nom] = dict(mesures={k: v for k, v in res.items() if k in ('sprites', 'scene')}, verdicts=[dict(regle=a, mesure=b, seuil=c, ok=bool(d)) for a, b, c, d in V])
        print(f'== {nom} : {sum(v[3] for v in V)}/{len(V)} règles OK')
        for a, b, c, d in V: print(f"  {'OUI' if d else 'NON'}  {a:62s} {b:>16s}  seuil {c}")
    json.dump(tout, open(os.path.join(out, 'imbrication.json'), 'w'), indent=1, ensure_ascii=False)
    return tout


if __name__ == '__main__':
    t = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PIL, '_apercus'))
    sys.exit(0 if all(v['ok'] for x in t.get('apres', {}).get('verdicts', [{'ok': False}]) for v in [x]) else 1)
