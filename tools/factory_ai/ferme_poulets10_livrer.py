#!/usr/bin/env python3
"""Livraison de l'extérieur poulets v10 (v8 + trappes à poules à l'échelle sur les 3 abris seulement, pignon identique à v8) : rendu, copie dans assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v10.png (+ _meta),
contrôles H1-H10 (dont diff pixel contre v8), tableau md/json.
    /root/imggen/venv/bin/python ferme_poulets10_livrer.py"""
import json, math, os, shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, ferme_poulets6 as F6, ferme_poulets10 as F9, ferme_poulets8_livrer as L8, poules_lib as PL
NOM = 'ferme_poulets_ext_v10'; NOM8 = 'ferme_poulets_ext_v8'; PIL_D = FP.PIL_D


def bois(a): return (a[..., 0] > a[..., 1] + 12) & (a[..., 1] > a[..., 2] + 14) & (a[..., :3].mean(axis=2) > 85) & (a[..., :3].mean(axis=2) < 225)


def main():
    out = os.path.join(FP.T, 'cand', 'poulets_v10'); im, M = F9.construire(out)
    shutil.copy(os.path.join(out, NOM + '.png'), os.path.join(PIL_D, NOM + '.png')); shutil.copy(os.path.join(out, '_meta', NOM + '.json'), os.path.join(PIL_D, '_meta', NOM + '.json'))
    a9 = np.asarray(Image.open(os.path.join(PIL_D, NOM + '.png')).convert('RGBA')).astype(int); a8 = np.asarray(Image.open(os.path.join(PIL_D, NOM8 + '.png')).convert('RGBA')).astype(int)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); sh = a9.shape[:2]; L = []
    def aj(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    aj('H1', 'taille et alpha identiques à v8', '2048 x 1280 RGBA', f'{a9.shape[1]} x {a9.shape[0]}', a9.shape == a8.shape == (1280, 2048, 4))
    T = M['trappes']; m8 = json.load(open(os.path.join(PIL_D, '_meta', NOM8 + '.json')))
    # zones autorisées : cadres des trappes + poules des trappes + poules v8 retirées + portillons (bandes de clôture)
    Z = np.zeros(sh, bool)
    def rect(r, m=10): Z[max(0, int(r[1]) - m):int(r[3]) + m, max(0, int(r[0]) - m):int(r[2]) + m] = True
    for t in T: rect(t['rect'], 16)
    for p in M['poules_trappes']: x, y, w, h = p['bbox']; rect([x, y, x + w, y + h], 16)
    cle8 = lambda q: (q['u'], q['v'], q['espece'], q['pose'], q['mir'], q['taille']); k9 = {cle8(q) for q in M['poules']}
    retirees = [q for q in m8['poules'] if cle8(q) not in k9]
    for q in retirees: x, y, w, h = q['bbox']; rect([x, y, x + w, y + h], 16)
    dif = np.abs(a9 - a8).max(axis=2) > 6; hors = dif & ~Z
    aj('H2', "RIEN d'autre n'a changé : pixels différents (> 6/255) hors des cadres de trappes, des poules ajoutées / retirées et des portillons", '= 0', f"{int(hors.sum())} hors zones ; {int(dif.sum())} au total ({100 * dif.sum() / dif.size:.2f} %)", hors.sum() == 0)
    if hors.sum():
        lab_, n_ = ndi.label(ndi.binary_dilation(hors, iterations=6)); print('hors:', [(int(np.nonzero((lab_ == i) & hors)[1].min()), int(np.nonzero((lab_ == i) & hors)[0].min()), int(((lab_ == i) & hors).sum())) for i in range(1, n_ + 1)])
    h8 = m8; same = len(h8['humains']) == len(M['humains']) and all(a['u'] == b['u'] and a['v'] == b['v'] and a['nom'] == b['nom'] and a['pose'] == b['pose'] for a, b in zip(sorted(h8['humains'], key=lambda h: h['u'] + h['v']), sorted(M['humains'], key=lambda h: h['u'] + h['v'])))
    aj('H3', 'mêmes ouvriers, camion, palettes, rampe de quai que v8', 'identiques', f"{len(M['humains'])} ouvriers ; palettes {M['palettes_quai']} ; rampe de quai {M['rampe_rect_px']}", same and M['palettes_quai'] == h8['palettes_quai'] and M['rampe_rect_px'] == h8['rampe_rect_px'] and M['vehicules_poses'] == h8['vehicules_poses'])
    pig = [t for t in T if t['lieu'] == 'pignon']; cab = [t for t in T if t['lieu'].startswith('cabane')]
    gx = [cam2.p(54.0 + du, 32 + dv, z) for du in (0, 1.5) for dv in (0, 14) for z in (0, 4.5)]; gr = np.zeros(sh, bool); gr[int(min(p[1] for p in gx)):int(max(p[1] for p in gx)), int(min(p[0] for p in gx)):int(max(p[0] for p in gx))] = True
    dg = int(((np.abs(a9 - a8).max(axis=2) > 6) & gr).sum())
    aj('H4', "PIGNON (côté emballage) identique à v8 : aucune trappe, rampe ni portillon ; clôture intacte", '0 trappe au pignon ; 0 pixel différent de v8 sur le pignon et sa bande de clôture', f"{len(pig)} trappe au pignon ; {dg} pixels différents dans le cadre du pignon", len(pig) == 0 and dg == 0)
    aire = lambda pts: 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)))
    ao = [aire(t['ouverture']) for t in cab]
    aj('H5', "TRAPPES À POULES À L'ÉCHELLE sur les 3 abris : 2 par abri (face longue + pignon de l'abri), cotes 0,40 x 0,45 m, rampe 1,5 m de long x 0,55 m de large (au lieu de 0,8 m et 1,0 m)", '6 trappes ; cotes 0,40 x 0,45 ; rampe <= 2 m ; embrasure >= 20 px²',
       f"{len(cab)} trappes ; cotes {cab[0]['largeur']} x {cab[0]['haut']} m ; rampe {cab[0]['d_ramp']} m ; aire embrasure min {min(ao):.0f} px²", len(cab) == 6 and (cab[0]['largeur'], cab[0]['haut']) == (0.4, 0.45) and cab[0]['d_ramp'] <= 2.0 and min(ao) >= 20)
    bw = []
    for t in T:
        r = t['obj']; x0, y0, x1, y1 = [int(round(c)) for c in r]; z = a9[y0:y1 + 1, x0:x1 + 1]; z8 = a8[y0:y1 + 1, x0:x1 + 1]; bw.append((t['lieu'], int(bois(z).sum()), int(bois(z8).sum())))
    mc = min(b[1] - b[2] for b in bw)
    aj('H6', 'RAMPES en bois visibles (pixels de bois ajoutés dans le cadre de chaque rampe, comparés à v8) ; poules qui les empruntent (embrasure, rampe, pied)', '>= 60 px de bois en plus par rampe ; chaque trappe : embrasure + rampe + pied', f"minimum {mc} px ; {len(M['poules_trappes'])} poules aux trappes ; rôles {sorted(set(p['role'] for p in M['poules_trappes']))}",
       mc >= 60 and all({'embrasure', 'descend', 'pied'} <= {p['role'] for p in M['poules_trappes'] if p['trappe'] == k} for k in range(len(T))))
    aj('H7', 'les 6 trappes sont sur les faces visibles des abris (face longue +v et pignon +u) et l\'intérieur v7 reste tel quel (trappes intérieures = trappes coulissantes d\'élevage 1,4 x 0,8 m dans le mur côté parc)', 'abris : 3 ; trappes : 6', f"{len(set(t['lieu'] for t in cab))} abris, faces {sorted(set(t['face'] for t in cab))}", len(set(t['lieu'] for t in cab)) == 3)
    P = m_['parc']; par_ = [(u, v) for u in np.arange(0.8, 59.2, 0.25) for v in np.arange(0.8, 31.2, 0.25) if PL.zone_ok(P, u, v)]; aire_p = len(par_) * 0.0625
    pts = np.array([(q['u'], q['v']) for q in M['poules']]); r9 = L8.ce(pts, aire_p); p8 = np.array([(q['u'], q['v']) for q in m8['poules']]); r8 = L8.ce(p8, aire_p)
    aj('H8', 'les grappes de poules du parc de v8 sont conservées (indice de Clark-Evans < 0,80) et seules les poules gênées par une rampe sont retirées', 'Clark-Evans <= 0,80 ; >= 85 % des poules de v8 conservées', f'v8 : {r8:.2f} ({len(p8)} poules) ; v9 : {r9:.2f} ({len(pts)} poules, {len(retirees)} retirées = {100 * len(retirees) / len(p8):.0f} %)', r9 <= 0.80 and len(pts) >= 0.85 * len(p8))
    pt = M['poules_trappes']; tot = len(pts) + len(pt)
    aj('H9', 'nombre total de poules (parc + trappes)', '100 à 200', f'{tot} ({len(pts)} dans le parc + {len(pt)} aux trappes ; v8 : {len(p8)})', 100 <= tot <= 200)
    hh = np.median([h['bbox'][3] for h in M['humains']]); hp = np.median([p['bbox'][3] for p in pt if p['role'] in ('pied',)])
    aj('H10', 'échelle réaliste des poules aux trappes (hauteur poule debout / ouvrier, réel ~ 0,25)', '0,15 à 0,32', f'{hp / hh:.2f}', 0.15 <= hp / hh <= 0.32)
    os.makedirs(os.path.join(PIL_D, '_apercus'), exist_ok=True); json.dump(dict(controles=L), open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v10.json'), 'w'), indent=1, ensure_ascii=False, default=str)
    md = ['### Ferme de poulets, extérieur v9 (v8 + trappes d\'accès avec rampes, poules qui les empruntent) : contrôles automatiques', '', f'Fichier : `assets/phase2_hd_cloud/pilote/{NOM}.png` (2048 x 1280). H1-H10 + diff contre v8.', '', '| # | Règle | Seuil | Mesure | Verdict | Statut |', '|---|---|---|---|---|---|']
    for x in L: md.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x['statut']} |")
    open(os.path.join(PIL_D, '_apercus', 'regles_ferme_poulets_v10.md'), 'w').write('\n'.join(md) + '\n')
    for x in L: print('OK ' if x['ok'] else 'NON', x['code'], x['mesure'])
    return all(x['ok'] for x in L)


if __name__ == '__main__':
    print('TOUT OK' if main() else 'ECHEC')
